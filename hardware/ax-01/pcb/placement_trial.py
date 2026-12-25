"""关键器件的顶视空间筛查，不生成 PCB 铜层或制造文件。"""
from board_trial import OUTLINE, POSTS, POST_R, edge_distance, shape_groups
from math import hypot
from pathlib import Path

ROOT = Path(__file__).resolve().parent

BLOCKS = {
    '主控': ((-29.3,20.5,-13.8,41.0), '#3e64b0'),
    '升压与上身供电': ((-33,-11,-12,18), '#208878'),
    '电机驱动': ((-32,-33,-12,-14), '#8b54a2'),
    '输入与充电': ((12,9,33,30), '#b57620'),
    'USB-C': ((16,31,27,41), '#14769b'),
}
# 库封装占位取较大的轴向包络。端口和高电流铜箔空间另查。
PARTS = {
    'U8': ('主控',-21.5,30.75,15.4,20.5),
    'L1': ('升压与上身供电',-25.8,4,11.5,10.5),
    'U4': ('升压与上身供电',-17,4,5.5,4.5),
    'U5': ('升压与上身供电',-16,-2,3,3),
    'C16–19': ('升压与上身供电',-24,-6.5,15,3.5),
    'U10': ('电机驱动',-23,-21,6.4,5.5),
    'R39/40': ('电机驱动',-17,-23,4,7.5),
    'C34/35': ('电机驱动',-26,-29,8,4),
    'U2': ('输入与充电',23,20,4,4),
    'L2': ('输入与充电',28,20,5.5,5.5),
    'U3': ('输入与充电',17,22,3,3),
    'U17': ('输入与充电',17,15,3,3),
    'U18': ('输入与充电',25,27,3,3),
    'D1': ('输入与充电',25,12,6,3),
    'D2': ('输入与充电',18,27,6,3),
    'U9': ('USB-C',19,33.5,3.5,3),
    'J6': ('USB-C',21.5,38,9,5),
}


def overlap(a,b):
    """矩形内部是否有重叠，边界相接不算净距。"""
    return min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1])


def verify():
    """核对分区与概念占位、相邻器件。未进行电气或热设计验证。"""
    occupied = shape_groups()
    for name, ((a,b,c,d), _) in BLOCKS.items():
        assert min(edge_distance(x,y) for x,y in ((a,b),(a,d),(c,b),(c,d)))>0, name
        for x,y in POSTS:
            assert hypot(max(a-x,0,x-c),max(b-y,0,y-d))>POST_R, (name,x,y)
        for keep in ('BATTERY_KEEP','J1_BODY','J1_CABLE_KEEP','DRIVE_KEEP'):
            assert not any(overlap((a,b,c,d),p) for p in occupied[keep]), (name,keep)
    used = {}
    for ref,(group,x,y,w,h) in PARTS.items():
        a,b,c,d=BLOCKS[group][0]
        r=(x-w/2,y-h/2,x+w/2,y+h/2)
        assert a<=r[0] and b<=r[1] and c>=r[2] and d>=r[3], ref
        for prior, other in used.items():
            assert not overlap(r,other), (ref,prior)
        used[ref]=r
    return used


def render(parts, rf_overlay=True):
    """绘制保留区、分区和主要器件的一个统一比例顶视图。"""
    def point(x,y):
        return 301+5*x,335-5*y

    def rect(area, fill, alpha):
        x,y,u,v=area
        a,b=point(x,v)
        return f'<rect x="{a:g}" y="{b:g}" width="{(u-x)*5:g}" height="{(v-y)*5:g}" fill="{fill}" fill-opacity="{alpha}" stroke="{fill}"/>'

    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 915 630">',
         '<rect width="915" height="630" fill="#f8fafc"/>',
         '<g font-family="system-ui, PingFang SC, sans-serif" fill="#21344a">',
         '<text x="43" y="39" font-size="25" font-weight="700">AX-C01 关键器件试摆</text>',
         '<text x="44" y="66" font-size="15">顶视 · 69 × 82 mm 参考板框 · 车头朝上</text>']
    poly=' '.join('%g,%g'%point(x,y) for x,y in OUTLINE)
    out.append(f'<polygon points="{poly}" fill="#edf1f5" stroke="#536679"/>')
    keep=shape_groups()
    for key,color in [('BATTERY_KEEP','#68788b'),('DOCK_PAD_KEEP','#68788b'),
                      ('J1_BODY','#b1712e'),('J1_CABLE_KEEP','#b1712e')]:
        out.extend(rect(r,color,.09) for r in keep[key])
    for x,y in POSTS:
        a,b=point(x,y)
        out.append(f'<circle cx="{a:g}" cy="{b:g}" r="12.5" fill="#fff" stroke="#965395"/>')
    for i,(name,(area,color)) in enumerate(BLOCKS.items()):
        out.append(rect(area,color,.11))
        yy=145+35*i
        out.append(f'<rect x="535" y="{yy-12}" width="14" height="14" fill="{color}"/>'
                   f'<text x="563" y="{yy}" font-size="16">{name}</text>')
    for ref,area in parts.items():
        out.append(rect(area,BLOCKS[PARTS[ref][0]][1],.26))
        a,b=point((area[0]+area[2])/2,(area[1]+area[3])/2)
        out.append(f'<text x="{a:g}" y="{b+3:g}" text-anchor="middle" font-size="10">{ref}</text>')
    if rf_overlay:
        out.extend([rect((-43,36,-1,57),'#b83949',.08),
                '<text x="535" y="350" font-size="16" fill="#9d3244">红区为天线净空筛查</text>',
                '<text x="535" y="382" font-size="14">已与左履带内线投影重叠。</text>',
                '<text x="535" y="413" font-size="14">右后保留 J1 拔插与出线路径。</text>',
                '<text x="535" y="444" font-size="14">中间为电芯和底面触点投影。</text>',
                '<text x="535" y="489" font-size="14">未布线，未放齐接口和控制器件。</text>'])
    out.append('</g></svg>')
    return '\n'.join(out)+'\n'


if __name__ == '__main__':
    parts=verify()
    print(f'{len(parts)} footprint rectangles; {len(BLOCKS)} zones; placement checks passed')
    (ROOT/'AX-C01-key-placement.svg').write_text(render(parts),encoding='utf-8')
