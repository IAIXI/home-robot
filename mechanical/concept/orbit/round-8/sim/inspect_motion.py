"""Check the moving assembly using evaluated Blender vertices, sampled in space and time."""
from kinematics import *
import base64,numpy as np
def arrays(path):
    d=json.loads(Path(path).read_text())
    return [(e['part'],e['name'],np.frombuffer(base64.b64decode(e['p']),dtype='<i2').reshape(-1,3)*.01) for e in d]
def check_mesh(path):
    parts=arrays(path)
    body=np.vstack([v for code,name,v in parts if code=='body'])
    shoe=next(v for code,name,v in parts if code=='shoe')
    # Conservative continuous radial envelope for rotating track teeth, compared to actual static meshes.
    rt=float(np.hypot(shoe[:,1],shoe[:,2]+15.8).max())
    low=body[(body[:,2]<80)&(abs(body[:,0])<69)]
    out={'shoe_bound_radius_mm':rt,'stops':[]}
    for yaw in (0,0.5,1,1.5,2,2.5,3,4):
        for direction in (-1,1):
            a=radians(yaw*direction)
            y=low[:,1]*cos(a)+low[:,0]*sin(a)
            nose=max(-y.min(),52*cos(a)+56.6*abs(sin(a))+rt)
            tail=max(y.max(),52*cos(a)+56.6*abs(sin(a))+rt)
            if direction<0:front=nose;rear=tail
            else:front=max(front,nose);rear=max(rear,tail)
        out['stops'].append(dict(yaw_deg=yaw,front_gap_at_minus5_mm=70-front,
            rear_gap_at_minus5_mm=80-rear,centered_min_mm=75-max(front,rear)))
    shell=np.unique(body[(np.abs(body[:,0])<37.1)&(body[:,2]<20),1:],axis=0)
    shell_min=1e3
    for i in range(251):
        _,y,z,_,pitch,*_=pose(i/HZ,'lift')
        c,s=cos(radians(pitch)),sin(radians(pitch))
        u=y+shell[:,0]*c-shell[:,1]*s
        h=z+shell[:,0]*s+shell[:,1]*c
        shell_min=min(shell_min,float(np.min(h-11*np.clip((75+RUN-u)/RUN,0,1))))
    out.update(shell_ramp_min_mm=shell_min,
        front_extent_mm=-low[:,1].min(),rear_extent_mm=low[:,1].max(),
        pin_compression_if_flush_mm=10-shell[:,1].min(),
        old_bridge_interference_mm=4,proposed_recess_mm=4.5,
        top_clearance_mm=400-200-body[:,2].max())
    assert out['stops'][0]['front_gap_at_minus5_mm']>0
    assert out['stops'][-1]['front_gap_at_minus5_mm']<0
    assert shell_min>0
    return out
if __name__=='__main__':print(json.dumps(check_mesh(sys.argv[1]),indent=2))
