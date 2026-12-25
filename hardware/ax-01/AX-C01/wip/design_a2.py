"""AX-C01 A2 待审稿。从 A1 复制引脚映射，新增保护页，不回写历史设计。"""
from collections import Counter
import design as a1

PAGES = a1.PAGES + ['08 底座与 USB 输入保护', '09 供电监测与心跳', '10 上身分级许可',
                    '11 电机停车互锁', '12 外部供电检测与充电', '13 监测回读', '14 掉压保护与复位', '15 充电来源锁存']
INPUT, WATCH, POWER, DRIVE, CHARGE, READ, HOLD, BIND = PAGES[7:]
parts = [(r, c, pg, pins.copy(), buy) for r, c, pg, pins, buy in a1.parts]
base = {r: pins for r, _, _, pins, _ in parts}
res = dict(a1.R, precision10='C95204', precision28='C861282', precision6='C728595',
           dock_limit='C13167', usb_limit='C269508')


def put(page, ref, code, *nets):
    """按库引脚编号 1..N 录入，None 为明确不接。"""
    parts.append((ref, code, page, {str(i): n for i, n in enumerate(nets, 1)}, True))


def resistor(page, num, value, a, b='GND'):
    """分压和偏置电阻按网络两端定义。"""
    put(page, f'R{num}', res[value], a, b)


def chip(page, num, code, *nets):
    """每颗监测和逻辑 IC 配本地 100 nF 旁路。"""
    put(page, f'U{num}', code, *nets)
    put(page, f'C{100+num}', a1.C['100n'], '3V3', 'GND')


def invert(page, num, a, y):
    """施密特反相器整形输入。"""
    chip(page, num, 'C7835', None, a, 'GND', y, '3V3')


def gate(page, num, y, a, b, c=None):
    """两输入与门和三输入与门的引脚顺序不同。"""
    if c is None:
        chip(page, num, 'C7666', a, b, 'GND', y, '3V3')
    else:
        chip(page, num, 'C22046', a, 'GND', b, y, '3V3', c)


def latch(page, num, request, clear_n, output):
    """异步清零后必须再有请求上升沿。与原请求相与，撤销请求立即关断。"""
    chip(page, num, 'C840104', request, '3V3', None, 'GND', output+'_Q', clear_n, '3V3', '3V3')
    gate(page, num+1, output, request, output+'_Q')


# 电源入口在 TVS 之后、选源之前分别限流。U9 仍接 USB 接口侧。
base['U3'].update({'3': 'DOCK_SAFE', '5': 'DOCK_SAFE', '6': 'USB_SAFE'})
base['R8']['1']='DOCK_SAFE'
for i, (key, raw, limit) in enumerate([('DOCK','DOCK_5V','dock_limit'), ('USB','USB_VBUS','usb_limit')]):
    safe, uv, ov, mid, ramp, ilm = [key+'_'+s for s in ['SAFE','UV','OV','MID','RAMP','ILM']]
    put(INPUT, f'U{17+i}', 'C3662793', uv, ov, None, None, raw, safe, ramp, 'GND', ilm, None)
    n = 65 + i*7
    resistor(INPUT,n,'precision28', raw,uv)
    resistor(INPUT,n+1,'precision10', uv)
    resistor(INPUT,n+2,'precision28', raw,mid)
    resistor(INPUT,n+3,'precision6', mid,ov)
    resistor(INPUT,n+4,'precision10', ov)
    resistor(INPUT,n+5,limit, ilm)
    resistor(INPUT,n+6,'10k', safe)
    put(INPUT, f'C{40+2*i}', a1.C['2n2'], ramp, 'GND')
    put(INPUT, f'C{41+2*i}', a1.C['1u'], safe, 'GND')

# U6 与本地 3.3 V 监控器共开漏复位。三路 5 V 另设独立监测。
base['U6']['1']='RAILS_NRESET_RAW'
for i, (rail, net) in enumerate([('3V3','RAILS_NRESET'), ('BOOST_OUT','BOOST_PG'),
                                  ('C_5V','UPPER_PG'), ('CHG_IN','CHG_PG')]):
    net += '_RAW'
    chip(WATCH,19+i,'C43698' if not i else 'C134123',net,'GND',None,None,rail,'3V3')
    resistor(WATCH,79+i,'4k7',net,'3V3')
# N8 专用 IO26 作心跳，充电状态改由扩展器采集。不可给 N4R2 用。
base['U8'].update({'26':'LOOP_HB','20':'MOTOR_REQ','27':'UPPER_REQ','38':'BOOST_REQ','30':'CHARGE_REQ'})
chip(WATCH,23,'C352969','GND','LOOP_HB','RAILS_NRESET_RAW','GND','PULSE_OK','HB_C','HB_RC','3V3')
resistor(WATCH,83,'100k','HB_RC','3V3')
resistor(WATCH,84,'10k','LOOP_HB')
put(WATCH,'C44',a1.C['1u'],'HB_RC','HB_C')
for i, name in enumerate(['BOOST_REQ','UPPER_REQ','MOTOR_REQ','CHARGE_REQ']):
    resistor(WATCH,85+i,'10k',name)

# 供电许可不依赖上身 STOP，避免上电死锁。
invert(POWER,24,'PRESENT_IN','ATTACHED')
gate(POWER,25,'ALIVE','HB_OK','RAILS_NRESET')
invert(POWER,26,'CHARGE_REQ','NO_CHARGE')
gate(POWER,27,'POWER_OK','ALIVE','ATTACHED','NO_CHARGE')
latch(POWER,28,'BOOST_REQ','POWER_OK','BOOST_EN')
gate(POWER,30,'UPPER_OK','BOOST_EN','BOOST_PG','POWER_OK')
latch(POWER,31,'UPPER_REQ','UPPER_OK','C5V_EN')

# 电机单独清零。停止、掉电、驱动故障或外电接入皆不依赖软件轮询。
gate(DRIVE,33,'LINK_OK','UPPER_OK','C5V_EN','UPPER_PG')
gate(DRIVE,34,'STOP_RELEASE','STOP_IN','MOT_FAULT_N','NO_EXTERNAL')
gate(DRIVE,35,'DRIVE_OK','LINK_OK','STOP_RELEASE')
latch(DRIVE,36,'MOTOR_REQ','DRIVE_OK','MOT_SLEEP_N')

# 入口检测用独立 MOS 下拉，不将接口电压直接送入 3V3 逻辑。
for i, (key,raw) in enumerate([('DOCK','DOCK_5V'),('USB','USB_VBUS')]):
    resistor(CHARGE,89+3*i,'10k',raw,key+'_G')
    resistor(CHARGE,90+3*i,'100k',key+'_G')
    put(CHARGE,f'Q{6+i}','C49195711',key+'_G','GND',key+'_ABSENT')
    resistor(CHARGE,91+3*i,'4k7',key+'_ABSENT','3V3')
gate(DRIVE,38,'NO_EXTERNAL','DOCK_ABSENT','USB_ABSENT')
chip(CHARGE,39,'C402161','DOCK_ABSENT','USB_ABSENT','GND','ONE_SOURCE','3V3')
invert(CHARGE,40,'BOOST_REQ','NO_BOOST')
gate(CHARGE,41,'SOURCE_OK','CHG_PG','ALIVE','ONE_SOURCE')
gate(CHARGE,42,'CHARGE_OK','SOURCE_OK','NO_BOOST')
latch(CHARGE,43,'CHARGE_REQ','CHARGE_OK','CHARGE_GATE')

# 底盘独立 I2C 总线，只读使用。P0..7 均保持输入，INT 不接。
signals=['BOOST_PG','UPPER_PG','CHG_PG','CHG_STAT_N','DOCK_ABSENT','USB_ABSENT','HB_OK','RAILS_NRESET']
inputs=['SENSE_'+s for s in signals]
for i, name in enumerate(signals):
    # 限制扩展器误写输出对硬件清零链的影响，开漏上拉仍须核对最坏电平。
    resistor(READ,95+i,'33k',name,inputs[i])
chip(READ,45,'C783615','GND','GND','GND',*inputs[:4],'GND',*inputs[4:],None,'I2C_SCL','I2C_SDA','3V3')

# 原始监测信号先过施密特缓冲。上电时 PG 低不阻止启动，就绪后掉压则清除既有许可。
for i, name in enumerate(['BOOST_PG','UPPER_PG','CHG_PG','RAILS_NRESET']):
    chip(HOLD,46+i,'C10425',None,name+'_RAW','GND',name,'3V3')
for i, key in enumerate(['BOOST','UPPER']):
    # 已就绪标志仅由请求回低清除，不用门控后的 EN 清除，避免自复位。
    chip(HOLD,50+2*i,'C840104',key+'_PG','3V3',key+'_UNSEEN','GND',None,key+'_REQ','3V3','3V3')
    chip(HOLD,51+2*i,'C10096',key+'_PG',key+'_UNSEEN','GND',key+'_INTACT','3V3')
gate(HOLD,54,'HB_OK','PULSE_OK','BOOST_INTACT','UPPER_INTACT')

# 即使两次选择之间没有低电平间隙，也必须撤销原授权，不能把它转移到另一输入。
invert(BIND,55,'DOCK_ST','USB_SELECTED')
invert(BIND,56,'USB_SELECTED','DOCK_SELECTED')
gate(BIND,57,'DOCK_VALID','CHARGE_OK','USB_ABSENT','DOCK_SELECTED')
gate(BIND,58,'USB_VALID','CHARGE_OK','DOCK_ABSENT','USB_SELECTED')
for i,key in enumerate(['DOCK','USB']):
    chip(BIND,59+i,'C840104','CHARGE_REQ','3V3',None,'GND',key+'_GRANT',key+'_VALID','3V3','3V3')
chip(BIND,61,'C10096','DOCK_GRANT','USB_GRANT','GND','SOURCE_GRANT','3V3')
gate(BIND,62,'CHG_ALLOW','SOURCE_GRANT','CHARGE_GATE')

if __name__ == '__main__':
    refs = [r for r,*_ in parts]
    nets = Counter(n for _,_,_,pins,_ in parts for n in pins.values() if n)
    assert len(refs)==len(set(refs)) and min(nets.values())>=2
    assert set(p[2] for p in parts)==set(PAGES)
    print(len(parts), 'parts', len(nets), 'nets', Counter(p[2][:2] for p in parts))
