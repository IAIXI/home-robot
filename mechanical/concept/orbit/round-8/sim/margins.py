"""Parametric screening only. No motor curves, measured friction or load data."""
from math import radians,sin,cos,pi
from kinematics import SLOPE
import json
def estimates():
    g=9.81
    angle=radians(SLOPE)
    ramps=[]
    for mass in (0.4,0.6):
        for rolling in (0.02,0.08):
            # Illustrative 0.2 m/s², 15 mm effective drive radius, even load distribution.
            f=mass*(g*(sin(angle)+rolling*cos(angle))+.2)
            ramps.append(dict(kg=mass,rolling=rolling,force_N=f,
                traction_min=f/(mass*g*cos(angle)),each_wheel_mNm=f*15/2))
    braking=[dict(mm_s=v,delay_ms=dt,decel_mm_s2=a,stop_mm=v*dt/1000+v*v/(2*a))
             for v in (50,112.5,150) for dt in (20,50,300) for a in (300,600)]
    # Point mass at the palm centre, peak quintic acceleration, conservative sum with gravity.
    accel=radians(96)*(10/3**.5)/1.5**2
    arm=[dict(grams=m,mNm=m*.019*(g+.019*accel)) for m in (10,20,30)]
    # 1 kg platform + payload combined, no extra resistance or rotor inertia.
    screw=[dict(efficiency=e,mNm=(g+.010/.6)*2/(2*pi*e)) for e in (.2,.3,.4)]
    assert braking[0]['stop_mm']>0 and ramps[0]['force_N']<ramps[-1]['force_N']
    return dict(ramp=ramps,braking=braking,arm=arm,lift=screw)
if __name__=='__main__':print(json.dumps(estimates(),indent=2))
