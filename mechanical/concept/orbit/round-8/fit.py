"""用 Blender 求值网格复核外包。内部件为占位，表面壳尚未抽壳。"""
import json
import math
import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree


def geometry(objects):
    graph = bpy.context.evaluated_depsgraph_get()
    vertices, faces = [], []
    for obj in objects:
        if obj.type not in {'MESH', 'CURVE'}:
            continue
        obj = obj.evaluated_get(graph)
        mesh = obj.to_mesh()
        offset = len(vertices)
        vertices.extend(obj.matrix_world @ v.co for v in mesh.vertices)
        faces.extend(tuple(i + offset for i in p.vertices) for p in mesh.polygons)
        obj.to_mesh_clear()
    return vertices, faces


def review(out, view, base, head, body, block, disc, material):
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 0.001
    scene.unit_settings.length_unit = 'MILLIMETERS'
    bpy.context.view_layer.update()
    robot = base | head | body
    p = np.asarray(geometry(robot)[0])
    low, high = p.min(axis=0), p.max(axis=0)
    # 护栏内缘为 ±64.5，右侧滑块内缘还要向内 0.5。按两侧均 64 保守筛查。
    def gap(a):
        t = math.radians(a)
        x = p[:, 0]*math.cos(t)-p[:, 1]*math.sin(t)
        y = p[:, 0]*math.sin(t)+p[:, 1]*math.cos(t)
        return [float(64-max(abs(x))), float(75-max(abs(y)))]
    report = dict(view=view, size_xyz_mm=(high-low).tolist(), floor_z_mm=float(low[2]),
                  clearance_to_170_mm=float(170-(high-low)[2]),
                  yaw_xy_mm={a:np.minimum(gap(a),gap(-a)).tolist() for a in [0,2,3,4,5,6]})
    moving = {o for o in body if 'arm_side' in o}
    if view == 'idle':
        # 待机角为 216°。两侧分别扫过 96°。胸壳、头壳和底盘固定，排除铰接轮毂。
        stationary = base | head | {o for o in body-moving if not (abs(abs(o.location.x)-38)<.01 and abs(o.location.z-78.4)<.01)}
        static = BVHTree.FromPolygons(*geometry(stationary))
        for side in [-1,1]:
            verts, faces = geometry({o for o in moving if o['arm_side']==side})
            axis = Vector((38*side,-42,78.4))
            vs = np.array(verts) - np.array(axis)
            min_x, hits = 1e5, []
            for step in range(97):
                rot = np.asarray(Matrix.Rotation(math.radians(step*side), 3, 'Y'))
                vv = vs @ rot.T + np.asarray(axis)
                min_x = min(min_x,float(np.min(side*vv[:,0])))
                if static.overlap(BVHTree.FromPolygons(vv.tolist(),faces)):
                    hits.append(216-step)
            report['arm_'+str(side)] = dict(samples=97, surface_hits_deg=hits, min_midline_mm=min_x)
    # 每组移到独立集合，仅移动引用，不改几何。
    def group(name, items):
        c = bpy.data.collections.new(name)
        scene.collection.children.link(c)
        for ob in items:
            for old in list(ob.users_collection):
                old.objects.unlink(ob)
            c.objects.link(ob)
        return c
    group('01  履带与车体',base)
    group('02  头壳与面罩',head)
    group('03  胸壳及肩座',body-moving)
    for side in [-1,1]:
        items = {o for o in moving if o['arm_side']==side}
        collection = group('04  摆臂 X'+str(side),items)
        pivot = bpy.data.objects.new('肩轴 Y / X'+str(side),None)
        collection.objects.link(pivot)
        pivot.location = (38*side,-42,78.4)
        pivot.empty_display_size = 4
        bpy.context.view_layer.update()
        for ob in items:
            ob.parent = pivot
            ob.matrix_parent_inverse = pivot.matrix_world.inverted()
    before = set(scene.objects)
    amber=material('占位 · 待实测','ed9f37')
    blue=material('占位 · 目标外框','41bad0')
    block((0,-31.8,120.4),(69.2,3,50),blue,.15).name='2.8英寸候选 69.2 × 50，厚度暂用3'
    block((0,-31.8,150.35),(10,5,7),amber,.15).name='镜头模组估计 10 × 5 × 7'
    for side in [-1,1]:
        block((side*33,-23.5,78.4),(20,17.3,8.3),amber,.1).name='FS0307 机身，轴偏距估计 5'
    disc((0,0,20),9.4,66,blue,rot=(math.pi/2,0,0)).name='18650 预留 Ø18.8 × 66，未含支架'
    env=group('05  试装包络 · 隐藏外壳查看',set(scene.objects)-before)
    env.hide_render=True
    for ob in env.objects:
        ob.display_type='WIRE'
        ob.show_in_front=True
    env.hide_viewport=True
    # 保留相机和软光。打开文件默认显示整机。
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            sp=area.spaces.active
            sp.region_3d.view_distance=280
            sp.region_3d.view_location=(0,0,80)
            sp.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
            sp.shading.color_type='MATERIAL'
            sp.overlay.show_overlays=False
    bpy.ops.object.select_all(action='DESELECT')
    (out/(view+'.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False))
    print('FIT',report,flush=True)
