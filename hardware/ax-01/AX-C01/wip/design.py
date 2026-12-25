# AX-C01 A1 底盘板网表定义。键为符号引脚号，值为网络名；None 表示 No-Connect。
P1 = '01 电池保护与充电'
P2 = '02 升压与上身供电'
P3 = '03 主控与接口'
P4 = '04 电机与传感器'

R = {  # 电阻
    '100R': 'C22775', '1k': 'C21190', '2k': 'C22975', '4k7': 'C23162', '5k1': 'C23186', '6k8': 'C23212',
    '10k': 'C25804', '22R': 'C23345', '33k': 'C4216', '47k': 'C25819', '56k': 'C23206', '100k': 'C14675',
    '140k': 'C22875', '182k': 'C22894', '267k': 'C22963', '825R': 'C50214', '1M': 'C22935', 'R27': 'C2442604',
}
C = {
    '100n': 'C1591', '1u': 'C5673', '4u7': 'C19666', '10u': 'C15850', '22u0805': 'C45783', '22u1206': 'C12891',
    '100u': 'C15008', '47n': 'C285123', '5n6': 'C1628', '2n2': 'C1604', '10n': 'C1589', '2u2': 'C87994',
}
HDR = {1: 'C492400', 2: 'C492401', 4: 'C2691448', 6: 'C492405', 8: 'C492407'}

parts = []  # (ref, lcsc, page, pins, bom)

def add(ref, lcsc, page, pins, bom=True):
    parts.append((ref, lcsc, page, pins, bom))

def r2(ref, val, page, a, b):
    add(ref, R[val], page, {'1': a, '2': b})

def c2(ref, val, page, a, b):
    add(ref, C[val], page, {'1': a, '2': b})

# ---------- 01 电池保护与充电 ----------
add('J1', HDR[2], P1, {'1': 'VBAT', '2': 'BAT_N'}, bom=False)          # 电池焊线
add('U1', 'C359989', P1, {'1': 'DSG_G', '2': 'BP_CS', '3': 'CHG_G', '4': None, '5': 'DW_VDD', '6': 'BAT_N'})
r2('R1', '100R', P1, 'VBAT', 'DW_VDD')
c2('C1', '100n', P1, 'DW_VDD', 'BAT_N')
r2('R2', '1k', P1, 'BP_CS', 'GND')
add('Q1', 'C205986', P1, {'1': 'BAT_N', '2': 'BAT_N', '3': 'BAT_N', '4': 'DSG_G', '5': 'BP_FET_D', '6': 'BP_FET_D', '7': 'BP_FET_D', '8': 'BP_FET_D', '9': 'BP_FET_D'})
add('Q2', 'C205986', P1, {'1': 'GND', '2': 'GND', '3': 'GND', '4': 'CHG_G', '5': 'BP_FET_D', '6': 'BP_FET_D', '7': 'BP_FET_D', '8': 'BP_FET_D', '9': 'BP_FET_D'})
add('U2', 'C5455585', P1, {'1': 'SYS', '2': 'CHG_IN', '3': 'CHG_SW', '4': 'CHG_SW', '5': 'GND', '6': 'CHG_ENB', '7': 'CHG_NTC', '8': 'GND',
                            '9': 'CHG_STAT_N', '10': 'GND', '11': 'CHG_ISET1', '12': 'CHG_ISET2', '13': 'USB_DET', '14': 'VBAT', '15': 'SYS', '16': 'VBAT', '17': 'GND'})
add('L2', 'C167957', P1, {'1': 'CHG_SW', '2': 'SYS'})
c2('C2', '10u', P1, 'CHG_IN', 'GND')
c2('C3', '10u', P1, 'CHG_IN', 'GND')
c2('C4', '22u0805', P1, 'SYS', 'GND')
c2('C5', '22u0805', P1, 'SYS', 'GND')
c2('C6', '10u', P1, 'VBAT', 'GND')
r2('R3', '825R', P1, 'CHG_ISET1', 'GND')
r2('R4', '2k', P1, 'CHG_ISET2', 'GND')
r2('R5', '10k', P1, 'CHG_IN', 'CHG_NTC')
add('RT1', 'C13564', P1, {'1': 'CHG_NTC', '2': 'GND'})
# 默认禁止充电。MCU 只驱动栅极，不能直接承受 5 V 上拉。
r2('R6', '10k', P1, 'CHG_ENB', 'CHG_IN')
add('Q5', 'C49195711', P1, {'1': 'CHG_ALLOW', '2': 'GND', '3': 'CHG_ENB'})
r2('R64', '100k', P1, 'CHG_ALLOW', 'GND')
r2('R7', '10k', P1, 'CHG_STAT_N', '3V3')
add('U3', 'C3235557', P1, {'1': 'GND', '2': 'CHG_IN', '3': 'DOCK_5V', '4': 'DOCK_PR1', '5': 'DOCK_5V', '6': 'USB_VBUS', '7': 'CHG_IN', '8': 'DOCK_ST'})
r2('R8', '33k', P1, 'DOCK_5V', 'DOCK_PR1')
r2('R9', '10k', P1, 'DOCK_PR1', 'GND')
r2('R10', '10k', P1, 'DOCK_ST', '3V3')
# ST 开漏。VIN1 供电时释放，Q4 导通选 ISET1。VIN2 供电时 ST 低，R62 选 ISET2。
add('Q4', 'C49195711', P1, {'1': 'DOCK_ST', '2': 'GND', '3': 'USB_DET'})
r2('R62', '4k7', P1, 'CHG_IN', 'USB_DET')
r2('R63', '100k', P1, 'DOCK_ST', 'GND')
c2('C7', '1u', P1, 'DOCK_5V', 'GND')
c2('C8', '1u', P1, 'USB_VBUS', 'GND')
add('D1', 'C1979056', P1, {'1': 'DOCK_5V', '2': 'GND'})
add('D2', 'C1979056', P1, {'1': 'USB_VBUS', '2': 'GND'})
add('J2', HDR[1], P1, {'1': 'DOCK_5V'}, bom=False)   # 肚皮正极焊盘
add('J3', HDR[1], P1, {'1': 'GND'}, bom=False)       # 肚皮负极焊盘（前）
add('J4', HDR[1], P1, {'1': 'GND'}, bom=False)       # 肚皮负极焊盘（后）

# ---------- 02 升压与上身供电 ----------
add('U4', 'C87357', P2, {'1': 'BST_VCC', '2': 'BOOST_EN', '3': 'BST_FSW', '4': 'BST_SW', '5': 'BST_SW', '6': 'BST_SW', '7': 'BST_SW', '8': 'BST_BOOT',
                          '9': 'VBAT', '10': 'BST_SS', '11': 'GND', '12': 'GND', '13': None, '14': 'BOOST_OUT', '15': 'BOOST_OUT', '16': 'BOOST_OUT',
                          '17': 'BST_FB', '18': 'BST_COMP', '19': 'BST_ILIM', '20': 'GND', '21': 'GND'})
add('L1', 'C167228', P2, {'1': 'VBAT', '2': 'BST_SW'})
r2('R11', '267k', P2, 'BST_SW', 'BST_FSW')
c2('C9', '100n', P2, 'BST_BOOT', 'BST_SW')
c2('C10', '4u7', P2, 'BST_VCC', 'GND')
c2('C11', '47n', P2, 'BST_SS', 'GND')
r2('R12', '182k', P2, 'BOOST_OUT', 'BST_FB')
r2('R13', '56k', P2, 'BST_FB', 'GND')
r2('R14', '6k8', P2, 'BST_COMP', 'BST_CZ')
c2('C12', '5n6', P2, 'BST_CZ', 'GND')
r2('R15', '140k', P2, 'BST_ILIM', 'GND')
c2('C13', '22u1206', P2, 'VBAT', 'GND')
c2('C14', '22u1206', P2, 'VBAT', 'GND')
c2('C15', '100n', P2, 'VBAT', 'GND')
for i in range(16, 20):
    c2(f'C{i}', '22u1206', P2, 'BOOST_OUT', 'GND')
c2('C20', '100n', P2, 'BOOST_OUT', 'GND')
r2('R16', '100k', P2, 'BOOST_EN', 'GND')
add('U5', 'C122837', P2, {'1': 'BOOST_OUT', '2': 'BOOST_OUT', '3': 'C5V_ON', '4': 'BOOST_OUT', '5': 'GND', '6': 'LSW_CT', '7': 'C_5V', '8': 'C_5V', '9': 'GND'})
c2('C21', '2n2', P2, 'LSW_CT', 'GND')
r2('R17', '100k', P2, 'C5V_ON', 'GND')
r2('R18', '10k', P2, 'C5V_EN', 'C5V_ON')
c2('C22', '10u', P2, 'C_5V', 'GND')
add('U6', 'C19653', P2, {'1': 'C5V_ON', '2': 'GND', '3': None, '4': None, '5': 'UV_SENSE', '6': 'VBAT'})
r2('R19', '1M', P2, 'VBAT', 'UV_SENSE')
r2('R20', '140k', P2, 'UV_SENSE', 'GND')
c2('C23', '100n', P2, 'VBAT', 'GND')
r2('R21', '100k', P2, 'C_5V', 'C5V_ADC')
r2('R22', '47k', P2, 'C5V_ADC', 'GND')
r2('R23', '100k', P2, 'VBAT', 'VBAT_ADC')
r2('R24', '100k', P2, 'VBAT_ADC', 'GND')
c2('C39', '100n', P2, 'C5V_ADC', 'GND')
c2('C24', '100n', P2, 'VBAT_ADC', 'GND')
add('U7', 'C485517', P2, {'1': 'SYS', '2': 'GND', '3': 'SYS', '4': None, '5': '3V3'})
c2('C25', '1u', P2, 'SYS', 'GND')
c2('C26', '10u', P2, '3V3', 'GND')
add('J5', HDR[8], P2, {'1': 'C_5V', '2': 'C_5V', '3': 'GND', '4': 'GND', '5': 'C_RX', '6': 'C_TX', '7': 'C_STOP_N', '8': 'PRESENT_N'}, bom=False)
r2('R25', '1k', P2, 'C_RX', 'MCU_RXD1')
r2('R26', '10k', P2, 'MCU_RXD1', '3V3')
r2('R27', '1k', P2, 'MCU_TXD1', 'C_TX')
r2('R28', '1k', P2, 'C_STOP_N', 'STOP_IN')
r2('R29', '10k', P2, 'STOP_IN', 'GND')
r2('R30', '1k', P2, 'PRESENT_N', 'PRESENT_IN')
r2('R31', '10k', P2, 'PRESENT_IN', '3V3')

# ---------- 03 主控与接口 ----------
esp = {'1': 'GND', '2': 'GND', '3': '3V3', '4': 'BOOT', '5': 'CLIFF_FL', '6': 'CLIFF_FR', '7': 'DOCK_ST', '8': 'CLIFF_RL', '9': 'CLIFF_RR',
       '10': 'VBAT_ADC', '11': 'C5V_ADC', '12': 'ENC_LA', '13': 'ENC_LB', '14': 'ENC_RA', '15': 'ENC_RB', '16': 'MOT_AIN1', '17': 'MOT_AIN2',
       '18': 'MOT_BIN1', '19': 'MOT_BIN2', '20': 'MOT_SLEEP_N', '21': 'MOT_FAULT_N', '22': 'I2C_SDA', '23': 'USB_DN', '24': 'USB_DP',
       '25': 'I2C_SCL', '26': 'CHG_STAT_N', '27': 'C5V_EN', '28': 'TOF_XSHUT_F', '29': 'TOF_XSHUT_R', '30': 'CHG_ALLOW', '31': 'IR_RX_F',
       '32': 'IR_RX_R', '33': 'CLIFF_LED_EN', '34': 'MCU_RXD1', '35': 'MCU_TXD1', '36': 'STOP_IN', '37': 'PRESENT_IN', '38': 'BOOST_EN',
       '39': 'DBG_TX', '40': 'DBG_RX', '41': 'STATUS_LED', '42': 'GND', '43': 'GND', '44': None, '45': 'ESP_EN'}
for i in range(46, 61):
    esp[str(i)] = 'GND'
esp['GND'] = 'GND'
add('U8', 'C2913206', P3, esp)
c2('C27', '10u', P3, '3V3', 'GND')
c2('C28', '100n', P3, '3V3', 'GND')
c2('C29', '100n', P3, '3V3', 'GND')
r2('R32', '10k', P3, '3V3', 'ESP_EN')
c2('C30', '1u', P3, 'ESP_EN', 'GND')
add('SW1', 'C692458', P3, {'1': 'GND', '2': 'ESP_EN', '3': 'GND', '4': 'GND'})
r2('R33', '10k', P3, '3V3', 'BOOT')
add('SW2', 'C692458', P3, {'1': 'BOOT', '2': 'GND', '3': 'GND', '4': 'GND'})
r2('R34', '1k', P3, 'STATUS_LED', 'LED_A')
add('LED1', 'C12624', P3, {'2': 'LED_A', '1': 'GND'})
add('J6', 'C165948', P3, {'A4B9': 'USB_VBUS', 'B4A9': 'USB_VBUS', 'A1B12': 'GND', 'B1A12': 'GND', 'A5': 'USB_CC1', 'B5': 'USB_CC2',
                          'A6': 'USB_DP_C', 'B6': 'USB_DP_C', 'A7': 'USB_DN_C', 'B7': 'USB_DN_C', 'A8': None, 'B8': None,
                          '1': 'GND', '2': 'GND', '3': 'GND', '4': 'GND'})
r2('R35', '5k1', P3, 'USB_CC1', 'GND')
r2('R36', '5k1', P3, 'USB_CC2', 'GND')
add('U9', 'C2827654', P3, {'1': 'USB_DN_C', '6': 'USB_DN_C', '3': 'USB_DP_C', '4': 'USB_DP_C', '5': 'USB_VBUS', '2': 'GND'})
r2('R37', '22R', P3, 'USB_DP_C', 'USB_DP')
r2('R38', '22R', P3, 'USB_DN_C', 'USB_DN')
add('J7', HDR[4], P3, {'1': '3V3', '2': 'DBG_TX', '3': 'DBG_RX', '4': 'GND'}, bom=False)

# ---------- 04 电机与传感器 ----------
add('U10', 'C50506', P4, {'1': 'MOT_SLEEP_N', '2': 'MOT_L_P', '3': 'MOT_ASEN', '4': 'MOT_L_N', '5': 'MOT_R_N', '6': 'MOT_BSEN', '7': 'MOT_R_P',
                           '8': 'MOT_FAULT_N', '9': 'MOT_BIN1', '10': 'MOT_BIN2', '11': 'MOT_VCP', '12': 'VBAT', '13': 'GND', '14': 'MOT_VINT',
                           '15': 'MOT_AIN2', '16': 'MOT_AIN1', '17': 'GND'})
r2('R39', 'R27', P4, 'MOT_ASEN', 'GND')
r2('R40', 'R27', P4, 'MOT_BSEN', 'GND')
c2('C31', '10n', P4, 'MOT_VCP', 'VBAT')
c2('C32', '2u2', P4, 'MOT_VINT', 'GND')
c2('C33', '10u', P4, 'VBAT', 'GND')
c2('C34', '100u', P4, 'VBAT', 'GND')
c2('C35', '100u', P4, 'VBAT', 'GND')
c2('C36', '100n', P4, 'VBAT', 'GND')
r2('R41', '100k', P4, 'MOT_SLEEP_N', 'GND')
r2('R42', '10k', P4, 'MOT_FAULT_N', '3V3')
add('J8', HDR[6], P4, {'1': 'MOT_L_P', '2': 'MOT_L_N', '3': '3V3', '4': 'GND', '5': 'ENC_LA', '6': 'ENC_LB'}, bom=False)
add('J9', HDR[6], P4, {'1': 'MOT_R_P', '2': 'MOT_R_N', '3': '3V3', '4': 'GND', '5': 'ENC_RA', '6': 'ENC_RB'}, bom=False)
for i, n in zip(range(43, 47), ['ENC_LA', 'ENC_LB', 'ENC_RA', 'ENC_RB']):
    r2(f'R{i}', '10k', P4, n, '3V3')
add('Q3', 'C49195711', P4, {'1': 'CLIFF_LED_EN', '2': 'GND', '3': 'CLIFF_LED_K'})
r2('R47', '100k', P4, 'CLIFF_LED_EN', 'GND')
for k, (u, ra, rc, n) in enumerate([('U11', 'R48', 'R52', 'FL'), ('U12', 'R49', 'R53', 'FR'), ('U13', 'R50', 'R54', 'RL'), ('U14', 'R51', 'R55', 'RR')]):
    add(u, 'C63451', P4, {'1': 'CLIFF_LED_K', '2': f'CLF_A_{n}', '3': f'CLIFF_{n}', '4': 'GND'})
    r2(ra, '100R', P4, '3V3', f'CLF_A_{n}')
    r2(rc, '10k', P4, '3V3', f'CLIFF_{n}')
for u, rv, cv, rp, n in [('U15', 'R56', 'C37', 'R58', 'F'), ('U16', 'R57', 'C38', 'R59', 'R')]:
    add(u, 'C72048', P4, {'1': f'IR_RX_{n}', '2': 'GND', '3': f'IR_VCC_{n}'})
    r2(rv, '100R', P4, '3V3', f'IR_VCC_{n}')
    c2(cv, '4u7', P4, f'IR_VCC_{n}', 'GND')
    r2(rp, '10k', P4, f'IR_RX_{n}', '3V3')
add('J10', HDR[6], P4, {'1': '3V3', '2': 'GND', '3': 'I2C_SCL', '4': 'I2C_SDA', '5': 'TOF_XSHUT_F', '6': None}, bom=False)
add('J11', HDR[6], P4, {'1': '3V3', '2': 'GND', '3': 'I2C_SCL', '4': 'I2C_SDA', '5': 'TOF_XSHUT_R', '6': None}, bom=False)
r2('R60', '4k7', P4, 'I2C_SDA', '3V3')
r2('R61', '4k7', P4, 'I2C_SCL', '3V3')

# 每页只放一个功能块，保证全部器件落在 A4 图框内。
PAGES = ['01 电池保护与充电', '02 升压与上身供电', '03 欠压、电量检测与磁吸座', '04 主控', '05 输入选源、USB 与调试口',
         '06 电机驱动与编码器', '07 防跌落、红外与测距']
_move = {}
for r in 'U6 R19 R20 C23 R21 R22 R23 R24 C24 C39 U7 C25 C26 J5 R25 R26 R27 R28 R29 R30 R31'.split(): _move[r] = PAGES[2]
for r in 'U3 R8 R9 R10 Q4 R62 R63 C7 C8 D1 D2 J2 J3 J4 J6 R35 R36 U9 R37 R38 J7'.split(): _move[r] = PAGES[4]
for r in 'Q3 R47 U11 U12 U13 U14 R48 R49 R50 R51 R52 R53 R54 R55 U15 U16 R56 R57 C37 C38 R58 R59 J10 J11 R60 R61'.split(): _move[r] = PAGES[6]
_ren = {P1: PAGES[0], P2: PAGES[1], P3: PAGES[3], P4: PAGES[5]}
parts[:] = [(r, c, _move.get(r, _ren[p]), pins, b) for r, c, p, pins, b in parts]

if __name__ == '__main__':
    import collections
    refs = [p[0] for p in parts]
    assert len(refs) == len(set(refs)), [r for r, n in collections.Counter(refs).items() if n > 1]
    nets = collections.Counter()
    for ref, lcsc, page, pins, bom in parts:
        for n in pins.values():
            if n: nets[n] += 1
    single = [n for n, k in nets.items() if k < 2]
    print(len(parts), 'parts', len(nets), 'nets', 'single-pin:', single)
    if single or set(p[2] for p in parts) != set(PAGES):
        raise ValueError('网络或图页不完整')
