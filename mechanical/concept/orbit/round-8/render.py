"""N3-B 第八轮外观件，尺寸用 mm。用独立 Python + bpy 运行，不是可加工装配体。"""

import argparse
import itertools
import sys
import math
import re
from pathlib import Path
from xml.etree import ElementTree

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
PI = math.pi
FRONT = (PI / 2, 0, 0)
SIDE = (0, PI / 2, 0)
VIEWS = {
    "idle": (-32, 13), "cheeks": (9, 6), "shoot": (20, 10), "pack": (148, 14),
    "cover": (-29, 12), "lift": (-40, 15),
}


def material(name, color, rough=0.45, metal=0, glow=0):
    """将 sRGB 色卡转换到着色器的线性空间，共用同一组外壳与灯光材质。"""
    mat = bpy.data.materials.new(name)
    if not mat.use_nodes:
        mat.use_nodes = True
    bs = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    rgb = tuple((c / 255) ** 2.2 for c in bytes.fromhex(color)) + (1,)
    mat.diffuse_color = rgb
    bs.inputs["Base Color"].default_value = rgb
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if glow:
        bs.inputs["Emission Color"].default_value = rgb
        bs.inputs["Emission Strength"].default_value = glow
    return mat


def part(mesh, mat, pos, rot=(0, 0, 0), edge=0):
    """倒角只用于表现边缘高光，不代表壳厚。"""
    obj = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location, obj.rotation_euler = pos, rot
    mesh.materials.append(mat)
    if edge:
        mod = obj.modifiers.new("圆角", "BEVEL")
        mod.width = edge
        mod.segments = 5
        mod.harden_normals = True
        obj.modifiers.new("平面法线", "WEIGHTED_NORMAL")
    return obj


def extrude(profile, depth, mat, pos, edge=0.3, rot=FRONT):
    """沿局部 Z 拉伸逆时针轮廓；默认轮廓在机身正面。"""
    n = len(profile)
    verts = [(x, y, z) for z in (-depth / 2, depth / 2) for x, y in profile]
    faces = [list(reversed(range(n))), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    m = bpy.data.meshes.new(mat.name)
    m.from_pydata(verts, [], faces)
    m.update()
    return part(m, mat, pos, rot, edge)


def block(pos, size, mat, edge=1, rot=(0, 0, 0)):
    """带圆角的壳件，按宽、深、高定义。"""
    a, b, h = size[0] / 2, size[1] / 2, size[2]
    return extrude([(-a, -b), (a, -b), (a, b), (-a, b)], h, mat, pos, edge, rot)


def panel(pos, width, height, depth, cut, mat, edge, rot=FRONT):
    """共用八边形切角语言，面板与白壳保留独立边界。"""
    a, b = width / 2, height / 2
    return extrude(
        [
            (-a + cut, -b),
            (a - cut, -b),
            (a, -b + cut),
            (a, b - cut),
            (a - cut, b),
            (-a + cut, b),
            (-a, b - cut),
            (-a, -b + cut),
        ],
        depth,
        mat,
        pos,
        edge,
        rot,
    )


def disc(pos, radius, depth, mat, rot=FRONT, edge=0.2):
    """轮毂、紧固件及圆形接口。"""
    profile = [(radius * math.cos(i * PI / 32), radius * math.sin(i * PI / 32)) for i in range(64)]
    return extrude(profile, depth, mat, pos, min(depth * 0.4, edge), rot)


def stroke(points, radius, mat):
    """用带圆帽的曲线画屏幕表情或灯条。"""
    c = bpy.data.curves.new("灯线", "CURVE")
    c.dimensions = "3D"
    c.bevel_depth, c.bevel_resolution = radius, 5
    s = c.splines.new("POLY")
    s.points.add(len(points) - 1)
    for p, xyz in zip(s.points, points):
        p.co = (*xyz, 1)
    part(c, mat, (0, 0, 0))
    for p in [points[0], points[-1]]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=radius, location=p)
        bpy.context.object.data.materials.append(mat)


def panda_x(y, z, scale, rear=False):
    """直接采样第一轮 B 版 SVG 的直线和贝塞尔段，保留两处眼斑镂空。"""
    # 白色底盘用深标，黑色背包用浅标，颜色与轮廓取自同一份 SVG。
    variant = "light" if rear else "dark"
    svg = ElementTree.parse(ROOT / f"archive/x-v1/B-Panda-{variant}.svg")
    paint = material("标志", svg.find(".//{*}g").get("fill").lstrip("#"), 0.4)
    path = svg.find(".//{*}path").get("d")
    c = bpy.data.curves.new("熊猫 X", "CURVE")
    c.dimensions, c.fill_mode = "2D", "BOTH"
    for sub in path.strip().rstrip("Z").split("Z"):
        points = []
        for cmd, values in re.findall(r"([MLQC])([0-9. ]+)", sub):
            nums = list(map(float, values.split()))
            controls = [Vector(pair) for pair in zip(nums[::2], nums[1::2])]
            if cmd in "ML":
                points.extend(controls)
                continue
            start = points[-1]
            for j in range(1, 17):
                t = j / 16
                curve = [start, *controls]
                while len(curve) > 1:
                    curve = [a.lerp(b, t) for a, b in itertools.pairwise(curve)]
                points.append(curve[0])
        spline = c.splines.new("POLY")
        spline.points.add(len(points) - 1)
        spline.use_cyclic_u = True
        for p, (u, v) in zip(spline.points, points):
            p.co = ((u - 50) * scale / 100, (50 - v) * scale / 100, 0, 1)
    part(c, paint, (0, y, z), (PI / 2, 0, PI if rear else 0))


def crawler(side):
    """沿三轮外公切线和圆弧等距排布履带齿，底面与桌面相切。"""
    x = side * 47
    centres = [(-52, 17), (52, 17), (0, 43)]
    a = math.atan2(52, 26)
    corners = [(-PI - a, -PI / 2), (-PI / 2, a), (a, PI - a)]
    outline = []
    for (y, z), (lo, hi) in zip(centres, corners):
        for k in range(31):
            angle = lo + (hi - lo) * k / 30
            outline.append(Vector((y + 15.35 * math.cos(angle), z + 15.35 * math.sin(angle))))
    extrude(outline, 17.6, rubber, (x, 0, 0), 0.85, (PI / 2, 0, PI / 2))
    pairs = list(zip(outline, outline[1:] + outline[:1]))
    pitch = sum((q - p).length for p, q in pairs) / 52
    offset = 0
    for p, q in pairs:
        tangent = (q - p).normalized()
        angle = math.atan2(tangent.y, tangent.x)
        while offset < (q - p).length - 1e-6:
            y, z = p + tangent * offset
            block(
                (x, y + 0.45 * tangent.y, z - 0.45 * tangent.x), (19.2, 5.05, 2.4), tread, 0.66, (angle, 0, 0)
            )
            offset += pitch
        offset -= (q - p).length
    for y, z in centres + [(k, 13.5) for k in (-24, 0, 24)]:
        r = 12.3 if z > 15 else 9.05
        for dx, rad, length, mat in [
            (8.9, r, 2, carbon),
            (10, r * 0.83, 1.5, metal),
            (11, r * 0.58, 1.4, graphite),
            (12, r * 0.32, 1, carbon),
            (12.65, r * 0.17, 0.65, metal),
        ]:
            disc((x + side * dx, y, z), rad, length, mat, SIDE, 0.48)
    for j in [-1, 1]:
        block((x + side * 9, 26 * j, 30), (2, 54, 6), graphite, 0.9, (-j * math.atan(0.5), 0, 0))


def chassis(lowered=False):
    """白色底盘只在前脸留两条分缝、双测距窗和白色日行灯。"""
    for j in [-1, 1]:
        crawler(j)
    extrude(
        [
            (-65, 15),
            (-55, 7),
            (56, 7),
            (65, 14),
            (65, 39),
            (46, 46 if lowered else 49),
            (17, 50.4 if lowered else 57),
            (-17, 50.4 if lowered else 57),
            (-45, 48 if lowered else 53),
            (-65, 46 if lowered else 48),
        ],
        74,
        white,
        (0, 0, 0),
        2.5,
        (PI / 2, 0, PI / 2),
    )
    panel((0, -64, 19.5), 72, 24, 7, 6, white, 1.8)
    panel((0, -66.5, 19.5), 68, 20, 3, 4, ink, 1)
    for j in [-1, 1]:
        for y, r, mat in [(-68.2, 4.4, metal), (-68.8, 3.6, ink), (-69.1, 2.55, glass), (-69.42, 1.45, lens)]:
            disc((j * 7, y, 19.5), r, 0.6, mat)
        stroke([(j * 21, -68.25, 19.5), (j * 29, -68.25, 19.5)], 1.13, lit)
        block((j * 24, -65.03, 38.1), (0.55, 0.18, 13), ink, 0.07)
    panda_x(-65.18, 38 if lowered else 39.5, 15.8)
    for r, h, z, mat in [
        (34, 4, 58, graphite),
        (32, 4, 61, ink),
        (33, 3.5, 63, metal),
        (32.3, 3, 65, carbon),
    ]:
        disc((0, 0, z - (6.6 if lowered else 0)), r, h, mat, (0, 0, 0), 0.72)


def head(view):
    """整面黑色盖板，镜头置于上沿内侧；发光表情限制在矩形屏区域。"""
    panel((0, 0, 130), 93, 67, 67, 10, carbon, 2)
    for j in [-1, 1]:
        panel((0, j * 20.5, 130), 94, 68, 29, 10, white, 1.95)
        block((31 * j, 0, 163), (19, 17, 16), carbon, 4.4, (0, j * 0.10, 0))
        block((31 * j, -8.25, 166), (13, 1.3, 6.6), graphite, 0.62, (0, j * 0.10, 0))
        for i in [-1, 0, 1]:
            block(
                ((31 + i * 3.2) * j, -8.98, 166 - i * 0.32),
                (1.3, 0.35, 4),
                leaf if i == 1 else ink,
                0.15,
                (0, j * 0.1, 0),
            )
        block((j * 47, -4, 130), (2.6, 28, 32), carbon, 1.25)
        for i in range(-2, 3):
            block((j * 48.36, -4 + 4 * i, 128), (0.4, 1.95, 12), metal, 0.18, (-0.34, 0, 0))
        block((j * 48.35, -4, 141), (0.4, 13, 1.2), leaf, 0.19)
        for dy in [-25, 25]:
            for z in [113, 147]:
                disc((j * 47, dy, z), 1, 0.32, graphite, SIDE)
    panel((0, -35, 130), 87, 62, 2.4, 8, carbon, 1)
    panel((0, -36.4, 130), 85, 60, 0.95, 7.7, glass, 0.4)
    for y, r, mat in [(-36.94, 2.9, metal), (-37.14, 2.35, ink), (-37.32, 1.64, lens)]:
        disc((0, y, 156.95), r, 0.24, mat)
    disc((-0.48, -37.46, 157.6), 0.34, 0.08, lit)
    # 让表情留在同一个玻璃平面，而不是贴在手掌上。
    for j in [-1, 1]:
        x = 16 * j
        if view in ("cheeks", "shoot"):
            stroke(
                [(x + 5.3 * k / 10, -36.98, 130 + 4 * (1 - (k / 10) ** 2)) for k in range(-10, 11)], 1.7, lit
            )
            for d in [0, 3.1, 6.2]:
                stroke([((19 + d) * j, -37, 122.6), ((20 + d) * j, -37, 124.9)], 0.64, blush)
        else:
            stroke([(x, -37, 128), (x, -37, 136)], 3.4, lit)
    if view == "shoot":
        disc((0, -37, 120.9), 2.6, 0.08, lit)
    else:
        stroke([(k * 0.5, -37, 119.4 + 2.65 * (k / 10) ** 2) for k in range(-10, 11)], 1, lit)
    # 后盖出音口与背包分开，四点螺钉避开导轨。
    panel((0, 35.1, 130), 86, 60, 1, 8, ivory_white, 0.38)
    for x in (-35, 35):
        for z in (107, 153):
            disc((x, 35.65, z), 0.85, 0.3, metal)
    for i in range(-5, 6):
        block((i * 3.3, 35.63, 148), (1.5, 0.4, 13 - 0.25 * i * i), ink, 0.19)


def paw(j, fraction):
    """按二维演示同一角度生成正面双筋和一体掌，手指不是额外自由度。"""
    angle = math.radians(216 - 96 * fraction)
    u, z = 38 + 19 * math.cos(angle), 85 + 19 * math.sin(angle)
    # 20 mm 舵机沿 X 放置，肩盖外侧至 x=46，内端与胸壳合并。
    block((j * 33, -21, 85), (26, 29, 19), carbon, 2.8)
    for dx, r, mat in [
        (35, 8.9, ink),
        (37.3, 7.6, graphite),
        (40, 6.9, carbon),
        (44, 5.1, metal),
        (45.2, 3.8, ink),
        (45.75, 2, leaf),
    ]:
        disc((j * 38, -dx, 85), r, 1.2 if dx > 43 else 5, mat, FRONT, 0.48)
    fixed_arm = set(bpy.context.scene.objects)
    for off in [-3, 3]:
        block(
            (j * ((u + 38) / 2 - off * math.sin(angle)), -42, (z + 85) / 2 + off * math.cos(angle)),
            (19, 4.6, 3.2),
            metal,
            0.85,
            (0, -j * angle, 0),
        )
    a = j * (math.radians(108) - angle)

    def local(x, depth, h, size, mat, edge):
        # 所有掌部细节共用同一个局部坐标变换。
        block(
            (j * u + x * math.cos(a) + h * math.sin(a), depth, z - x * math.sin(a) + h * math.cos(a)),
            size,
            mat,
            edge,
            (0, a, 0),
        )

    local(0, -43, 0, (14, 9, 14.2), carbon, 2.3)
    local(0, -47.2, -1.55, (11, 2.5, 8.6), graphite, 1.21)

    # 掌垫与三枚指垫都保持在同一块刚性掌面上。
    def cushion(dx, y, dz, radius, length):
        disc(
            (j * u + dx * math.cos(a) + dz * math.sin(a), y, z - dx * math.sin(a) + dz * math.cos(a)),
            radius,
            length,
            pad,
            FRONT,
            0.5,
        )

    cushion(0, -48.4, -1.6, 2.98, 1.35)
    for dx in [-4.3, 0, 4.3]:
        h = 5.8 - 0.22 * abs(dx)
        local(dx, -45, h, (3.98, 7.6, 6.4), ink, 1.4)
        cushion(dx, -48.68, h, 1.6, 1.28)
    local(0, -46.8, -6.75, (5.5, 1.3, 1.03), leaf, 0.46)

    for obj in set(bpy.context.scene.objects) - fixed_arm:
        obj["arm_side"] = j


def body(view):
    """胸口上部留磁吸位，下部五灯独立；道具不靠手掌夹紧。"""
    panel((0, 0, 80), 68, 32, 64, 7, carbon, 2.7)
    panel((0, 0, 89), 70, 15, 66, 3, carbon, 1.6)
    panel((0, -32.2, 72), 26, 9, 2.8, 2.5, graphite, 1.1)
    for i in range(-2, 3):
        block((i * 4.6, -33.65, 72), (2.7, 1.3, 4.2), leaf if view == "shoot" or i == 0 else pad, 0.62)
    disc((0, -33.2, 88), 4.45, 1.15, graphite)
    disc((0, -33.84, 88), 3.1, 0.34, carbon)
    for j in [-1, 1]:
        paw(j, {"cheeks": 1, "shoot": 0.39, "cover": int(j < 0)}.get(view, 0))
    panel((0, 32, 73), 16, 7, 2, 2, carbon, 0.75)
    block((0, 33.1, 73), (10, 0.5, 3.6), ink, 0.22)
    block((0, 33.4, 73), (7.7, 0.25, 1), metal, 0.1)
    if view == "shoot":
        disc((0, -37, 88), 3.5, 6.7, graphite)
        profile = [(-5.8, -7), (5.8, -7), (5.8, -1), (4, 5), (1, 10), (0, 11), (-2, 9), (-5, 3), (-5.8, 0)]
        extrude(profile, 8, sprout, (0, -43, 87), 1.35)
        for i in range(3):
            j = (-1) ** i
            w = 5.8 - i * 0.75
            poly = [(-w, -3), (w - 0.5, -3), (w, 2 + j * 2), (-w, 2 - j * 2)]
            extrude(poly, 1.6, [jade, sprout, tender][i], (0, -47.4, 83 + 4 * i), 0.6)
        block((0, -43.75, 80.3), (11.75, 9.3, 2.4), ivory, 1)


def backpack():
    """背部浅壳和导向底托，避开上方扬声器与下方 Type-C。"""
    panel((0, 35.5, 116), 45, 29, 5, 5, carbon, 1.4)
    for j in [-1, 1]:
        block((20 * j, 38, 116), (3.5, 6, 23), metal, 1.2)
    block((0, 39, 102), (37, 10, 3), graphite, 1.25)
    panel((0, 43, 116), 40, 25, 15, 4, graphite, 2.8)
    panel((0, 49.8, 119), 38, 15, 4, 3, carbon, 1.3)
    block((0, 51, 111.5), (7, 3, 5), ink, 1)
    block((0, 52.6, 111.5), (4, 0.6, 1.6), leaf, 0.29)
    panda_x(51.91, 119.8, 12, True)


def lift():
    """竹节电梯半程示意：两端翻板竖起，机器人在升降时收臂。"""
    vertical = (0, 0, 0)
    bamboo = material("竹青", "589044", 0.38)
    ring = material("竹节", "a4ca67", 0.38)
    gate = material("挡板", "aec99e")
    ash = material("浅木", "dbc4a3", 0.62)
    # 平台中心是局部原点，桌面在下方 106 mm，置物架在上方 94 mm。
    block((0, 0, -4), (142, 158, 8), white, 3)
    block((0, 0, -103), (153, 170, 6), graphite, 2.7)
    gold = material("充电触点", "d4a657", 0.34, 0.6)
    for y in (0, -25):
        disc((0, y, -96), 2.4, 10, metal, vertical)
        disc((0, y, -88), 1.4, 8, gold, vertical)
    block((98, 0, -98), (62, 180, 16), white, 4.5)
    block((0, 190, 84), (222, 202, 20), ash, 5)
    block((0, 188, -16), (206, 175, 180), ash, 5)
    for j in (-1, 1):
        panel((0, j * 78, 36), 138, 80, 6, 10, white, 2)
        panel((0, j * 81, 36), 126, 68, 2, 8, gate, 0.9)
        for h in (29, 36, 43):
            block((0, j * 82.1, h), (47, 1, 2.2), jade, 0.45)
        disc((0, j * 78, 0), 4, 145, graphite, SIDE)
        for side in (-1, 1):
            disc((side * 73, j * 78, 0), 3, 2, leaf, SIDE)
        block((j * 68, 0, 12), (7, 146, 33), white, 3)
    block((-71, 0, 12), (4, 74, 19), carbon, 2)
    for i in range(-2, 3):
        block((-73, i * 12, 12), (1.6, 8.5, 5), leaf if i < 2 else pad, 0.7)
    # 中央导轨与外侧竹节护罩分开表现，不代替丝杆、轴承和限位机构。
    block((97, 0, 55), (30, 47, 298), ivory_white, 4)
    block((82, 0, 55), (12, 30, 298), metal, 2)
    block((74, 0, 3), (20, 52, 38), graphite, 4)
    block((97, 0, 205), (48, 64, 18), carbon, 5)
    for j in (-1, 1):
        x, y = 98, 56 * j
        disc((x, y, 51), 16, 282, bamboo, vertical, 2)
        for i in range(5):
            z = -43 + i * 55
            disc((x, y, z), 17.6, 5, ring, vertical, 1.4)
            disc((x, y, z + 3), 16.4, 1.6, leaf if i < 3 else jade, vertical)
        disc((x, y, 192), 16.5, 6, ring, vertical, 2)
        direction = -1.14 if j < 0 else 2.22
        for k, (length, angle) in enumerate([(73, 0.12), (52, 0.76), (43, -0.58)]):
            # 叶片的上下缘分开采样，保留尖端和弧形轮廓。
            points = []
            for t in [i / 16 for i in range(17)] + [i / 16 for i in range(15, 0, -1)]:
                edge = -1 if len(points) < 17 else 1
                points.append((length * t, (14 + edge * 9) * math.sin(PI * t)))
            extrude(points, 2, [sprout, bamboo, jade][k], (x, y, 179), 0.4, (PI / 2, -angle, direction))


def studio(view, pixels, samples):
    """统一软光与正交镜头，分别表现正面、前侧和后侧。"""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.render.resolution_x = scene.render.resolution_y = pixels
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 94
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world = bpy.data.worlds.new("环境")
    scene.world.color = (0.6, 0.65, 0.73)
    block((0, 0, -108.01 if view == "lift" else -2.01), (8000, 8000, 4), material("背景", "c8d1d2", 0.76, 0, 0.26), 0)
    for xyz, power, size, color in [
        ((-210, -260, 360), 2400000, 270, (1, 0.95, 0.89)),
        ((270, -110, 216), 1200000, 210, (0.81, 0.90, 1)),
        ((-60, 210, 340), 2700000, 180, (0.9, 1, 1)),
    ]:
        lamp = bpy.data.lights.new("柔光", "AREA")
        lamp.energy, lamp.size, lamp.color = power, size, color
        obj = bpy.data.objects.new("柔光", lamp)
        bpy.context.collection.objects.link(obj)
        obj.location = xyz
        obj.rotation_euler = (Vector((0, 0, 80)) - obj.location).to_track_quat("-Z", "Y").to_euler()
    yaw, up = map(math.radians, VIEWS[view])
    camera = bpy.data.cameras.new("镜头")
    camera.type, camera.ortho_scale, camera.clip_end = "ORTHO", 218, 5000
    cam = bpy.data.objects.new("镜头", camera)
    bpy.context.collection.objects.link(cam)
    target = Vector((0, 0, 80))
    if view == "lift":
        camera.ortho_scale = 411
        target = Vector((26, 3, 65))
    if view == "cover":
        camera.ortho_scale = 209
        target.z = 77
    cam.location = target + Vector((math.sin(yaw) * 480, -math.cos(yaw) * 480, 480 * math.tan(up)))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("views", nargs="*", default=list(VIEWS))
    args.add_argument("--pixels", type=int, default=1280)
    args.add_argument("--samples", type=int, default=32)
    args.add_argument("--out", type=Path, default=ROOT)
    args.add_argument("--review", action="store_true", help="保存带包络和装配检查的 Blender 模型")
    args.add_argument("--legacy-height", action="store_true", help="仅重放旧的未下沉外观")
    args.add_argument("--no-render", action="store_true")
    opt = args.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else None)
    opt.out.mkdir(exist_ok=True, parents=True)
    for view in opt.views:
        if view not in VIEWS:
            args.error("视角可选：" + ", ".join(VIEWS))
        bpy.ops.wm.read_factory_settings(use_empty=True)
        white = material("陶瓷白", "f3f5f2", 0.36)
        ivory_white = material("后盖", "e2e6e5")
        carbon = material("黑壳", "22262c", 0.38, 0.14)
        graphite = material("石墨", "323840", 0.38, 0.18)
        metal = material("枪灰", "606973", 0.32, 0.62)
        pad = material("掌垫", "545e66", 0.59)
        rubber = material("轮带", "101319", 0.65)
        tread = material("履带齿", "22262c", 0.55)
        ink = material("深黑", "0b0f14", 0.44)
        glass = material("黑玻璃", "0b1219", 0.19, 0.35)
        lens = material("镜头", "294466", 0.13, 0.48)
        lit = material("白光", "f5fffe", 0.36, 0, 3.3)
        blush = material("腮红", "b4ffd1", 0.4, 0, 1.35)
        leaf = material("竹绿灯", "83e457", 0.34, 0, 0.55)
        sprout = material("竹笋", "71ab46")
        jade = material("笋壳", "38714b")
        tender = material("嫩叶", "aad358")
        ivory = material("笋底", "ede6bb")
        studio(view, opt.pixels, opt.samples)
        studio_items = set(bpy.context.scene.objects)
        lowered = not opt.legacy_height
        chassis(lowered)
        fixed = set(bpy.context.scene.objects)
        head(view)
        head_items = set(bpy.context.scene.objects) - fixed
        body(view)
        if view == "pack":
            backpack()
        # 所有姿态和背包共用一个装配基准。
        if lowered:
            for obj in set(bpy.context.scene.objects) - fixed:
                obj.location.z -= 6.6
        if view == "lift":
            lift()
        if opt.review:
            if not lowered or view == "lift":
                args.error("检查模型请选择下沉版单机姿态")
            sys.path.insert(0, str(ROOT))
            from fit import review
            review(opt.out, view, fixed - studio_items, head_items,
                   set(bpy.context.scene.objects) - fixed - head_items, block, disc, material)
        bpy.context.scene.render.filepath = str(opt.out.resolve() / (view + ".jpg"))
        if opt.review:
            bpy.ops.wm.save_as_mainfile(filepath=str(opt.out.resolve() / ("AX-01-" + view + ".blend")))
        if not opt.no_render:
            bpy.ops.render.render(write_still=True)
