"""从 AX-C01 A1 的 BOM 和逐脚表复算保护边界。复现风险不等于电气放行。"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(name):
    """读取带 BOM 的 EDA 导出清单。"""
    with (ROOT / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def evaluate():
    """按 review-A1.md 的手册条件做静态边界筛查，料号或接线变化时停止沿用旧结论。"""
    bom = {row['位号']: row for row in rows('BOM.csv')}
    pins = {(row['位号'], row['引脚号']): row['网络'] for row in rows('pins.csv')}

    def check(ref, part, nets):
        # 只检查参与本次计算的引脚，其余由三板逐脚回归覆盖。
        if bom[ref]['立创编号(参考)'] != part:
            raise ValueError(f'{ref} 已换料，请重新核查规格')
        for pin, net in nets.items():
            if pins[ref, str(pin)] != net:
                raise ValueError(f'{ref}.{pin} 已改线，请重新核查计算模型')

    def resistor(ref, part, top, bottom):
        check(ref, part, {1: top, 2: bottom})
        row = bom[ref]
        match = re.fullmatch(r'([0-9.]+)([mkM]?)Ω', row['标称值或用途'])
        if not match or '精度:±1%;' not in row['参数说明']:
            raise ValueError(f'{ref} 阻值或精度无法确认')
        return float(match[1]) * {'m': .001, '': 1, 'k': 1000, 'M': 1e6}[match[2]]

    check('U1', 'C359989', {1: 'DSG_G', 2: 'BP_CS', 3: 'CHG_G', 6: 'BAT_N'})
    check('Q1', 'C205986', {1: 'BAT_N', 4: 'DSG_G', 5: 'BP_FET_D'})
    check('Q2', 'C205986', {1: 'GND', 4: 'CHG_G', 5: 'BP_FET_D'})
    check('R2', 'C21190', {1: 'BP_CS', 2: 'GND'})
    check('U10', 'C50506', {3: 'MOT_ASEN', 6: 'MOT_BSEN', 12: 'VBAT'})
    sense = [resistor('R39', 'C2442604', 'MOT_ASEN', 'GND'),
             resistor('R40', 'C2442604', 'MOT_BSEN', 'GND')]
    # 升压输入端按带载 3.3 V。两路绕组峰值作为电池电流的叠加筛查项。
    base = 5.12 * 2.90 / (3.30 * .88) + .50
    current = base + sum(.240 / (.99 * r) for r in sense)
    # VOI1 取下限防误跳。10 A 仅为演算假设，不能从持续放电额定值推导。
    limit = 120 / current
    trip = 180 / 10
    load = resistor('R23', 'C14675', 'VBAT', 'VBAT_ADC') + resistor('R24', 'C14675', 'VBAT_ADC', 'GND')

    check('U2', 'C5455585', {2: 'CHG_IN'})
    check('U3', 'C3235557', {2: 'CHG_IN', 3: 'DOCK_5V', 4: 'DOCK_PR1', 5: 'DOCK_5V', 6: 'USB_VBUS'})
    check('D1', 'C1979056', {1: 'DOCK_5V', 2: 'GND'})
    check('D2', 'C1979056', {1: 'USB_VBUS', 2: 'GND'})
    high = resistor('R8', 'C4216', 'DOCK_5V', 'DOCK_PR1')
    low = resistor('R9', 'C25804', 'DOCK_PR1', 'GND')
    # 仅比较静态分压与 VREF，未计漏电、压降、动态切换或供电缺失时的回退。
    vmin = .92 * (1 + high * .99 / (low * 1.01))
    vmax = 1.08 * (1 + high * 1.01 / (low * .99))
    return current, limit, trip, load * 1.01 / 1000, vmin, vmax


if __name__ == '__main__':
    amps, limit, trip, load, vmin, vmax = evaluate()
    # 这些数值是 A1 基线的风险记录。不同版本须复审，不能把数值吻合视为保护通过。
    actual = (round(amps, 3), round(limit, 2), trip, load, round(vmin, 3), round(vmax, 3))
    if actual != (7.409, 16.20, 18, 202, 3.896, 4.716):
        raise ValueError(f'A1 计算边界发生变化，请重新复核 {actual}')
    print(f'A1 review: {amps:.3f} A scenario, Rpath < {limit:.2f} mOhm vs > {trip:.2f} mOhm for hypothetical 10 A trip')
    print(f'A1 review: R23+R24 <= {load:.1f} kOhm, PR1 {vmin:.3f}..{vmax:.3f} V (not sign-off)')
