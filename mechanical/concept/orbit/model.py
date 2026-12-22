"""ORBIT 桌面机器人外形研究。单位 mm，+X 向前，+Z 向上，原点在桌面。"""
from functools import cache
from math import cos, sin, pi
from pathlib import Path

import numpy as np
import trimesh
from build123d import (Axis, Box, Color, Compound, Cylinder, Plane, Polygon, Pos,
                       Rot, SlotOverall, Torus, export_step, extrude, fillet)

OUT = Path(__file__).resolve().parents[1] / 'out' / 'orbit'
WALL = 1.8
GAP = 0.35  # 座舱每侧的名义间隙，尚未按打印机校准
FACE = 31.0
Z = 122
COLORS = dict(shell='f8f5ee', trim='e5e3dc', rubber='242830', dark='353c46',
              panel='49515b', glass='101721', rim='171b23', steel='a4adb3',
              lens='253d59', eye='a6faff', blush='ffa078', accent='ffad27', light='fff3c4')


@cache
def rounded(x, y, z, r, axis=None, bevel=0):
    """先做平面轮廓的大圆角，再滚圆两侧边缘。"""
    part = Box(x, y, z)
    part = fillet(part.edges().filter_by(axis) if axis else part.edges(), r)
    if bevel:
        part = fillet(part.edges().filter_by(axis, reverse=True), bevel)
    return part


@cache
def disc(r, length, axis='X', bevel=0):
    """以中心定位镜头和轮毂。"""
    part = Cylinder(r, length)
    if bevel:
        part = fillet(part.edges().filter_by(Axis.Z, reverse=True), bevel)
    return (Rot(Y=90) if axis == 'X' else Rot(X=90)) * part


def capsule(x, w, h, r, edge=0):
    return rounded(x, w, h, r, Axis.X, edge)


def key(width, depth, height):
    """后方切掉一个角，公母件用同一条斜边法线等距配合。"""
    a, b = depth / 2, width / 2
    c = 8 + (a - 26) * (2 - 2**0.5)
    sketch = Polygon((-a, -b), (a, -b), (a, b), (-a+c, b), (-a, b-c), align=None)
    return fillet(extrude(sketch, amount=height).edges().filter_by(Axis.Z), 3 + a - 26)


def head(add, ears):
    """用同心内外壳做前后分件；外层黑玻璃是装饰盖板，不是更大的 LCD。"""
    def skin(t):
        outer = Pos(0, 0, Z) * rounded(74-2*t, 98-2*t, 70-2*t, 25-t)
        return outer - Pos(FACE-t+10, 0, Z) * Box(20, 120, 90)

    shell = skin(0) - skin(WALL)
    screen = Pos(30, 0, 119) * capsule(10, 48, 35, 2)
    camera = Pos(30, 0, 141) * disc(3.2, 10)
    shell = shell - screen - camera - Pos(0, 0, 87) * Cylinder(10, 9)
    front = shell & (Pos(24.1, 0, Z) * Box(56, 110, 80))
    back = shell & (Pos(-29.25, 0, Z) * Box(50, 110, 80))
    add('pod', 'Front', 'shell', front)
    add('pod', 'Back', 'shell', back)
    add('pod', 'Seal', 'panel', shell & (Pos(-4.075, 0, Z) * Box(0.35, 110, 80)))
    add('pod', 'Glass', 'glass', Pos(FACE+.9, 0, Z) * capsule(1.8, 78, 50, 16, .85))
    add('pod', 'Optics', 'panel', Pos(32.89, 0, 141) * disc(3.7, .18))
    add('pod', 'Lens', 'rim', Pos(33.02, 0, 141) * disc(2.95, .12))
    add('pod', 'Iris', 'lens', Pos(33.15, 0, 141) * disc(1.95, .2, bevel=.08))
    add('pod', 'Glint', 'steel', Pos(33.28, -.63, 141.62) * disc(.51, .08))
    for s in (-1, 1):
        if ears:
            # 耳形只留一对低矮的黑色圆片，不做拟真的口鼻和眼圈。
            mount = Pos(-3, s*34, 154.5) * Rot(Z=17*s) * Rot(Y=-14)
            add('pod', 'Ear', 'rubber', mount * disc(14.3, 17, bevel=6.8))
            add('pod', 'EarInlay', 'dark', mount * Pos(8.5, 0, 0) * disc(8.8, 1.1, bevel=.5))
            add('pod', 'EarMark', 'accent', mount * Pos(9.05, 0, 1.2) * capsule(.35, 7, 1.8, .88))
            add('pod', 'Eyes', 'eye', Pos(32.91, s*12.8, 121) * capsule(.2, 7.8, 14, 3.89))
            add('pod', 'Cheek', 'blush', Pos(32.9, s*17.75, 112.4) * capsule(.18, 5.2, 2.1, 1))
        else:
            mount = Pos(-5, s*49, 122)
            add('pod', 'Headset', 'dark', mount * disc(16, 4, 'Y', 1.6))
            add('pod', 'Halo', 'accent', mount * Pos(0, s*2, 0) * disc(13.7, 1, 'Y', .48))
            add('pod', 'Cap', 'shell', mount * Pos(0, s*2.6, 0) * disc(11.5, 2, 'Y', .95))
            for i in (-1, 0, 1):
                add('pod', 'Mic', 'panel', mount * Pos(i*3, s*3.6, 0) * disc(.8, .1, 'Y'))
            add('pod', 'Eyes', 'eye', Pos(32.91, s*12.5, 120.5) * capsule(.2, 9, 15.6, 4.45))
    if ears:
        smile = Pos(32.96, 0, 118.2) * Rot(Y=90) * Torus(4.4, .88)
        smile = smile & (Pos(33, 0, 111) * Box(4, 14, 10))
        add('pod', 'Smile', 'eye', smile)
    # 仅验证板框包络，不把空板当作包含屏幕、排线和元件的实物。
    pcb = Pos(24, 0, 119) * Box(1.6, 64, 36)
    assert (pcb & front).volume < 1e-5, 'PCB 包络碰到头壳'


def torso(add, ears):
    """短机身坐入底盘，黑色两侧从肩部向舱口前倾。"""
    foot = Pos(0, 0, 40) * key(72-2*GAP, 52-2*GAP, 16)
    add('pod', 'Foot', 'trim', fillet(foot.edges().filter_by(Axis.Z, reverse=True), 2.7))
    belly = Pos(0, 0, 72) * rounded(48, 68, 36, 15.5)
    # 喇叭区示意孔阵列；腔体留待喇叭定型。
    for i in range(-2, 3):
        for j in range(-4+abs(i), 5-abs(i)):
            add('pod', 'Sound', 'panel', Pos(24, j*3.15, 72+i*3) * disc(.83, .14))
    add('pod', 'Body', 'shell', belly)
    add('pod', 'Collar', 'accent', Pos(0, 0, 85) * rounded(50, 68, 5.5, 20, Axis.Z, 2.4))
    for s in (-1, 1):
        arm = Pos(7, s*33, 73) * Rot(Y=-44) * rounded(23, 20, 43, 9.95)
        arm = arm - Pos(0, 0, 49.4) * Box(90, 100, 20)
        arm = fillet(arm.faces().sort_by(Axis.Z)[0].edges(), 2.2)
        add('pod', 'Arm', 'rubber' if ears else 'shell', arm)


def crawler(add):
    """履带外包络 140 × 110 × 38；弧段按节距等分，花纹只示意外观。"""
    def belt(length, height, width):
        return extrude(Plane.XZ * SlotOverall(length, height), width/2, both=True)
    tire = belt(137.6, 35.6, 21) - belt(131, 29, 25)
    tread = rounded(4.4, 22, 1.6, .48)
    for s in (-1, 1):
        base = Pos(0, s*44, 19)
        add('rover', 'Belt', 'rubber', base * tire)
        add('rover', 'Rail', 'dark', base * belt(131, 29, 15))
        for sign in (-1, 1):
            for x in range(-48, 49, 6):
                add('rover', 'Pad', 'dark', base * Pos(x, 0, sign*18.2) * tread)
            for i in range(1, 10):
                a = i*pi/10
                add('rover', 'Pad', 'dark', base * Pos(sign*(51+18.2*sin(a)), 0, 18.2*cos(a)) * Rot(Y=sign*i*18) * tread)
        for x in [-51, -25.5, 0, 25.5, 51]:
            end = abs(x) == 51
            r = 14.35 if end else 10.6
            hub = base * Pos(x, 0, r-14.45)
            add('rover', 'Wheel', 'rim', hub * Pos(0, s*8, 0) * disc(r, 4.4, 'Y', 1))
            add('rover', 'Rim', 'panel', hub * Pos(0, s*10.1, 0) * disc(r-2.3, 1.4, 'Y', .65))
            add('rover', 'Hub', 'accent' if end else 'steel', hub * Pos(0, s*10.5, 0) * disc(r*.44, 1, 'Y', .45))
            if end:
                add('rover', 'Axle', 'dark', hub * Pos(0, s*10.9, 0) * disc(2.7, .2, 'Y'))


def deck(add):
    """车头车尾用同一组灯带与感知窗；座舱从盖板切至 z=40。"""
    add('rover', 'Hull', 'dark', Pos(0, 0, 24) * rounded(136, 64, 32, 9))
    opening = Pos(0, 0, 40) * key(72, 52, 25)
    for name, color, x, y, z, h, r, b in [
        ('Skirt', 'rubber', 138, 106, 40, 3, 18, 1.35),
        ('Pinstripe', 'accent', 138, 106, 42.5, 2, 18, .7),
        ('Deck', 'shell', 138, 106, 50, 13, 18, 6.35),
        ('Cockpit', 'panel', 64, 84, 57.5, 3, 10, 1.45)]:
        add('rover', name, color, (Pos(0, 0, z) * rounded(x, y, h, r, Axis.Z, b)) - opening)
    for s in (-1, 1):
        nose = Rot(Z=0 if s==1 else 180) * Pos(68, 0, 26)
        add('rover', 'Bumper', 'rubber', nose * capsule(3, 56, 19, 8.8, 1.4))
        add('rover', 'Scanner', 'glass', nose * Pos(1.5, 0, 0) * capsule(.6, 29, 11.5, 5.6, .28))
        for j in (-1, 1):
            add('rover', 'Sensor', 'lens', nose * Pos(1.85, j*6, 0) * disc(3, .18))
            add('rover', 'Lamp', 'light', nose * Pos(1.65, j*20, 0) * capsule(.55, 3.7, 9, 1.8, .25))
        for j in (-1, 1):
            for i in range(3):
                add('rover', 'Gills', 'panel', Pos(s*(40+i*4.2), 29*j, 56.5) * Rot(Z=s*j*20) * rounded(2, 15, .18, .95, Axis.Z))


def build(ears):
    """分别导出有色 CAD 与以米为单位的 Y 向上预览文件。"""
    name = 'Mochi' if ears else 'Luma'
    colors = COLORS if ears else dict(COLORS, shell='eff5f5', accent='46d8bd', eye='89ffe1')
    groups = {'pod': [], 'rover': []}
    scene = trimesh.Scene()
    for group in groups:
        scene.graph.update(frame_to=group, matrix=np.eye(4))
    meshes = {}

    def add(group, label, finish, part):
        assert part.is_valid and part.volume > 0, label
        part.label = f'{label}_{len(groups[group]):03}'
        part.color = Color('#'+colors[finish])
        groups[group].append(part)
        verts, faces = part.tessellate(.08, .22 if group == 'pod' else .32)
        mesh = trimesh.Trimesh([tuple(v) for v in verts], faces)
        meshes.setdefault((group, finish), []).append(mesh)

    head(add, ears)
    torso(add, ears)
    crawler(add)
    deck(add)
    assembly = Compound(children=[Compound(children=parts, label=k) for k, parts in groups.items()], label=name)
    bounds = assembly.bounding_box()
    assert np.allclose(tuple(bounds.size), (140, 110, 169 if ears else 157), atol=.05)
    print(name, bounds, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    assert export_step(assembly, OUT / f'{name}.step')
    for (group, finish), parts in meshes.items():
        mesh = trimesh.graph.smooth_shade(trimesh.util.concatenate(parts), angle=.5, facet_minarea=None)
        _ = mesh.vertex_normals
        mesh.apply_transform(trimesh.transformations.rotation_matrix(-pi/2, [1,0,0]))
        mesh.apply_scale(.001)
        rgba = list(bytes.fromhex(colors[finish])) + [255]
        mat = trimesh.visual.material.PBRMaterial(name=finish, baseColorFactor=rgba,
            emissiveFactor=np.array(rgba[:3])/255 if finish in ('eye','light') else None,
            metallicFactor=.12, roughnessFactor=.22 if finish in ('lens','glass') else .52)
        mesh.visual = trimesh.visual.TextureVisuals(material=mat)
        scene.add_geometry(mesh, geom_name=group+'-'+finish, parent_node_name=group)
    scene.export(str(OUT / f'{name}.glb'))


if __name__ == '__main__':
    build(True)
    build(False)
