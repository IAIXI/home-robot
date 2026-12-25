"""用 A2 库焊盘估算剩余顶面占位。输出只供机械试排。"""
from csv import DictReader
from math import ceil, cos, radians, sin
import sys

from board_trial import POSTS, POST_R, edge_distance, shape_groups
from connector_trial import CABLES, PORTS, verify_ports
from placement_trial import ROOT, verify
sys.path.insert(0,str(ROOT.parent))
from verify_interfaces import BASE, documents

BOARD = 'AX-C01/AX-C01-A2'
STEP = .5
ORIGIN = (-35,-40)
COLS, ROWS = 140,164
RESERVE = {
    '高电流引线': [(-32,-14,-12,-11), (12,4,33,9)],
    '维护路径': [(-15,7,-9.4,11.5), (9.4,-18,18,-11)],
    '板载天线筛查': [(-34.5,36,0,42)],
}
ANCHOR = {1:(24,18),2:(-23,6),3:(-12,7),4:(-24,24),5:(23,30),6:(-25,-23),7:(10,20),
          8:(23,16),9:(-17,12),10:(-15,1),11:(-18,-17),12:(17,11),13:(-16,17),14:(-17,10),15:(16,9)}


def catalog():
    """取归档库焊盘外接范围，按毫米换算。"""
    devices, packages, refs = {}, {}, {}
    for head,items,attrs in documents(BOARD):
        uuid,kind = head['uuid'],head['docType']
        if kind=='DEVICE':
            devices[uuid]=next(p['attributes'] for t,k,p in items if t=='META')
        elif kind=='FOOTPRINT':
            packages[uuid]=[p for t,k,p in items if t=='PAD']
        elif kind=='SCH_PAGE':
            for t,k,p in items:
                if t=='COMPONENT' and attrs[k].get('Designator'):
                    refs[attrs[k]['Designator']]=attrs[k]
    return {r: packages[a.get('Footprint') or devices[a['Device']]['Footprint']] for r,a in refs.items()}


def envelope(pads):
    """求焊盘总包络。每边增加 0.50 mm 临时装配间隔，随后向上取到半毫米。"""
    xs,ys=[],[]
    for p in pads:
        raw=p['defaultPad']
        if raw['padType']=='POLYGON':
            xy=[x for x in raw['path'] if isinstance(x,(int,float))]
            assert len(xy)%2==0
            xs.extend(xy[::2])
            ys.extend(xy[1::2])
            continue
        w,h=raw['width'],raw['height']
        a=radians(p['padAngle'])
        hx=(abs(cos(a))*w+abs(sin(a))*h)/2
        hy=(abs(sin(a))*w+abs(cos(a))*h)/2
        xs.extend((p['centerX']-hx,p['centerX']+hx))
        ys.extend((p['centerY']-hy,p['centerY']+hy))
    return tuple(ceil(((max(v)-min(v))*.0254+1)/STEP) for v in (xs,ys))


def initial_grid(bottom=False):
    """只开放板内未被现有器件、维护或已知结构占用的格子。"""
    parts=verify()
    verify_ports(parts)
    if bottom:
        # 底面只做乐观几何筛查。整块电芯、触点和连接器区域暂保留，不借用其背面。
        obstacles=[*PORTS.values(),*CABLES.values()]
    else:
        obstacles=[*parts.values(),*PORTS.values(),*CABLES.values()]
    for collection in (shape_groups(),RESERVE):
        for rects in collection.values():
            obstacles.extend(rects)
    obstacles.extend((x-POST_R,y-POST_R,x+POST_R,y+POST_R) for x,y in POSTS)
    grid=[]
    half=STEP/2
    for j in range(ROWS):
        y=ORIGIN[1]+(j+.5)*STEP
        row=[]
        for i in range(COLS):
            x=ORIGIN[0]+(i+.5)*STEP
            clear = edge_distance(x,y)>=1 and not any(
                a-half<x<c+half and b-half<y<d+half for a,b,c,d in obstacles)
            row.append(0 if clear else 1)
        grid.append(row)
    return grid


def place(grid, w, h, target):
    """按器件所在电路页优先选附近的空白矩形，允许旋转 90 度。"""
    summed=[[0]*(COLS+1)]
    for row in grid:
        accum=0
        prev=summed[-1]
        new=[0]
        for i,v in enumerate(row,1):
            accum+=v
            new.append(prev[i]+accum)
        summed.append(new)
    best=None
    for dx,dy in ((w,h),(h,w)):
        for y in range(ROWS-dy+1):
            p,q=summed[y],summed[y+dy]
            cy=ORIGIN[1]+STEP*(y+dy/2)
            for x in range(COLS-dx+1):
                if q[x+dx]-q[x]-p[x+dx]+p[x]:
                    continue
                cx=ORIGIN[0]+STEP*(x+dx/2)
                score=(cx-target[0])**2+(cy-target[1])**2
                candidate=(score,x,y,dx,dy)
                if best is None or candidate<best:
                    best=candidate
    if best is None:
        return None
    _,x,y,dx,dy=best
    for j in range(y,y+dy):
        grid[j][x:x+dx]=[1]*dx
    return (ORIGIN[0]+STEP*x,ORIGIN[1]+STEP*y,dx*STEP,dy*STEP)


def run():
    """导出结果表，隔离未落实的端口，报告页内器件的几何分散程度。"""
    from csv import writer
    already=set(verify())-{'C16–19','C34/35','R39/40'}
    already.update(['C16','C17','C18','C19','C34','C35','R39','R40'])
    pads=catalog()
    with (BASE/BOARD/'BOM.csv').open(encoding='utf-8-sig') as f:
        bom=list(DictReader(f))
    assert len(bom)==len(pads)
    exclude={r['位号'] for r in bom if '占位' in r['状态']}
    todo=[]
    for row in bom:
        ref=row['位号']
        if ref not in already|exclude:
            w,h=envelope(pads[ref])
            todo.append((w*h,int(row['页']),ref,w,h))
    grid=initial_grid()
    bottom=initial_grid(bottom=True)
    print('Top-side available grid area (mm^2):',sum(row.count(0) for row in grid)*STEP**2)
    rows=[]
    for area,page,ref,w,h in sorted(todo,key=lambda v:(-v[0],v[1],v[2])):
        result=place(grid,w,h,ANCHOR[page])
        rows.append((ref,page,'TOP' if result else '',*(result or ('','','',''))))
    bottom_allowed={r['位号'] for r in bom if r['位号'].startswith(('C','R'))
                    and r['封装(参考)'] in ('0402','0603')}
    dims={ref:(w,h) for _,_,ref,w,h in todo}
    for i,(ref,page,side,*_) in enumerate(rows):
        if not side and ref in bottom_allowed:
            result=place(bottom,*dims[ref],ANCHOR[page])
            if result:
                rows[i]=(ref,page,'BOTTOM',*result)
    with (ROOT/'AX-C01-residual-trial.csv').open('w',newline='',encoding='utf-8') as f:
        csv=writer(f)
        csv.writerow(['位号','图页','面（顶视坐标）','左下 X mm','左下 Y mm','占位宽 mm','占位高 mm'])
        csv.writerows(rows)
    print('Parts:',len(bom),'manually placed:',len(already),'interface placeholders:',len(exclude),'remaining:',len(todo))
    print('Top:',sum(row[2]=='TOP' for row in rows),'bottom:',sum(row[2]=='BOTTOM' for row in rows),
          'unplaced:',sum(not row[2] for row in rows))
    print('Free top grid after packing (mm^2):',sum(row.count(0) for row in grid)*STEP**2)



if __name__=='__main__':
    run()
