"""叠加 N20、输出轴和驱动轮参考包围盒。输出 OBJ；尺寸单位 mm。"""
from j1_envelope import ROOT, TRACK_X, boxes, obj

AXLE_Y = 52
AXLE_Z = 17
MOTOR_LENGTH = 32
MOTOR_HALF_Y = 6
ASSEMBLY_HALF_Y = 8
SHAFT_LENGTH = 9
WHEEL_RADIUS = 15.35
SHIFT = 4


def drivetrain(axle_y):
    """齿轮箱端面暂与履带内线齐平，输出轴向外。两侧镜像包围盒不含公差。"""
    groups = {}
    for side, mirror in (('R', 1), ('L', -1)):
        specs = {
            'N20': (TRACK_X-MOTOR_LENGTH, TRACK_X, MOTOR_HALF_Y, 5),
            'Encoder_bracket_reserve': (TRACK_X-MOTOR_LENGTH, TRACK_X, ASSEMBLY_HALF_Y, 9),
            'Output_shaft': (TRACK_X, TRACK_X+SHAFT_LENGTH, 1.5, 1.5),
            'Wheel_envelope': (TRACK_X, 56.6, WHEEL_RADIUS, WHEEL_RADIUS),
        }
        for name, (near, far, half_y, half_z) in specs.items():
            x0, x1 = sorted((mirror*near, mirror*far))
            groups[f'{name}_{side}'] = ((x0, axle_y-half_y, AXLE_Z-half_z),
                                        (x1, axle_y+half_y, AXLE_Z+half_z))
    return groups


def gap(a, b):
    """各轴正数为分离距离，负数为投影重叠。任一轴分离即可排除盒间碰撞。"""
    return tuple(max(lo_a-hi_b, lo_b-hi_a)
                 for lo_a, hi_a, lo_b, hi_b in zip(a[0], a[1], b[0], b[1]))


def trial(axle_y, shift):
    """保留原电芯与触点，只平移 J1、母头和维护区。"""
    assembly = boxes(7)
    for name in ('J1_body_envelope', 'XT30U_F_envelope', 'Cable_service_keep'):
        assembly[name] = tuple((x, y+shift, z) for x,y,z in assembly[name])
    drive = drivetrain(axle_y)
    report = {name: gap(bounds, assembly['Cable_service_keep'])
              for name,bounds in drive.items() if name.endswith('_R')}
    print(f'axle y={axle_y:+g}, J1 shift={shift:+g}, XYZ signed gaps')
    for name, clearance in report.items():
        print(name, ' / '.join(f'{n:+.2f}' for n in clearance),
              'OVERLAP' if max(clearance) < 0 else 'clear')
    for name,bounds in drive.items():
        if name.startswith('Encoder_bracket'):
            for part in ('Battery_keep', 'J1_body_envelope', 'XT30U_F_envelope'):
                assert max(gap(bounds, assembly[part])) > 0, (name,part)
    return {**assembly, **drive}, report


def selected_trial(groups):
    """叠加选定样件的轴伸和轮毂。电机机身和安装仍沿用原参考包络。"""
    result = groups.copy()
    hub_entry, hub_length, hub_radius = 41, 5, 8.75
    shaft_min, shaft_nom = 9.7, 10
    shaft_tip = TRACK_X + shaft_min
    hub_end = hub_entry + hub_length
    assert abs(shaft_tip - hub_end - 1.1) < 1e-9
    for side, mirror in (('R', 1), ('L', -1)):
        for ref, start, end, radius in (
            ('Output_shaft', TRACK_X, TRACK_X+shaft_nom, 1.5),
            ('Pololu_1996_hub_envelope', hub_entry, hub_end, hub_radius),
        ):
            x0, x1 = sorted((start*mirror, end*mirror))
            result[f'{ref}_{side}'] = ((x0, -AXLE_Y-radius, AXLE_Z-radius),
                                      (x1, -AXLE_Y+radius, AXLE_Z+radius))
        assert max(gap(result[f'Pololu_1996_hub_envelope_{side}'], result['Cable_service_keep'])) > 0
    print(f'Minimum shaft protrusion beyond hub: {shaft_tip - hub_end:.2f} mm')
    return result


if __name__ == '__main__':
    scenarios = [('rear-base', -AXLE_Y, 0), ('rear-forward4', -AXLE_Y, SHIFT),
                 ('front-base', AXLE_Y, 0)]
    for tag, y, shift in scenarios:
        groups, result = trial(y, shift)
        clearance = result['Encoder_bracket_reserve_R'][1]
        if tag == 'rear-base':
            assert abs(clearance+1.45) < 1e-9 and max(result['Encoder_bracket_reserve_R']) < 0
        elif tag == 'rear-forward4':
            assert abs(clearance-2.55) < 1e-9
        else:
            assert clearance > 0
        (ROOT / f'AX-C01-J1-drive-{tag}.obj').write_text(obj(groups), encoding='ascii')
        if tag == 'rear-forward4':
            selected = selected_trial(groups)
            (ROOT / 'AX-C01-J1-drive-nfp1996.obj').write_text(obj(selected), encoding='ascii')
