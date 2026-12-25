"""复算 TPS259470L 两路输入的分压、阻值容差和限流标称值，不作为生产放行。"""
import csv
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent / 'AX-C01-A2'


def trip(high, reference):
    """0.1% 分压电阻及 ±0.1 µA 漏电。阻值单位 kΩ，结果为 V。"""
    lo, hi = reference
    return (lo * (1 + high*.999 / 10.01) - high*.999*.0001,
            hi * (1 + high*1.001 / 9.99) + high*1.001*.0001)


def check(nets):
    """从实际 BOM 和连线复核两路 eFuse，要求 TVS 与后级选源分属不同电网。"""
    with (BASE / 'BOM.csv').open(encoding='utf-8-sig') as f:
        rows = {r['位号']: r for r in csv.DictReader(f)}

    def resistor(num, a, b, value, code):
        ref = f'R{num}'
        row = rows[ref]
        assert row['立创编号(参考)'] == code, ref
        assert (nets[ref,'1'], nets[ref,'2']) == (a, b), ref
        match = re.fullmatch(r'([0-9.]+)kΩ', row['标称值或用途'])
        assert match and float(match[1]) == value, row
        return value

    for i, (key, raw, sense, part) in enumerate([('DOCK','DOCK_5V',2.70,'C13167'),
                                                 ('USB','USB_VBUS',6.49,'C269508')]):
        ref = f'U{17+i}'
        assert rows[ref]['立创编号(参考)'] == 'C3662793'
        safe, uv, ov, mid, ramp, ilm = [key+'_'+n for n in ('SAFE','UV','OV','MID','RAMP','ILM')]
        assert [nets[ref,str(k)] for k in range(1,11)] == [uv,ov,'NC','NC',raw,safe,ramp,'GND',ilm,'NC']
        assert nets['U3', '6' if i else '3'] == safe
        assert nets[f'D{1+i}','1'] == raw
        n = 65 + 7*i
        under = resistor(n,raw,uv,28.7,'C861282')
        resistor(n+1,uv,'GND',10,'C95204')
        over = resistor(n+2,raw,mid,28.7,'C861282') + resistor(n+3,mid,ov,6.04,'C728595')
        resistor(n+4,ov,'GND',10,'C95204')
        current = 3.334 / resistor(n+5,ilm,'GND',sense,part)
        print(f'{key}: nominal limit {current:.3f} A')
        for name, high in [('UV', under), ('OV', over)]:
            rising = trip(high,(1.183,1.223))
            falling = trip(high,(1.076,1.116))
            print(f'  {name} rise {rising[0]:.3f}..{rising[1]:.3f} V, fall {falling[0]:.3f}..{falling[1]:.3f} V')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('请关闭 Python 优化模式')
    with (BASE / 'pins.csv').open(encoding='utf-8-sig') as f:
        check({(r['位号'], r['引脚号']): r['网络'] for r in csv.DictReader(f)})
