"""Audit library pad numbers against pins reconstructed from the original schematics.
This does not read PCB copper or certify the manufacturer's land pattern.
"""
import csv, json, hashlib
from collections import Counter
from verify_interfaces import BASE, decode, documents, table

def audit(board):
    # A2 与基线分目录，摘要取对应版本的工程文件。
    archive=BASE/board/((BASE/board).name+'.epro2')
    docs=documents(board)
    nets=decode(board)
    assert nets==table(board)
    devices={}
    footprints={}
    refs={}
    for h,items,attrs in docs:
        kind=h['docType']
        if kind in ('DEVICE','FOOTPRINT'):
            meta,=[p for t,key,p in items if t=='META']
            if kind=='DEVICE':
                devices[h['uuid']]=meta['attributes']
            else:
                footprints[h['uuid']]=(meta['title'],[p for t,key,p in items if t=='PAD'])
        if kind=='SCH_PAGE':
            for t,key,p in items:
                if t!='COMPONENT':continue
                a=attrs[key]
                if not a.get('Designator'):continue
                assert a['Designator'] not in refs
                refs[a['Designator']]=a
    with (BASE/board/'BOM.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    bom={r['位号']:r for r in rows}
    assert len(bom)==len(rows) and set(bom)==set(refs)=={r for r,n in nets}
    count=0
    repeated={}
    for ref,a in refs.items():
        dev=devices[a['Device']]
        name,pads=footprints[a.get('Footprint') or dev['Footprint']]
        nums=Counter(p['num'] for p in pads)
        pins={num for r,num in nets if r==ref}
        assert pins==set(nums) and pins,(board,ref,pins^set(nums))
        if board.split('/')[0]=='AX-C01' and ref=='J1':
            assert abs(abs(pads[0]['centerX']-pads[1]['centerX'])*.0254-2.54)<1e-5
        # One net for each repeated number. Retain the entire mapping for later PCB comparison.
        for n,k in nums.items():
            if k>1:
                assert nets[ref,n]!='NC'
                repeated[ref+'.'+n]=dict(net=nets[ref,n],pads=k,footprint=name)
        count+=len(pads)
    return dict(archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                refs=len(refs),symbol_pins=len(nets),library_pads=count,
                shared_numbers=repeated,assembly=Counter(r['状态'] for r in rows),
                placeholders=sorted(r for r,v in bom.items() if '占位' in v['状态']),
                pcb_component_records=sum(t=='COMPONENT' for h,items,_ in docs if h['docType']=='PCB' for t,k,p in items))
if __name__=='__main__':
    if not __debug__:raise SystemExit('不要使用 python -O')
    print(json.dumps({board:audit(board) for board in ('AX-H01','AX-T01','AX-C01')},ensure_ascii=False,indent=2))
