"""Millimetres, seconds, degrees. Z up, drive forward along -Y. No hardware I/O."""
import json, math, sys
from pathlib import Path
from dataclasses import dataclass, replace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from clearance import inner_edge
from math import degrees, radians, sin, cos, pi, hypot, asin, atan
HZ=50
GAUGE=94
SLOPE=degrees(asin(11/80))
RUN=math.sqrt(80**2-11**2)
NAMES='x y z yaw pitch left right armL armR deck ramp bridge gap vl vr vz'.split()

def smooth(u):
    if u>=1:return 1.0
    if u<=0:return 0.0
    u=min(1,max(0,u))
    return min(1,max(0,u**3*(10+u*(-15+6*u))))

def travel(t):
    # 0.6 s linear acceleration, 18.3 s cruise, 0.6 s deceleration.
    t=max(0,min(19.5,t))
    if t<.6:return 5*t*t/.6
    if t>18.9:return 189-5*(19.5-t)**2/.6
    return 10*(t-.3)

def ground(y):
    return 11*min(1,max(0,(75+RUN-y)/RUN))

def support(y):
    # Secant attitude over the lower 104 mm, translated up to clear the crest.
    # A convex capsule bounds the teeth. Include tangent points on the incline.
    pitch=atan((ground(y+52)-ground(y-52))/104)
    c,s=cos(pitch),sin(pitch)
    candidates=[ground(y+q*c)-q*s for q in (-52,52)]
    for q in (-52,52):
        yc=y+q*c-17*s
        for u in (yc, yc-17*11/80,75,75+RUN):
            if abs(u-yc)<=17:
                candidates.append(ground(u)-q*s-17*c+math.sqrt(max(0,289-(u-yc)**2)))
    for u in (75,75+RUN):
        if abs(u-y)<=52*c:candidates.append(ground(u)-(u-y)*s/c)
    return max(candidates),degrees(pitch)

def pose(t,mode):
    x=y=z=yaw=pitch=l=r=a=b=deck=ramp=bridge=0
    if mode=='drive':
        # Robot left is +X. Positive yaw turns left. Exact arc integration for each segment.
        y=120
        for begin,duration,d,turn in [(0,3,180,0),(3.5,2,0,90),(6,4,pi*45,-90),(10.5,3,-140,0)]:
            u=smooth((t-begin)/duration)
            ds,da=d*u,radians(turn*u)
            l+=ds-GAUGE/2*da
            r+=ds+GAUGE/2*da
            h=radians(yaw)
            if da:
                x+=ds*(cos(h)-cos(h+da))/da
                y-=ds*(sin(h+da)-sin(h))/da
            else:
                x+=ds*sin(h)
                y-=ds*cos(h)
            yaw+=turn*u
    elif mode=='arms':
        for k,side in enumerate((0,1)):
            p=96*(smooth((t-.3-1.6*side)/1.5)-smooth((t-4.2)/1.5))
            p+=37.44*(smooth((t-6.2)/.9)-smooth((t-8.3)/.9))
            if k==0:a=p
            else:b=p
    elif mode=='lift':
        # Retrace the full path on the way down, including a stop on the shelf.
        u=min(t,66-t)
        y=235-235*smooth(u/5)-230*smooth((u-28)/4.5)
        deck=11+travel(u-7)
        ramp=-SLOPE+(90+SLOPE)*smooth((u-5.4)/1.2)
        bridge=90*(1-smooth((u-26.6)/1.2))
        if u<=5:z,pitch=support(y)
        else:z=deck
        # Horizontal projection plus extra incline distance, ignoring angular slip.
        l=r=235-y+(80-RUN)*max(0,min(1,(75+RUN-y)/RUN))
    else:raise ValueError(mode)
    gap=inner_edge(38,19,216-a)+inner_edge(38,19,216-b)
    return [x,y,z,yaw,pitch,l,r,a,b,deck,ramp,bridge,gap]

@dataclass(frozen=True)
class Sensors:
    # All feedback must be independently acquired and fresh.
    position:bool=False
    stopped:bool=False
    arms_home:bool=False
    ramp_closed:bool=False
    bridge_closed:bool=False
    charger_off:bool=False
    clear:bool=False
    fresh:bool=False
    top:bool=False
    bottom:bool=False
    fault:bool=True

def permit(s,direction):
    return (direction in (-1,1) and s.position and s.stopped and s.arms_home and
            s.ramp_closed and s.bridge_closed and s.charger_off and s.clear and
            s.fresh and not s.fault and not (s.top if direction>0 else s.bottom))

class Lift:
    """A trip consumes the start edge. Mid-stroke reset requires supervised recovery."""
    def __init__(self):
        self.active=0
        self.last=None
    def tick(self,s,start):
        edge=self.last==0 and start in (-1,1)
        self.last=start
        if self.active and (not permit(s,self.active) or start==-self.active):
            self.active=0
        elif not self.active and edge and permit(s,start) and (s.bottom if start==1 else s.top):
            self.active=start
        return self.active

def test_lift():
    ok=Sensors(True,True,True,True,True,True,True,True,False,False,False)
    cases=0
    for d in (1,-1):
        home=replace(ok,top=d<0,bottom=d>0)
        end=replace(home,top=not home.top,bottom=not home.bottom)
        for field in ('position','stopped','arms_home','ramp_closed','bridge_closed','charger_off','clear','fresh','fault'):
            fail=replace(ok,**{field:field=='fault'})
            m=Lift()
            assert m.tick(home,d)==0 and m.tick(home,0)==0 and m.tick(home,d)==d
            assert m.tick(ok,0)==d and m.tick(fail,0)==0
            assert m.tick(ok,d)==0 and m.tick(home,d)==0
            assert m.tick(home,0)==0 and m.tick(home,d)==d and m.tick(end,0)==0
            cases+=1
        for bad in [Sensors(),replace(ok,top=True,bottom=True),ok,end]:
            m=Lift()
            assert m.tick(bad,0)==0 and m.tick(bad,d)==0
            cases+=1
    return cases

SCENES={'drive':(14,[(0,'直行'),(3.5,'原地转向'),(6,'弧线行驶'),(10.5,'倒车'),(13.5,'停车')]),
        'arms':(10,[(0,'单臂举掌'),(1.9,'双臂捧脸'),(4.2,'回到待机'),(6.2,'抱笋姿态'),(8.3,'双臂收回')]),
        'lift':(66,[(0,'驶上坡道'),(5,'停稳 · 关闭坡道'),(7,'上升'),(26.5,'展开上层翻板'),(28,'驶入置物架'),(33.5,'倒车回站'),(38,'关闭上层翻板'),(39.5,'下降'),(59,'放下坡道'),(61,'倒车出站'),(66,'停车')])}
def build():
    output={}
    for mode,(duration,phases) in SCENES.items():
        rows=[]
        for i in range(duration*HZ+1):
            v=pose(i/HZ,mode)
            speeds=[(v[j]-rows[-1][j])*HZ if rows else 0 for j in (5,6,9)]
            rows.append(v+speeds)
        output[mode]=dict(duration=duration,phases=phases,rows=rows)
    return output

def check(data):
    stats={'fault_cases':test_lift(),'sample_hz':HZ}
    drive,arms,lift=(data[k]['rows'] for k in SCENES)
    assert all(abs(degrees((r[6]-r[5])/GAUGE)-r[3])<1e-6 for r in drive)
    assert abs(drive[-1][0]-90)<1e-6 and abs(drive[-1][1]+10)<1e-6
    assert min(r[12] for r in arms)>16 and all(0<=r[j]<=96 for r in arms for j in (7,8))
    assert all(11<=r[9]<=200 and abs(r[15])<=10.00001 for r in lift)
    for x,y,z,yaw,pitch,l,r,a,b,h,lo,hi,gap,vl,vr,vz in lift:
        if abs(vz)>1e-5:
            assert min(lo,hi)>89.999 and abs(y)<1e-6 and not (a or b or vl or vr)
        if lo<89.999:assert h==11
        if hi<89.999:assert h==200
        if abs(vl)>1e-5:assert lo<0 or hi<1e-6
    assert lift[0][:13]==lift[-1][:13] and lift[7*HZ][9]==11 and lift[int(26.5*HZ)][9]==200
    stats.update(peak_track_mm_s=max(abs(r[j]) for r in drive+lift for j in (13,14)),
                 peak_arm_deg_s=max(abs(a[j]-b[j])*HZ for a,b in zip(arms,arms[1:]) for j in (7,8)),
                 min_palm_gap_mm=min(r[12] for r in arms),slope_deg=SLOPE,
                 shelf_overlap_mm=80-5,legacy_stop_front_gap_mm=70-69.72,
                 screw_revolutions=189/2,travel_s=19.5)
    assert stats['peak_track_mm_s']<150
    return stats
if __name__=='__main__':
    data=build()
    stats=check(data)
    print(json.dumps(stats,indent=2))
    if len(sys.argv)>1:
        for scene in data.values():scene['rows']=[[round(n,5) for n in v] for v in scene['rows']]
        Path(sys.argv[1]).write_text(json.dumps(dict(hz=HZ,fields=NAMES,scenes=data,stats=stats),separators=(',',':')))
