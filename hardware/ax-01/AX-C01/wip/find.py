import os
WORK = os.environ.get('AXC01_WORK', '/tmp/axC01w')
os.makedirs(WORK, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
import json, subprocess, sys, time, urllib.request
def _sid():
    p = os.path.join(WORK, 'sid')
    if os.path.exists(p):
        return open(p).read().strip()
    r = subprocess.run(['easyeda-pro', 'open', '--headless'], capture_output=True, text=True)
    s = json.loads(r.stdout)['value']['sessionId']
    open(p, 'w').write(s)
    return s
sid = None

def inv(code, timeout=90000):
    global sid
    sid = sid or _sid()
    open(os.path.join(WORK, '_q.js'), 'w').write(code)
    r = subprocess.run(['easyeda-pro', 'invoke', '--session', sid, '--code-file', os.path.join(WORK, '_q.js'), '--timeout', str(timeout)], capture_output=True, text=True)
    d = json.loads(r.stdout)
    if not d.get('ok'):
        raise RuntimeError(r.stdout[:500])
    return d['value']

def stock(c):
    for _ in range(3):
        try:
            req = urllib.request.Request(f"https://wmsc.lcsc.com/ftps/wm/product/detail?productCode={c}", headers={'User-Agent': 'Mozilla/5.0'})
            d = json.load(urllib.request.urlopen(req, timeout=15))['result']
            if not d:
                return None
            return d['stockNumber'], d['productPriceList'][0]['usdPrice'] if d['productPriceList'] else None
        except Exception:
            time.sleep(1.5)
    return 'ERR'

def search(wd, n=8):
    v = inv('const g=await eda.lib_Device.search(%s);return JSON.stringify(g.slice(0,%d).map(d=>[d.supplierId,d.name,d.manufacturer,d.footprintName,(d.description||"").slice(0,110)]));' % (json.dumps(wd), n))
    return json.loads(v)

if __name__ == '__main__':
    for wd in sys.argv[1:]:
        print('##', wd)
        for c, name, mf, fp, desc in search(wd):
            s = stock(c) if c else None
            print(' ', c, name, '|', mf, '|', fp, '|', s, '|', desc[:90])
            time.sleep(0.3)
