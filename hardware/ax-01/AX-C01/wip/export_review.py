"""在 check.py 通过后，从同一会话导出原生工程、原理图和两份清单。"""
import base64, csv, json, zipfile
from pathlib import Path
from build import inv, WORK, NAME
from design import parts, PAGES

work = Path(WORK)
sid = (work / 'psid').read_text().strip()
report = json.loads((work / 'check.json').read_text())
assert report['pages'] == PAGES and not report['drc']
components = {c['props']['Designator']: c for c in report['net']['components'].values()}
assert set(components) == {r for r, *_ in parts}
out = work / 'review'
out.mkdir(exist_ok=True)
for name, expression in [('AX-C01.epro2', f"eda.sys_FileManager.getProjectFile('{NAME}', undefined, 'epro2')"),
                         ('schematic.zip', 'eda.sch_ManufactureData.getSvgFile()')]:
    code = '''await eda.sch_Document.waitForAllDocsConsistent({timeoutMs:60000});
    const file=await %s;
    if(!file) throw Error('导出失败');
    const data=new Uint8Array(await file.arrayBuffer());let s='';
    for(let i=0;i<data.length;i+=16384)s+=String.fromCharCode(...data.subarray(i,i+16384));
    return btoa(s);''' % expression
    path=out/name
    path.write_bytes(base64.b64decode(inv(sid, code), validate=True))
    print(name, path.stat().st_size, flush=True)
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None
            print(z.namelist()[:12])
    elif name.endswith('.epro2'):
        raise ValueError('无效工程')
with (out/'BOM.csv').open('w',newline='',encoding='utf-8-sig') as b, (out/'pins.csv').open('w',newline='',encoding='utf-8-sig') as f:
    bom=csv.writer(b)
    pins=csv.writer(f)
    bom.writerow(['页','位号','型号','标称值或用途','立创编号(参考)','封装(参考)','状态','资料链接','参数说明'])
    pins.writerow(['页','位号','引脚号','引脚名','网络'])
    for r,code,page,expect,buy in sorted(parts,key=lambda p:(PAGES.index(p[2]),p[0])):
        c=components[r]
        p=c['props']
        pg=PAGES.index(page)+1
        assert p.get('Supplier Part')==code,(r,code,p.get('Supplier Part'))
        assert {k:v['net'] or None for k,v in c['pinInfoMap'].items()}==expect,r
        bom.writerow([pg,r,p.get('Manufacturer Part'),p.get('Value') or p.get('Manufacturer Part'),code,p.get('Supplier Footprint'), '暂选' if buy else '接口占位，不采购',p.get('Datasheet'),p.get('Description')])
        for k,v in c['pinInfoMap'].items():
            pins.writerow([pg,r,k,v['name'],v['net'] or 'NC'])
