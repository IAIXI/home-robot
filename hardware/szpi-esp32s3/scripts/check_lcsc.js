// 只读：按立创编号精确查器件，确认型号
const r = await eda.lib_Device.getByLcscIds(__CLI__.args.ids);
return (r || []).map(d => ({ lcsc: d.supplierId, name: d.name, mfr: d.manufacturer, desc: (d.description || '').slice(0, 90) }));
