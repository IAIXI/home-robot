"""生成 AX-C01 机械评审板框，毫米坐标，禁止用作生产文件。"""
from math import hypot

from j1_drive_trial import AXLE_Y, SHIFT, drivetrain
from j1_envelope import J1_X, ROOT, TRACK_X, boxes
from reference import line, pair, rect

OUTLINE = [(-28.5,-40), (28.5,-40), (34.5,-34), (34.5,36),
           (28.5,42), (-28.5,42), (-34.5,36), (-34.5,-34)]
POSTS = tuple((x,y) for x in (-11,11) for y in (-36,36))
POST_R = 2.5
J1_HOLES = tuple((J1_X+x,SHIFT+y,r) for x,y,r in
                 ((-2.5,0,.95),(2.5,0,.95),(-5.5,-10,.50),(5.5,-10,.50)))
LAYERS = {
    'BOARD_STUDY': 7, 'POST_KEEP': 6, 'J1_HOLES_REF': 1, 'BATTERY_KEEP': 8,
    'DOCK_PAD_KEEP': 5, 'J1_BODY': 4, 'J1_CABLE_KEEP': 2, 'DRIVE_KEEP': 1, 'TRACK_REF': 3,
}
COLORS = dict(zip(LAYERS, ('#233852','#8b4c9b','#165f64','#6d7789','#3860aa',
                          '#0b7773','#ba731e','#a0433e','#66804a')))


def bounds(lo, hi, shift=0):
    """将三维包围盒投影到顶视，允许沿车长平移接头。"""
    return (lo[0], lo[1]+shift, hi[0], hi[1]+shift)


def shape_groups():
    """读取已验证的试排尺寸，板框内外的维护区都保留。"""
    g = boxes(7)
    motor = drivetrain(-AXLE_Y)
    return {
        'BATTERY_KEEP': [bounds(*g['Battery_keep'])],
        'DOCK_PAD_KEEP': [bounds(*g[f'Contact_{i}']) for i in range(1,4)],
        'J1_BODY': [bounds(*g['J1_body_envelope'],SHIFT)],
        'J1_CABLE_KEEP': [bounds(*g[k],SHIFT) for k in ('XT30U_F_envelope','Cable_service_keep')],
        'DRIVE_KEEP': [bounds(*v) for k,v in motor.items() if k.startswith('Encoder_bracket')],
    }


def edge_distance(x,y):
    """求点到凸板框各侧的有符号距离，圆形占位须小于这个值。"""
    return min(((u-a)*(y-b)-(v-b)*(x-a))/hypot(u-a,v-b)
               for (a,b),(u,v) in zip(OUTLINE, OUTLINE[1:]+OUTLINE[:1]))


def verify(groups):
    """检查参考孔、柱与已知投影的净距，不包含尚未取得的壳体和线束实物。"""
    for x,y,r in J1_HOLES:
        assert edge_distance(x,y)>r
    post_to_edge = min(edge_distance(x,y)-POST_R for x,y in POSTS)
    assert post_to_edge > 0
    for layer in ('BATTERY_KEEP','DOCK_PAD_KEEP','J1_BODY','J1_CABLE_KEEP','DRIVE_KEEP'):
        for a,b,c,d in groups[layer]:
            for x,y in POSTS:
                assert hypot(max(a-x,0,x-c),max(b-y,0,y-d))>POST_R, (layer,x,y)
    for layer in ('DOCK_PAD_KEEP','J1_BODY'):
        for a,b,c,d in groups[layer]:
            assert min(edge_distance(x,y) for x,y in ((a,b),(a,d),(c,b),(c,d))) > 0
    print(f'Board: 69 x 82 mm; track lateral per side {TRACK_X-34.5:.2f} mm')
    print(f'Post keepout to board edge >= {post_to_edge:.2f} mm; J1 hole rim >= '
          f'{min(edge_distance(x,y)-r for x,y,r in J1_HOLES):.2f} mm')
    print(f'Rear motor reference to board end: {-40-max(d for _,_,_,d in groups["DRIVE_KEEP"]):.2f} mm')


def dxf(groups):
    """导出独立机械参考 DXF，不含制造层和真实钻孔指令。"""
    out = pair(0,'SECTION',2,'HEADER',9,'$ACADVER',1,'AC1009',0,'ENDSEC',0,'SECTION',2,'TABLES',
               0,'TABLE',2,'LAYER',70,len(LAYERS))
    out += ''.join(pair(0,'LAYER',2,k,70,0,62,c,6,'CONTINUOUS') for k,c in LAYERS.items())
    out += pair(0,'ENDTAB',0,'ENDSEC',0,'SECTION',2,'ENTITIES')
    for (a,b),(u,v) in zip(OUTLINE,OUTLINE[1:]+OUTLINE[:1]):
        out += line('BOARD_STUDY',a,b,u,v)
    for layer, areas in groups.items():
        for a,b,c,d in areas:
            out += rect(layer,(a+c)/2,(b+d)/2,c-a,d-b)
    for layer, pts in [('POST_KEEP',[(x,y,POST_R) for x,y in POSTS]),('J1_HOLES_REF',J1_HOLES)]:
        for x,y,r in pts:
            out += pair(0,'CIRCLE',8,layer,10,x,20,y,30,0,40,r)
    for x in (-TRACK_X,TRACK_X):
        out += line('TRACK_REF',x,-52,x,52)
    return out+pair(0,'ENDSEC',0,'EOF')


def svg(groups):
    """生成与 DXF 使用相同坐标的顶视预览。"""
    def point(x,y):
        return 265+4.25*x, 330-4.25*y

    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 640">',
           '<rect width="780" height="640" fill="#f8fafc"/>',
           '<g font-family="system-ui, PingFang SC, sans-serif" fill="#26374b">',
           '<text x="30" y="40" font-size="25" font-weight="700">AX-C01 底盘板框试排</text>',
           '<text x="31" y="65" font-size="14">车头朝上，单位 mm。只供结构评审。</text>']
    pp = ' '.join('%.2f,%.2f'%point(x,y) for x,y in OUTLINE)
    out.append(f'<polygon points="{pp}" fill="#e8edf3" stroke="#233852" stroke-width="2"/>')
    for x in (-TRACK_X,TRACK_X):
        a,b = point(x,52)
        _,d = point(x,-52)
        out.append(f'<path d="M{a} {b}V{d}" stroke="#66804a" stroke-dasharray="5 4"/>')
    for layer, areas in groups.items():
        color = COLORS[layer]
        for x,y,u,v in areas:
            a,b=point(x,v)
            out.append(f'<rect x="{a}" y="{b}" width="{4.25*(u-x)}" height="{4.25*(v-y)}" '
                       f'fill="{color}" fill-opacity=".18" stroke="{color}"/>')
    for layer,pts in [('POST_KEEP',[(x,y,POST_R) for x,y in POSTS]),('J1_HOLES_REF',J1_HOLES)]:
        for x,y,r in pts:
            a,b=point(x,y)
            out.append(f'<circle cx="{a}" cy="{b}" r="{r*4.25}" fill="white" stroke="{COLORS[layer]}"/>')
    keys = [('BOARD_STUDY','暂定板框 69 × 82'),
            ('POST_KEEP','安装柱外径预留 Ø5'),('BATTERY_KEEP','电芯投影'),
            ('DOCK_PAD_KEEP','底面触点投影'),('J1_BODY','卧式 J1，向车尾拔取'),
            ('J1_CABLE_KEEP','公母对接及线束维护区'),('DRIVE_KEEP','后驱电机及支架占位'),
            ('TRACK_REF','履带内侧参考线')]
    for i,(k,label) in enumerate(keys):
        y=133+i*33
        out.append(f'<rect x="473" y="{y-10}" width="13" height="13" fill="{COLORS[k]}"/>'
                   f'<text x="495" y="{y+1}" font-size="15">{label}</text>')
    out += ['<text x="239" y="95" font-size="14">车头 ↑</text>',
            '<text x="239" y="612" font-size="14">车尾 ↓</text>',
            '<text x="472" y="433" font-size="14">柱位和板框均为候选。</text>',
            '<text x="472" y="461" font-size="14">未计壳体、载流和制造公差。</text>', '</g></svg>']
    return '\n'.join(out)+'\n'


if __name__ == '__main__':
    groups = shape_groups()
    verify(groups)
    (ROOT/'AX-C01-board-trial.dxf').write_text(dxf(groups), encoding='ascii')
    (ROOT/'AX-C01-board-trial.svg').write_text(svg(groups), encoding='utf-8')
