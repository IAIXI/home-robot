"""从三板原生符号与线段重建逐脚网络，再对照三板的线束。仅适用本版短线标网格式。"""
import csv
import json
import zipfile
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent


def table(board):
    with (BASE / board / 'pins.csv').open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    data = {(row['位号'], row['引脚号']): row['网络'] for row in rows}
    assert len(rows)==len(data), '逐脚清单有重号'
    return data


def documents(board):
    # 子目录可存放同一块板的待审版本，各版工程以末级目录命名。
    docs = []
    with zipfile.ZipFile(BASE / board / (Path(board).name+'.epro2')) as z:
        assert z.testzip() is None
        for line in z.read(next(n for n in z.namelist() if n.endswith('.epru'))).decode('utf-8-sig').splitlines():
            if not line.strip(): continue
            head, body=map(json.loads,line.rstrip('|').split('||',1))
            if head['type']=='DOCHEAD':
                docs.append((body,[],defaultdict(dict)))
            elif head['type']=='ATTR':
                docs[-1][2][body.get('parentId')][body['key']]=body.get('value')
            else:
                docs[-1][1].append((head['type'],head.get('id'),body))
    return docs


def decode(board):
    docs=documents(board)
    symbols = {h['uuid']:[(key,p,a[key]['Pin Number']) for t,key,p in atoms if t=='PIN']
               for h,atoms,a in docs if h['docType']=='SYMBOL'}
    result={}
    for h,atoms,a in docs:
        if h['docType']!='SCH_PAGE': continue
        wires=defaultdict(set)
        for t,key,p in atoms:
            if t=='LINE' and p.get('lineGroup') and 'NET' in a[p['lineGroup']]:
                for end in ['start','end']:
                    wires[round(p[end+'X'],6),round(p[end+'Y'],6)].add(a[p['lineGroup']]['NET'])
        for t,key,p in atoms:
            if t!='COMPONENT' or not a[key].get('Designator'):continue
            assert not p.get('rotation') and not p.get('isMirror'), '不支持旋转或镜像符号'
            ref=a[key]['Designator']
            for pin,pt,num in symbols[a[key]['Symbol']]:
                if pt.get('partId')!=p['partId']: continue
                nets=set(wires[round(p['x']+pt['x'],6),round(p['y']+pt['y'],6)])
                if a[key+'-'+pin].get('NO_CONNECT')=='yes':nets.add('NC')
                assert len(nets)==1,(ref,num,nets)
                assert (ref,num) not in result,(ref,num)
                result[ref,num]=nets.pop()
    return result


def connector(data,ref):
    return {int(pin):net for (code,pin),net in data.items() if code==ref}


if __name__=='__main__':
    h,t,c=[decode(b) for b in ('AX-H01','AX-T01','AX-C01')]
    for name,data in [('AX-H01',h),('AX-T01',t),('AX-C01',c)]:
        expected=table(name)
        diff=[(k,data.get(k),expected.get(k)) for k in set(data)|set(expected) if data.get(k)!=expected.get(k)]
        assert not diff,diff[:10]
        print(name,len(set(k[0] for k in data)),len(data),'pins, 0 differences')
    assert connector(h,'J8')==connector(t,'J1') and len(connector(h,'J8'))==14
    print('H.J8 ↔ T.J1 14/14')
    report=json.loads((BASE/'AX-C01'/'readback-A1.json').read_text())
    assert report['schematic_drc']==[] and len(report['pages'])==7
    assert c=={(ref,pin):net for ref,pins in report['nets'].items() for pin,net in pins.items()}
    j=connector(c,'J5')
    assert len(j)==8 and j[8]=='PRESENT_N' and j=={**connector(t,'J2'),8:'PRESENT_N'} and t['J2','8']=='GND'
    assert [c[r,n] for r in ('R30','R31') for n in ('1','2')]==['PRESENT_N','PRESENT_IN','PRESENT_IN','3V3']
    print('T.J2 ↔ C.J5 8/8 including presence detection')
