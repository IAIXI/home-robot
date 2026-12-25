import os
WORK = os.environ.get('AXC01_WORK', '/tmp/axC01w')
os.makedirs(WORK, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
import json, subprocess, time
REV = os.environ.get('AXC01_REV', 'A1')
if REV == 'A2':
    from design_a2 import parts, PAGES
elif REV == 'A1':
    from design import parts, PAGES
else:
    raise ValueError('仅支持 AXC01_REV=A1 或 A2')

ROOT = os.path.join(WORK, 'proj')
NAME = f'AX-C01-{REV}'
SCH = f'AX-C01 Rev {REV}'


def cli(*a):
    r = subprocess.run(['easyeda-pro', *a], capture_output=True, text=True)
    d = json.loads(r.stdout)
    if not d.get('ok'):
        raise RuntimeError(r.stdout[:800])
    return d['value']

def inv(sid, code, timeout=900000):
    open(os.path.join(WORK, '_b.js'), 'w').write(code)
    return cli('invoke', '--session', sid, '--code-file', os.path.join(WORK, '_b.js'), '--timeout', str(timeout))

def main():
    """使用全新目录生成所选版本，逐页确认命名后再放置器件。"""
    d = f'{ROOT}/{NAME}'
    os.makedirs(d, exist_ok=False)
    base = json.load(open(os.path.join(HERE, 'eprj3-template.json')))
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    base.update(name=NAME, profile={}, config='', boards=[], created_at=now, updated_at=now)
    json.dump(base, open(f'{d}/{NAME}.eprj3', 'w'), ensure_ascii=False, indent=2)
    sid = cli('open', '--path', f'{d}/{NAME}.eprj3', '--headless')['sessionId']
    open(os.path.join(WORK, 'psid'), 'w').write(sid)
    time.sleep(2)
    setup = """
const W=ms=>new Promise(r=>setTimeout(r,ms));
async function sch(){for(let i=0;i<40;i++){await eda.dmt_Project.waitForReady();const info=await eda.dmt_Project.getCurrentProjectInfo();const b=info?.data?.find(x=>x.itemType==='Board');if(b&&b.schematic&&b.schematic.page&&b.schematic.page.length)return b;await W(800);}throw Error('no schematic');}
let b=await sch();
if(b.name!=='AX-C01'){await eda.dmt_Board.modifyBoardName(b.name,'AX-C01');}
b=await sch();if(b.schematic.name!==%s)await eda.dmt_Schematic.modifySchematicName(b.schematic.uuid,%s);
const want=%s;
for(let k=0;k<want.length;k++){b=await sch();let pages=b.schematic.page;
 if(pages.length<=k)await eda.dmt_Schematic.createSchematicPage(b.schematic.uuid);
 for(let attempt=0;attempt<20;attempt++){
  b=await sch();const page=b.schematic.page[k];
  if(page?.name===want[k])break;
  if(attempt===19)throw Error('图页命名失败 '+want[k]);
  if(page&&attempt%%4===0)await eda.dmt_Schematic.modifySchematicPageName(page.uuid,want[k]);
  await W(800);
 }
}
b=await sch();return JSON.stringify(b.schematic.page.map(p=>p.name));""" % (json.dumps(SCH), json.dumps(SCH), json.dumps(PAGES, ensure_ascii=False))
    print('pages', inv(sid, setup), flush=True)
    report = {}
    for page in PAGES:
        spec = [dict(ref=r, lcsc=c, pins=p, bom=b) for r, c, pg, p, b in parts if pg == page]
        js = '''const pid=(await eda.dmt_Project.getCurrentProjectInfo()).uuid;
const id={projectId:pid,schematicName:%s,pageName:%s};
const spec=%s;const out={placed:[],errors:[]};const cache={};
let cx=15,cy=810,rowH=0,maxw=1155;const STUB=30,GAP=45,TB=205;
for(const p of spec){
 let dev=cache[p.lcsc];if(!dev){const d=await eda.lib_Device.getByLcscIds(p.lcsc);dev=Array.isArray(d)?d[0]:d;cache[p.lcsc]=dev;}
 if(!dev){out.errors.push([p.ref,'nodev']);continue;}
 const g=await eda.lib_Symbol.getGeometry(dev.symbolUuid??dev.symbol.uuid,dev.libraryUuid);
 const bb=g.fullBBox;const w=bb.maxX-bb.minX+2*STUB+GAP,h=bb.maxY-bb.minY+2*STUB+30;
 if(cx+w>maxw){cx=15;cy-=rowH;rowH=0;}
 if(cy-h<TB&&maxw>450){maxw=450;if(cx+w>maxw){cx=15;cy-=rowH;rowH=0;}}
 if(cy-h<10)out.errors.push([p.ref,'overflow',cx,cy]);
 const x=Math.round((cx-bb.minX+STUB+5)/5)*5,y=Math.round((cy-bb.maxY-STUB-5)/5)*5;
 cx+=w;rowH=Math.max(rowH,h);
 const props=p.bom?undefined:{'Add into BOM':'no'};
 const a=await eda.sch_SourcePrimitiveComponent.add({...id,libraryUuid:dev.libraryUuid,name:dev.name,x,y,designator:p.ref,...(props?{properties:props}:{})});
 if(!a.ok){out.errors.push([p.ref,'add',JSON.stringify(a).slice(0,200)]);continue;}
 const prim=a.value.primitiveId;
 const pg=await eda.sch_SourcePin.getGeometry({...id,primitiveId:prim});
 const seen=new Set();
 for(const pin of pg.value){
  seen.add(pin.pinNumber);
  if(!(pin.pinNumber in p.pins)){out.errors.push([p.ref,'unmapped',pin.pinNumber,pin.pinName]);continue;}
  const net=p.pins[pin.pinNumber];
  if(net===null){const r=await eda.sch_SourcePin.setNoConnect({...id,primitiveId:prim,pinId:pin.pinId,noConnect:true});if(!r.ok)out.errors.push([p.ref,'nc',pin.pinNumber]);continue;}
  const dx={left:-STUB,right:STUB,top:0,bottom:0}[pin.side],dy={left:0,right:0,top:STUB,bottom:-STUB}[pin.side];
  const r=await eda.sch_SourcePrimitiveWire.add({...id,line:[pin.x,pin.y,pin.x+dx,pin.y+dy],net});
  if(!r.ok)out.errors.push([p.ref,'wire',pin.pinNumber,JSON.stringify(r).slice(0,200)]);
 }
 for(const k of Object.keys(p.pins))if(!seen.has(k))out.errors.push([p.ref,'missingpin',k]);
 out.placed.push([p.ref,dev.name,prim]);
}
return JSON.stringify(out);''' % (json.dumps(SCH), json.dumps(page), json.dumps(spec, ensure_ascii=False))
        v = json.loads(inv(sid, js))
        report[page] = v
        print(page, 'placed', len(v['placed']), 'errors', v['errors'][:20], flush=True)
    json.dump(report, open(os.path.join(WORK, 'build_report.json'), 'w'), ensure_ascii=False, indent=1)

    if any(v['errors'] for v in report.values()):
        raise RuntimeError('放置失败，检查 build_report.json')

if __name__ == '__main__':
    main()
