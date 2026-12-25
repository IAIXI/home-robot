"""对 A2 原理图实际连线做静态故障注入，不覆盖模拟特性、传播延迟或机械制动。"""
import csv
import json
from itertools import product
from verify_interfaces import BASE, decode, table
from verify_pads import audit
import sys

BOARD = 'AX-C01/AX-C01-A2'


def design():
    """从独立的 A2 生成定义读入期望网络，防止导出文件过期。"""
    folder = BASE / 'AX-C01' / 'wip'
    sys.path.insert(0, str(folder))
    try:
        import design_a2
        return design_a2.parts
    finally:
        sys.path.pop(0)


class Logic:
    """按器件引脚求组合逻辑和异步清零触发器的稳态输出。"""

    def __init__(self, nets, codes):
        self.nets = nets
        self.gates = []
        self.ff = []
        for ref, code in codes.items():
            def pin(i):
                return nets[ref, str(i)]
            if code == 'C840104':
                assert pin(2) == pin(7) == pin(8) == '3V3' and pin(4) == 'GND'
                inverse = pin(5) == 'NC'
                self.ff.append((pin(1), pin(6), pin(3) if inverse else pin(5), inverse))
            elif code in ('C7666', 'C22046', 'C402161', 'C7835', 'C10096', 'C10425'):
                pins = {'C7666': (1, 2), 'C22046': (1, 3, 6), 'C402161': (1, 2), 'C7835': (2,), 'C10096': (1,2), 'C10425': (2,)}
                assert pin(5) == '3V3' and pin(2 if code == 'C22046' else 3) == 'GND'
                self.gates.append((pin(4), code, [pin(i) for i in pins[code]]))
        assert len(self.ff) == 8
        self.q = {q: False for _, _, q, _ in self.ff}
        self.old = {clk: False for clk, _, _, _ in self.ff}

    def event(self, inputs):
        """同一输入事件只采一次上升沿，组合逻辑和异步清零迭代到稳定。"""
        values = dict(inputs)
        for k in range(32):
            before = values.copy()
            values.update({q: self.q[q] != inv for _,_,q,inv in self.ff})
            for y, code, args in self.gates:
                if not all(n in values for n in args):
                    continue
                v = [values[n] for n in args]
                if code == 'C7835':
                    values[y] = not v[0]
                elif code == 'C10096':
                    values[y] = any(v)
                elif code == 'C402161':
                    values[y] = v[0] != v[1]
                else:
                    values[y] = all(v)
            if values != before:
                continue
            # 多个触发器共用同一时钟，必须全部锁存后再更新时间沿。
            previous = self.q.copy()
            for clk, clear, q, _ in self.ff:
                rising = values[clk] and not self.old[clk]
                self.q[q] = values[clear] and (self.q[q] or rising)
            self.old = {clk: values[clk] for clk in self.old}
            if previous == self.q:
                return tuple(values[self.nets[r, i]] for r, i in
                             [('U4','2'), ('R18','1'), ('U10','1'), ('Q5','1')])
        raise ValueError('逻辑未收敛')


def exercise(nets, codes):
    """冻结所有请求，验证硬件门控及恢复行为，单独覆盖各外电状态。"""
    normal = dict(DOCK_ST=False, RAILS_NRESET_RAW=True, PULSE_OK=True, PRESENT_IN=False, STOP_IN=True,
                  MOT_FAULT_N=True, DOCK_ABSENT=True, USB_ABSENT=True, CHG_PG_RAW=False,
                  BOOST_PG_RAW=False, UPPER_PG_RAW=False, BOOST_REQ=False, UPPER_REQ=False,
                  MOTOR_REQ=False, CHARGE_REQ=False)
    off = (False, False, False, False)
    for fault in ('RAILS_NRESET_RAW','PULSE_OK','PRESENT_IN','STOP_IN','MOT_FAULT_N',
                  'DOCK_ABSENT','USB_ABSENT','BOOST_PG_RAW','UPPER_PG_RAW'):
        logic = Logic(nets, codes)
        s = normal.copy()
        assert logic.event(s) == off
        s.update(BOOST_REQ=True, STOP_IN=False)
        assert logic.event(s) == (True,False,False,False)
        s.update(BOOST_PG_RAW=True)
        logic.event(s)
        s.update(UPPER_REQ=True)
        assert logic.event(s) == (True,True,False,False)
        s.update(UPPER_PG_RAW=True, STOP_IN=True)
        logic.event(s)
        s.update(MOTOR_REQ=True)
        assert logic.event(s) == (True,True,True,False)
        s[fault] = not s[fault]
        output = logic.event(s)
        assert not output[2] and not output[3], fault
        if fault in ('RAILS_NRESET_RAW','PULSE_OK','PRESENT_IN','UPPER_PG_RAW','BOOST_PG_RAW'):
            assert output == off, fault
        s[fault] = not s[fault]
        assert logic.event(s) == output, fault
    for dock, usb, good, hb, rails, selected in product((False, True), repeat=6):
        logic = Logic(nets, codes)
        s = dict(normal, DOCK_ST=selected, DOCK_ABSENT=not dock, USB_ABSENT=not usb,
                 CHG_PG_RAW=good, PULSE_OK=hb, RAILS_NRESET_RAW=rails)
        assert logic.event(s) == off
        s['CHARGE_REQ'] = True
        assert logic.event(s) == (False,False,False, (dock != usb) and dock == selected and good and hb and rails)
        s['CHG_PG_RAW'] = False
        assert logic.event(s) == off
        s.update(CHG_PG_RAW=True, DOCK_ABSENT=True, USB_ABSENT=False, PULSE_OK=True, RAILS_NRESET_RAW=True)
        assert logic.event(s) == off
    # 双向直接切换，即使供电正常且许可请求保持高也不能重新授权。
    for dock in (False, True):
        logic = Logic(nets, codes)
        s = dict(normal, DOCK_ST=dock, DOCK_ABSENT=not dock, USB_ABSENT=dock, CHG_PG_RAW=True)
        logic.event(s)
        s['CHARGE_REQ'] = True
        assert logic.event(s)[3]
        s.update(DOCK_ST=not dock, DOCK_ABSENT=dock, USB_ABSENT=not dock)
        assert not logic.event(s)[3]
        s.update(DOCK_ST=dock, DOCK_ABSENT=not dock, USB_ABSENT=dock)
        assert not logic.event(s)[3]
        s['CHARGE_REQ'] = False
        logic.event(s)
        s['CHARGE_REQ'] = True
        assert logic.event(s)[3]
    print('A2: 9 frozen-request faults, 64 charge combinations and 2 direct source swaps verified')


def verify():
    """核对压缩工程、逐脚表、脚本、库焊盘以及不允许变化的外部接口。"""
    parts = design()
    nets = decode(BOARD)
    expected = {(r, i): n or 'NC' for r, _, _, pins, _ in parts for i, n in pins.items()}
    assert nets == expected == table(BOARD)
    assert len({r for r,*_ in parts}) == len(parts)
    baseline = table('AX-C01')
    for i in range(1, 12):
        ref = f'J{i}'
        # USB-C 的复合引脚号含字母，不能转成整数。
        expected_pins = {k:v for k,v in baseline.items() if k[0]==ref}
        assert expected_pins and {k:v for k,v in nets.items() if k[0]==ref} == expected_pins, ref
    report = audit(BOARD)
    saved = json.loads((BASE / BOARD / 'readback.json').read_text())
    assert saved['schematic_drc']==[] and saved['pages']==sorted({p[2] for p in parts})
    assert nets == {(r,i):n for r,pins in saved['nets'].items() for i,n in pins.items()}
    assert all(saved[k]==v for k,v in report.items())
    print('A2:',report['refs'],'parts,',len(nets),'pins,',report['library_pads'],'pads')
    with (BASE / BOARD / 'BOM.csv').open(encoding='utf-8-sig') as f:
        codes = {r['位号']:r['立创编号(参考)'] for r in csv.DictReader(f)}
    assert codes == {r:c for r,c,*_ in parts}
    exercise(nets, codes)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('请关闭 Python 优化模式')
    verify()
