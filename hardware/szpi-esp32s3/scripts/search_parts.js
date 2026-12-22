// 只读：在立创系统库里逐个查新增电源元件的候选
const out = [];
for (const w of __CLI__.args.words) {
  try {
    const r = await eda.lib_Device.search(w, undefined, undefined, undefined, 3, 1);
    out.push({ wd: w, hits: (r || []).map(d => ({ name: d.name, lcsc: d.supplierId, mfr: d.manufacturer, desc: (d.description || '').slice(0, 70) })) });
  } catch (e) { out.push({ wd: w, err: String(e).slice(0, 200) }); }
}
return out;
