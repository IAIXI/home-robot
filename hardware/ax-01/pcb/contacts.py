"""AX-C01 preliminary mechanical constraints. Coordinates are millimetres, viewed from above."""
from math import sin,cos,radians
from itertools import product
from pathlib import Path
import json
# ±1 mm longitudinal is a proposed fixture target. Ø2.8 pin tip from the lift appearance mesh.
TIP=1.4
def scan(station,park):
    worst=1e9
    for heading,dx,dy,angle,pin in product((0,180),range(-10,11),range(-10,11),range(-20,21),(0,25)):
        yaw=radians(heading+angle/10)
        u=-dx/10
        v=station+pin-park-dy/10
        x=u*cos(yaw)+v*sin(yaw)
        y=-u*sin(yaw)+v*cos(yaw)
        pad_y=pin if heading==0 else -pin
        margin=min(15-abs(x),6-abs(y-pad_y))-TIP
        if margin<worst:
            worst=margin
            scenario=dict(heading=heading,dx_mm=dx/10,dy_mm=dy/10,yaw_deg=angle/10,
                          pin='GND' if pin else 'DOCK_5V',x_mm=x,y_mm=y,pad_center_y_mm=pad_y)
    return dict(min_edge_margin_mm=round(worst,4),case=scenario,count=2*21*21*41*2)
def result():
    baseline=scan(-5,-5)
    proposal=scan(0,0)
    mixed=scan(-5,0)
    assert proposal['min_edge_margin_mm']>3.5 and mixed['min_edge_margin_mm']<0
    assert proposal==baseline
    stack=[]
    for bottom,thickness in product((7,8),(1.2,1.6)):
        stack.append(dict(pcb_bottom_mm=bottom,pcb_thickness_mm=thickness,
                      gap_to_cell_mm=round(20-9.4-bottom-thickness,2),
                      pogo_compression_mm=10-bottom))
    return dict(old_pair=baseline,centered_pair=proposal,old_pins_centered_vehicle=mixed,stack=stack)
if __name__=='__main__':print(json.dumps(result(),indent=2))
