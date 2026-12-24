import json, sys
from find import inv

def info(lcsc):
    code = '''const r=await eda.lib_Device.getByLcscIds(%s);const d=Array.isArray(r)?r[0]:r;if(!d)return null;
const g=await eda.lib_Symbol.getGeometry(d.symbolUuid||d.symbol.uuid,d.libraryUuid);
return JSON.stringify({name:d.name,lib:d.libraryUuid,sym:d.symbolUuid||d.symbol?.uuid,fp:d.footprintName||d.footprint?.name,mpn:d.otherProperty?.['Manufacturer Part']||d.manufacturerId,
pins:(g?.pins||[]).map(p=>[p.number??p.pinNumber,p.name??p.pinName,p.side,p.x,p.y]),bbox:g?.bbox||g?.bodyBBox});''' % json.dumps(lcsc)
    v = inv(code)
    return json.loads(v) if v else None

if __name__ == '__main__':
    for c in sys.argv[1:]:
        d = info(c)
        if not d:
            print(c, 'NOT FOUND'); continue
        print('##', c, d['name'], d['mpn'], d['fp'], d['lib'][:8])
        print('   ', ' '.join(f"{p[0]}:{p[1]}" for p in d['pins']))
