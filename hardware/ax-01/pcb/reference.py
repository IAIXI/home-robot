"""Dimension-only R12 DXF reference. Top view, DXF +Y points toward the nose."""
from pathlib import Path
layers={'CELL_KEEP':1,'B_PADS_REF':3,'CENTER':8,'TRACK_LIMIT':4,'PINS_REF':5}
def pair(*items):
    return ''.join(str(i)+'\n' for i in items)
def line(layer,x,y,u,v):
    return pair(0,'LINE',8,layer,10,x,20,y,30,0,11,u,21,v,31,0)
def rect(layer,x,y,w,h):
    a,b=x-w/2,y-h/2
    c,d=a+w,b+h
    return ''.join(line(layer,*p) for p in [(a,b,c,b),(c,b,c,d),(c,d,a,d),(a,d,a,b)])
def drawing():
    s=pair(0,'SECTION',2,'HEADER',9,'$ACADVER',1,'AC1009',0,'ENDSEC',0,'SECTION',2,'TABLES',
           0,'TABLE',2,'LAYER',70,len(layers))
    for name,color in layers.items():s+=pair(0,'LAYER',2,name,70,0,62,color,6,'CONTINUOUS')
    s+=pair(0,'ENDTAB',0,'ENDSEC',0,'SECTION',2,'ENTITIES')
    s+=line('CENTER',0,-70,0,70)+line('CENTER',-38,0,38,0)
    for x in (-37.4,37.4):s+=line('TRACK_LIMIT',x,-52,x,52)
    s+=rect('CELL_KEEP',0,0,18.8,66)
    for y in (-25,0,25):s+=rect('B_PADS_REF',0,y,30,12)
    for y in (0,-25):s+=pair(0,'CIRCLE',8,'PINS_REF',10,0,20,y,30,0,40,1.4)
    return s+pair(0,'ENDSEC',0,'EOF')
if __name__=='__main__':Path(__file__).with_name('AX-C01-contact-ref.dxf').write_text(drawing(),encoding='ascii')
