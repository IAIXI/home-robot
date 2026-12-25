"""Extract evaluated triangles in mm from the round-8 idle review assembly."""
import bpy, sys, json, struct, base64
from collections import defaultdict, Counter
from pathlib import Path
from mathutils import Matrix
out = Path(sys.argv[-1])
graph=bpy.context.evaluated_depsgraph_get()
groups=defaultdict(lambda:[[],[],[]])
counts=Counter()
for coll in bpy.data.collections:
    if not coll.name.startswith(('01 ','02 ','03 ','04 ')):continue
    for obj in sorted(coll.objects, key=lambda o:o.name):
        if obj.type not in ('MESH','CURVE'):continue
        ev=obj.evaluated_get(graph)
        mesh=ev.to_mesh()
        mesh.calc_loop_triangles()
        mat=mesh.materials[0]
        part='body'
        if 'arm_side' in obj: part='arm'+str(obj['arm_side'])
        if mat.name=='履带齿':
            counts['instances']+=1
            if counts['instances']>1:
                ev.to_mesh_clear()
                continue
            part='shoe'
        counts[part]+=1
        pos,norm,idx=groups[part,mat.name]
        transform=Matrix.Identity(4) if part=='shoe' else ev.matrix_world
        rot=transform.to_3x3().inverted().transposed()
        cache={}
        for tri in mesh.loop_triangles:
            for li in tri.loops:
                vi=mesh.loops[li].vertex_index
                n=mesh.corner_normals[li].vector
                token=vi,tuple(round(v,4) for v in n)
                if token not in cache:
                    cache[token]=len(pos)//3
                    pos.extend(round(100*u) for u in transform@mesh.vertices[vi].co)
                    norm.extend(round(127*u) for u in (rot@n).normalized())
                idx.append(cache[token])
        ev.to_mesh_clear()
assert counts['instances']==104 and counts['arm1']==counts['arm-1']>0,counts
def pack(data,code):
    return base64.b64encode(struct.pack('<'+str(len(data))+code,*data)).decode()
result=[]
for (part,name),(pos,norm,idx) in groups.items():
    mat=bpy.data.materials[name]
    shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    result.append(dict(part=part,name=name,color=list(mat.diffuse_color[:3]),metal=shader.inputs['Metallic'].default_value,
        rough=shader.inputs['Roughness'].default_value,glow=shader.inputs['Emission Strength'].default_value,
        p=pack(pos,'h'),n=pack(norm,'b'),i=pack(idx,'I')))
out.write_text(json.dumps(result,separators=(',',':')))
print(counts, out.stat().st_size)
