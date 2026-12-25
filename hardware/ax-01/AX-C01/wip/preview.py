"""用 EDA 导出的独立 SVG 生成离线可检索预览，保留源图缩放精度。"""
from pathlib import Path
import base64, csv, html, sys, zipfile
from xml.etree import ElementTree as ET
from build import PAGES, REV
root=Path(sys.argv[1])
with (root/'pins.csv').open(encoding='utf-8-sig') as f:
    pins=list(csv.reader(f))[1:]
with (root/'BOM.csv').open(encoding='utf-8-sig') as f:
    bom={row[1]:row for row in list(csv.reader(f))[1:]}
style="""*{box-sizing:border-box}body{margin:0;background:#eef3f3;color:#15333a;font:15px/1.55 system-ui,'PingFang SC',sans-serif}header{background:#11313b;color:white;padding:20px 4%}h1{font-size:26px;margin:0 0 6px}header small{color:#97e6cf}nav{position:sticky;top:0;z-index:1;display:flex;flex-wrap:wrap;align-items:center;gap:8px;background:white;border-bottom:1px solid #ceddda;padding:10px 4%}a{color:#126450;text-decoration:none}nav a,button{padding:6px 12px;border-radius:5px;font:inherit;background:#e7f3ef;border:0;cursor:pointer;color:#126450}nav a:hover,button:hover{background:#c7ebdd}main{width:94%;max-width:1680px;margin:auto}section{scroll-margin-top:110px}h2{font-size:20px;margin:22px 0 10px}h2 span{font-size:14px;font-weight:400;color:#597074}input{margin-left:auto;width:230px;padding:7px;border:1px solid #a7bbb7;border-radius:5px;font:inherit}.diagram{overflow:auto;background:white;border:1px solid #d0dddb}img{display:block;width:100%;min-width:890px;background:white}table{border-collapse:collapse;width:100%;text-align:left;background:white}td,th{padding:6px 12px;border-bottom:1px solid #e3e9e8}th{background:#daeae7}td:last-child{font-family:monospace;color:#106c54}details{padding:12px 0}summary{cursor:pointer}button{float:right;font-size:14px}#matches{max-height:40vh;overflow:auto;margin:12px 0}footer{margin:24px 0} @page{size:A4 landscape;margin:7mm}@media print{nav,header,details,footer,button,#matches{display:none}section{break-after:page}section:last-of-type{break-after:auto}main{width:100%}h2{margin:0;font-size:12pt}.diagram{border:none;overflow:visible}img{min-width:0;max-height:180mm;object-fit:contain}}"""
out=['<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AX-C01 '+REV+' · 底盘板原理图</title><style>'+style+'</style><header><small>AX-01　 /　底盘电气复核　 /　%s</small><h1>AX-C01　底盘板原理图</h1>%d 页 · %d 个位号 · %d 个引脚　｜　工程复核稿，禁止直接投板</header><nav>'%(REV,len(PAGES),len(bom),len(pins))]
for i,nav in enumerate(PAGES,1):
    out.append(f'<a href="#p{i}">{nav}</a>')
out.append('<input id="q" type="search" placeholder="查位号、型号或网络" aria-label="检索网络"></nav><main><div id="matches"></div>')
with zipfile.ZipFile(root/'schematic.zip') as z:
    names=[n for n in z.namelist() if n.endswith('.svg')]
    assert len(names)==len(PAGES)
    # 十页以上的压缩包不能按字符串排序，以完整图页名匹配。
    for i,title in enumerate(PAGES,1):
        name, = [n for n in names if title in n]
        data=z.read(name)
        assert ET.fromstring(data).tag.endswith('svg')
        rows=[row for row in pins if int(row[0])==i]
        out.append(f'<section id="p{i}"><h2>{title}　<span>{len(set(r[1] for r in rows))} 个位号 · {len(rows)} 脚</span><button onclick="let s=this.parentNode.nextSibling.firstChild.style;s.width=s.width?&quot;&quot;:&quot;190%&quot;">放大 / 还原</button></h2><div class="diagram"><img alt="{title}" src="data:image/svg+xml;base64,'+base64.b64encode(data).decode()+'"></div><details><summary>逐脚查阅</summary><table><thead><tr><th>页</th><th>位号</th><th>型号</th><th>引脚</th><th>名称</th><th>网络</th></tr></thead><tbody>')
        for pg,r,pin,label,net in rows:
            out.append(f'<tr><td><a href="#p{pg}">{int(pg):02d}</a></td>'+''.join('<td>'+html.escape(s)+'</td>' for s in [r,bom[r][2],pin,label,net])+'</tr>')
        out.append('</tbody></table></details></section>')
out.append('''<footer>嘉立创 EDA 专业版原图导出。若标签密集，请展开逐脚清单。接口占位件不作为采购依据。</footer></main><script>
const q=document.querySelector('#q'),m=document.querySelector('#matches'),rows=Array.from(document.querySelectorAll('details tbody tr'));
q.oninput=()=>{m.replaceChildren();let k=q.value.trim().toLowerCase();if(!k)return;
let t=document.createElement('table');t.append(document.querySelector('thead').cloneNode(true));let count=0;
for(let row of rows)if(Array.from(row.cells).slice(1).some(c=>c.textContent.toLowerCase().includes(k))){t.append(row.cloneNode(true));count++}
m.append('匹配 '+count+' 个引脚',t)};
</script></html>''')
(root/'AX-C01.html').write_text(''.join(out),encoding='utf-8')
