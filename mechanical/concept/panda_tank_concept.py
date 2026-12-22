#!/usr/bin/env python3
"""熊猫开坦克概念模型（外观草模，不是可打印的结构件）。

尺寸按 docs/panda-tank-implementation-v1.md：坦克 140 x 110 x 55，熊猫坐在驾驶舱里，总高 <= 170。
坐标：X 车长方向（+X 为车头），Y 车宽方向，Z 向上，桌面 Z = 0，单位 mm。

运行（用 Amagine3D 的 Python 环境，里面有 build123d 和渲染器）:
  ~/Documents/bot_pro/Amagine3D/.venv/bin/python mechanical/concept/panda_tank_concept.py
输出: docs/images/panda-tank-render.png 和 mechanical/concept/out/*.stl
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import trimesh
from build123d import (
    Axis, Box, Cylinder, Location, Plane, Pos, Rot, SlotOverall, Sphere,
    extrude, fillet, scale,
)
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
A3D = Path.home() / "Documents/bot_pro/Amagine3D/skills/a3d-public"
sys.path.insert(0, str(A3D))
from cpu_z_buffer import MeshInput, render_view  # noqa: E402

WHITE = (240, 240, 232)
BLACK = (38, 38, 40)
OLIVE = (112, 138, 70)
OLIVE_DARK = (82, 104, 50)
TRACK = (70, 70, 72)
WHEEL = (150, 150, 150)
SCREEN = (16, 28, 44)
GLASS = (60, 90, 130)
GRILLE = (175, 175, 175)


def ellipsoid(rx, ry, rz, at):
    return Pos(*at) * scale(Sphere(1), by=(rx, ry, rz))


def tank_parts():
    parts = []
    # 履带：侧面看是跑道形，长 140、高 38，宽 22，中心在 Y = ±44
    for y in (-44, 44):
        slot = Plane.XZ.offset(-y - 11) * SlotOverall(140, 38)
        track = Pos(0, 0, 19) * extrude(slot, 22)
        parts.append(("track", track, TRACK))
        # 主动轮、导向轮和两个支重轮（外侧露出一点）
        side = 1 if y > 0 else -1
        for x, z, r in ((53, 19, 13), (-53, 19, 13), (18, 10, 6), (-18, 10, 6)):
            w = Pos(x, y + side * 11.5, z) * Rot(90, 0, 0) * Cylinder(r, 2)
            parts.append(("wheel", w, WHEEL))
    # 履带中间的车体
    lower = Pos(0, 0, 32) * Box(132, 64, 44)
    parts.append(("hull_lower", lower, OLIVE_DARK))
    # 车身顶板（盖住履带上方），挖出驾驶舱
    deck = Pos(0, 0, 49) * Box(146, 112, 12)
    deck = fillet(deck.edges().filter_by(Axis.Z), 10)
    deck = fillet(deck.edges().group_by(Axis.Z)[-1], 3)
    cockpit = Pos(0, 0, 50) * Box(74, 56, 14)
    deck = deck - cockpit
    parts.append(("hull_deck", deck, OLIVE))
    # 车头车尾的传感器窗（ToF + 红外）和两个"车灯"（防跌落传感器位置）
    for x in (-73.5, 73.5):
        parts.append(("sensor", Pos(x, 0, 28) * Box(3, 26, 9), GLASS))
        for y in (-26, 26):
            parts.append(("lamp", Pos(x, y, 12) * Box(3, 8, 5), (220, 200, 120)))
    # 舱盖铆钉装饰
    for x in (-58, 58):
        for y in (-40, 40):
            parts.append(("rivet", Pos(x, y, 55) * Cylinder(2, 1.5), OLIVE_DARK))
    return parts


def panda_parts():
    parts = []
    # 身体：下部插进驾驶舱（舱底 Z = 41），切平底面
    body = ellipsoid(30, 33, 33, (0, 0, 70)) & (Pos(0, 0, 70) * Box(80, 80, 58))
    parts.append(("body", body, WHITE))
    # 手臂（黑色），从肩膀往前下方抱着
    for y in (-30, 30):
        arm = Pos(8, y, 66) * Rot(0, -25, 0) * scale(Sphere(1), by=(10, 9, 18))
        parts.append(("arm", arm, BLACK))
    # 肚子上的喇叭格栅
    parts.append(("grille", Pos(28.5, 0, 64) * Rot(0, 90, 0) * Cylinder(11, 2), GRILLE))
    # 头
    head = ellipsoid(33, 45, 31, (0, 0, 125))
    parts.append(("head", head, WHITE))
    # 屏幕（脸），2 寸屏横放约 48 x 35
    screen = Pos(29, 0, 125) * Box(9, 50, 36)
    screen = fillet(screen.edges().filter_by(Axis.X), 7)
    parts.append(("screen", screen, SCREEN))
    # 屏幕里显示的黑眼圈和眼珠
    for y, tilt in ((-12, -15), (12, 15)):
        patch = Pos(34.0, y, 127) * Rot(tilt, 0, 0) * scale(Rot(0, 90, 0) * Cylinder(1, 0.6), by=(1, 7, 9))
        parts.append(("eye_patch", patch, (5, 5, 8)))
        parts.append(("eye", Pos(34.5, y * 0.92, 128) * Rot(0, 90, 0) * Cylinder(3.6, 0.6), (235, 245, 255)))
        parts.append(("pupil", Pos(35.0, y * 0.92, 127.5) * Rot(0, 90, 0) * Cylinder(1.8, 0.6), (10, 10, 12)))
    # 鼻子（摄像头）
    parts.append(("nose", ellipsoid(4, 6, 4, (25, 0, 102)), BLACK))
    parts.append(("lens", Pos(28.6, 0, 102) * Rot(0, 90, 0) * Cylinder(1.8, 1), GLASS))
    # 耳朵：顶部 <= 170
    for y in (-31, 31):
        parts.append(("ear", ellipsoid(7, 11, 11, (-2, y, 157)), BLACK))
    return parts


def to_trimesh(shape, tol=0.08):
    verts, faces = shape.tessellate(tol, 0.15)
    v = np.array([[p.X, p.Y, p.Z] for p in verts], dtype=np.float64)
    m = trimesh.Trimesh(vertices=v, faces=np.array(faces), process=True)
    # 去掉面积为 0 的三角形，否则渲染器算不出法线
    m.update_faces(m.nondegenerate_faces(height=1e-6))
    m.update_faces(m.area_faces > 1e-9)
    m.remove_unreferenced_vertices()
    m.fix_normals()
    return m


def main():
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    meshes = []
    for name, shape, color in tank_parts() + panda_parts():
        m = to_trimesh(shape)
        meshes.append(MeshInput(name=name, mesh=m, color=color))
    trimesh.util.concatenate([m.mesh for m in meshes]).export(out / "panda_tank_concept.stl")

    lo = np.min([m.mesh.bounds[0] for m in meshes], axis=0)
    hi = np.max([m.mesh.bounds[1] for m in meshes], axis=0)
    print("整体尺寸 mm:", np.round(hi - lo, 1), "最高点 Z:", round(hi[2], 1))

    tiles = []
    for view, label in (("isometric", "斜视（车头朝右前方）"), ("side", "正面"), ("front", "侧面")):
        img = render_view(meshes, view, 640, 640, supersample=2, background=(255, 255, 255)).image
        tiles.append((img, label))
    w = sum(t[0].width for t in tiles)
    sheet = Image.new("RGB", (w, tiles[0][0].height + 60), "white")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 30)
    except OSError:
        font = ImageFont.load_default()
    x = 0
    for img, label in tiles:
        sheet.paste(img, (x, 0))
        draw.text((x + 20, img.height + 10), label, fill=(60, 60, 60), font=font)
        x += img.width
    dest = REPO / "docs/images/panda-tank-render.png"
    sheet.save(dest)
    print("wrote", dest)


if __name__ == "__main__":
    main()
