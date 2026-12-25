"""在同一组 Blender 网格上分别检查两侧护栏与闭合端板，单位 mm。"""
from pathlib import Path
import sys, math, json
import bpy
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fit import geometry

def box(center,size):
    corners=[tuple(c+(1 if i>>k & 1 else -1)*size[k]*.5 for k,c in enumerate(center)) for i in range(8)]
    return BVHTree.FromPolygons(corners,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])

objs={obj for c in bpy.context.scene.collection.children if c.name[:2] in ('01','02','03','04') for obj in c.objects}
verts,faces=geometry(objs)
v=np.asarray(verts)
assert abs(np.ptp(v,axis=0)[2]-164.903)<.02
# 来自 lift()。忽略圆角以保守估计，翻板只取直立静态。
limits={'right':box((68,0,12),(7,146,33)), 'left':box((-68,0,12),(7,146,33)),
        'slide':box((74,0,3),(20,52,38)), 'front':box((0,-78,36),(138,6,80)),
        'rear':box((0,78,36),(138,6,80))}
out={}
for dx in (0,-1,1,-2,2):
    for sign in (-1,1):
        for k in range(0,81):
            yaw=sign*k/10
            points=v @ np.asarray(Matrix.Rotation(math.radians(yaw),3,'Z')).T + [dx,0,0]
            if np.max(abs(points[:,0]))<64 and np.max(abs(points[:,1]))<75:continue
            mesh=BVHTree.FromPolygons(points.tolist(),faces)
            hit=[name for name,b in limits.items() if mesh.overlap(b)]
            if hit:
                out[f'{dx}/{sign}']={'first_hit_deg':yaw,'hit':hit}
                break
assert len(out)==10
print(out)
Path(sys.argv[-1]).write_text(json.dumps(out,indent=2))
