"""导出 J1 三维净空参考。单位 mm，+Y 朝车头，Z=0 为桌面。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
J1_X = 26.2
J1_MOUTH = -13.05
MATED_END = J1_MOUTH - 12.4
SERVICE_END = MATED_END - 20
TRACK_X = 37.4
PADS_X = 15
PAD_CENTERS = (-25, 0, 25)
PCB_THICKNESS = 1.6
J1_TAIL = 3.0


def boxes(pcb_bottom):
    """分别标记实物投影和暂定维护空间，包围盒不代表零件实体。"""
    top = pcb_bottom + PCB_THICKNESS
    return {
        'Battery_keep': ((-9.4, -33, 10.6), (9.4, 33, 29.4)),
        'J1_body_envelope': ((J1_X - 6.65, J1_MOUTH, top), (J1_X + 6.65, .9, top + 8)),
        'XT30U_F_envelope': ((J1_X - 5.1, MATED_END, top), (J1_X + 5.1, J1_MOUTH, top + 8)),
        'Cable_service_keep': ((J1_X - 8, SERVICE_END, top), (J1_X + 8, MATED_END, top + 12)),
        **{f'Contact_{i}': ((-15, y - 6, pcb_bottom - .15), (15, y + 6, pcb_bottom))
           for i, y in enumerate(PAD_CENTERS, 1)},
    }


def obj(groups):
    """将单独命名的包围盒写成 OBJ，便于在结构工具中显示和独立隐藏。"""
    out = ['# AX-C01 J1 clearance study, mm, +Y nose, +Z up']
    first = 1
    faces = ((0,3,2,1), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7))
    for name, (lo, hi) in groups.items():
        x, y, z = lo
        u, v, w = hi
        out.append(f'o {name}')
        out.extend(f'v {a:.3f} {b:.3f} {c:.3f}' for a,b,c in
                   ((x,y,z), (u,y,z), (u,v,z), (x,v,z), (x,y,w), (u,y,w), (u,v,w), (x,v,w)))
        out.extend('f ' + ' '.join(str(first + index) for index in face) for face in faces)
        first += 8
    return '\n'.join(out) + '\n'


def report(pcb_bottom):
    """读取包围盒边界，复算底面触点、维护空间与假设尾脚净高。"""
    groups = boxes(pcb_bottom)
    for key in ('J1_body_envelope', 'XT30U_F_envelope', 'Cable_service_keep'):
        lo, hi = groups[key]
        print(f'{key}: closest side gaps {lo[0] - PADS_X:.2f} / {TRACK_X - hi[0]:.2f} mm')
        assert lo[0] > PADS_X and hi[0] < TRACK_X
    print(f'Service rear reserve: {52 + SERVICE_END:.2f} mm')
    print(f'Cover underside target: z >= {groups["Cable_service_keep"][1][2]:.2f} mm in service area')
    print(f'J1 tail end: z = {pcb_bottom + PCB_THICKNESS - J1_TAIL:.2f} mm before solder')
    return groups


if __name__ == '__main__':
    for bottom in (7, 8):
        print(f'PCB bottom z={bottom} mm')
        groups = report(bottom)
        (ROOT / f'AX-C01-J1-z{bottom}.obj').write_text(obj(groups), encoding='ascii')
