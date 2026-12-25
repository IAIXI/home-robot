"""连接器及外接天线候选的空间筛查，所有插座尺寸均为分配上限。"""
from math import hypot

from board_trial import POSTS, POST_R, edge_distance, shape_groups
from placement_trial import ROOT, overlap, render, verify

PORTS = {
    'J5 联板': (10.3,-11.0,17.5,4.0),
    'J8 左电机': (-30.0,-38.0,-19.0,-33.1),
    'J9 右电机': (10.5,-29.0,17.5,-18.0),
    'J10 前 ToF': (10.0,22.5,14.3,31.0),
    'J11 后 ToF': (-14.0,11.5,-9.7,20.0),
}
CABLES = {
    'J5': (10.3,-6,17.5,6),
    'J8': (-30,-44,-19,-38),
    'J9': (10.5,-33,17.5,-29),
    'J10': (10,31,14,33),
    'J11': (-13.5,9.5,-9.8,11.5),
}
REMOTE_ANTENNA = (-10,53,10,59)
# JST PHD 板端本体 5.0 × 9.9 mm，沿现有 J5 预算的长边摆放。
J5_PHD = (11.4,-8.45,16.4,1.45)

# 表贴 GH 避免 J9 尾脚穿到背面触点区。SH 供五根有效的 ToF 信号。
BODIES = {
    'J5 联板': (5.0, 9.9),
    'J8 左电机': (10.75, 4.32),
    'J9 右电机': (4.32, 10.75),
    'J10 前 ToF': (3.6, 7.0),
    'J11 后 ToF': (3.6, 7.0),
}


def candidate_bodies():
    """居中叠入实物宽度和长度，并保留待核装配公差。"""
    result = {}
    for name,(w,h) in BODIES.items():
        a,b,c,d = PORTS[name]
        x,y=(a+c)/2,(b+d)/2
        assert c-a>w and d-b>h, name
        result[name]=(x-w/2,y-h/2,x+w/2,y+h/2)
    return result



def verify_ports(parts):
    """检查插座本体和指定的出线路径，区分板上本体与跨板边的线。"""
    a,b,c,d = PORTS['J5 联板']
    u,v,w,z = J5_PHD
    assert a<u<w<c and b<v<z<d
    candidate_bodies()
    groups = shape_groups()
    obstacles = {**parts}
    for layer in ('BATTERY_KEEP','J1_BODY','J1_CABLE_KEEP','DRIVE_KEEP'):
        obstacles.update({f'{layer}.{i}':r for i,r in enumerate(groups[layer])})
    for name,r in PORTS.items():
        a,b,c,d = r
        assert min(edge_distance(x,y) for x,y in ((a,b),(a,d),(c,b),(c,d))) > 0, name
        for other,p in obstacles.items():
            assert not overlap(r,p), (name,other)
        for x,y in POSTS:
            assert hypot(max(a-x,0,x-c),max(b-y,0,y-d))>POST_R, name
        obstacles[name]=r

    # J5 线从自身上方出，其他线从端部离开。允许路径落在自身插座投影。
    for port,r in CABLES.items():
        a,b,c,d=r
        for other,p in obstacles.items():
            if other.startswith(port+' '):
                continue
            assert not overlap(r,p), ('harness',port,other)
        for x,y in POSTS:
            assert hypot(max(a-x,0,x-c),max(b-y,0,y-d))>POST_R, ('harness',port)


def preview(parts):
    """在关键器件图上叠加连接器、出线走廊和待核外接天线的位置。"""
    base=render(parts, rf_overlay=False)
    base=base.replace('AX-C01 关键器件试摆','AX-C01 连接器与天线位置试排')
    def rectangle(r,color,alpha,dashed=''):
        x,y,u,v=r
        a,b=301+5*x,335-5*v
        return f'<rect x="{a:g}" y="{b:g}" width="{(u-x)*5:g}" height="{(v-y)*5:g}" fill="{color}" fill-opacity="{alpha}" stroke="{color}" {dashed}/>'
    overlay=[rectangle(REMOTE_ANTENNA,'#a5406c',.17),
             '<text x="367" y="54" font-size="13">外接天线候选</text>']
    for name,r in CABLES.items():
        overlay.append(rectangle(r,'#376648',.13,'stroke-dasharray="3 3"'))
    for name,r in PORTS.items():
        overlay.append(rectangle(r,'#376648',.38))
        a,b,c,d=r
        overlay.append(f'<text x="{301+2.5*(a+c):g}" y="{338-2.5*(b+d):g}" font-size="10" text-anchor="middle">{name.split()[0]}</text>')
    for name,r in candidate_bodies().items():
        overlay.append(rectangle(r,'#19553e',.62))
        a,b,c,d=r
        overlay.append(f'<text x="{301+2.5*(a+c):g}" y="{338-2.5*(b+d):g}" font-size="9" fill="white" text-anchor="middle">{name.split()[0]}</text>')
    overlay.extend([
        '<text x="535" y="351" font-size="15">绿色为插座占位，深绿为候选本体。</text>',
        '<text x="535" y="382" font-size="15">车头粉色为外接天线位置候选。</text>',
        '<text x="535" y="413" font-size="14">J5 需复核功率触点、线规和温升。</text>',
        '<text x="535" y="444" font-size="14">仍需验证插拔高度、固定及壳体。</text>',
    ])
    return base.replace('</g></svg>','\n'.join(overlay)+'\n</g></svg>')


if __name__ == '__main__':
    parts=verify()
    verify_ports(parts)
    (ROOT/'AX-C01-connector-trial.svg').write_text(preview(parts),encoding='utf-8')
    print(f'{len(PORTS)} port bodies and {len(CABLES)} preliminary harness routes passed')
