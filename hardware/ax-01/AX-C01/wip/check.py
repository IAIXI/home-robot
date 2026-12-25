import os
WORK = os.environ.get('AXC01_WORK', '/tmp/axC01w')
os.makedirs(WORK, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
import json, sys, collections, time
from build import inv
from build import parts, PAGES

sid = open(os.path.join(WORK, 'psid')).read().strip()
js = '''let b;
for(let k=0;k<60;k++){
 await eda.dmt_Project.waitForReady();
 const info=await eda.dmt_Project.getCurrentProjectInfo();
 b=info?.data?.find(x=>x.itemType==='Board');
 if(b?.schematic?.page?.length===EXPECTED)break;
 await new Promise(r=>setTimeout(r,800));
}
if(b?.schematic?.page?.length!==EXPECTED)throw Error('预计 EXPECTED 页，工程未就绪');
for(const page of b.schematic.page){const tab=await eda.dmt_EditorControl.openDocument(page.uuid);if(!tab||!(await eda.dmt_EditorControl.waitForDocumentReady(tab)))throw Error(page.name);}
await eda.sch_Document.waitForAllDocsConsistent();
const drc=await eda.sch_Drc.check(true,false,true);
const net=JSON.parse(await eda.sch_Netlist.getNetlist("JLCEDA"));
return JSON.stringify({drc,net,pages:b.schematic.page.map(p=>p.name)});'''.replace('EXPECTED', str(len(PAGES)))
v = json.loads(inv(sid, js))
json.dump(v, open(os.path.join(WORK, 'check.json'), 'w'), ensure_ascii=False)
drc = v['drc']
print('DRC items', len(drc), collections.Counter((d.get('type'), d.get('rule')) for d in drc))
for d in drc[:15]:
    print('  ', json.dumps(d, ensure_ascii=False)[:300])
co = {c['props']['Designator']: c for c in v['net']['components'].values()}
actual = {(r, i): (p['net'] or 'NC') for r, c in co.items() for i, p in c['pinInfoMap'].items()}
want = {}
for ref, lcsc, page, pins, bom in parts:
    for k, n in pins.items():
        want[(ref, k)] = n if n else 'NC'
diff = [(k, want.get(k), actual.get(k)) for k in sorted(set(want) | set(actual)) if want.get(k) != actual.get(k)]
print('components', len(co), 'pins', len(actual), 'nets', len({n for n in actual.values() if n != 'NC'}), 'diffs', len(diff))
for x in diff[:30]:
    print('  ', x)

if drc or diff or len(co) != len(v['net']['components']) or v['pages'] != PAGES:
    raise SystemExit('DRC、逐脚网络、位号唯一性或图页顺序不符')
