#!/usr/bin/env python3
"""只读分析实战派工程：从 .epru 里提取器件清单和 PCB 网表。

用法: python3 analyze.py <board.epru> <输出目录>
输出:
  components.csv  位号、型号、值、立创编号、引脚数
  nets.txt        每个网络连接了哪些 位号.引脚(引脚名)
  pins_by_part.txt 每个器件每个引脚接的网络（方便看 ESP32 的 GPIO 占用）
"""
import csv
import json
import sys
from collections import defaultdict


def records(path):
    doc = None
    for line in open(path, encoding="utf-8"):
        head, _, rest = line.partition("||")
        try:
            h = json.loads(head)
        except json.JSONDecodeError:
            continue
        body_txt = rest.rstrip("\n").rstrip("|")
        try:
            body = json.loads(body_txt) if body_txt else {}
        except json.JSONDecodeError:
            body = {}
        if h.get("type") == "DOCHEAD":
            doc = body
            continue
        yield doc, h, body


def main(epru, outdir):
    devices = {}            # device uuid -> attributes
    sym_pins = defaultdict(dict)   # symbol uuid -> pin elem id -> {num,name}
    pcb_comp = {}           # comp id -> {attrs}
    pcb_attr = defaultdict(dict)   # comp id -> key -> value
    pad_net = defaultdict(dict)    # comp id -> pad number -> net

    for doc, h, b in records(epru):
        dt = doc.get("docType") if doc else None
        t = h.get("type")
        if dt == "DEVICE" and t == "META":
            a = dict(b.get("attributes", {}))
            a["_title"] = b.get("title")
            devices[doc["uuid"]] = a
        elif dt == "SYMBOL" and t == "ATTR" and b.get("parentId"):
            key = b.get("key")
            if key in ("Pin Number", "Pin Name"):
                sym_pins[doc["uuid"]].setdefault(b["parentId"], {})[key] = b.get("value")
        elif dt == "PCB" and t == "COMPONENT":
            pcb_comp[h["id"]] = b
        elif dt == "PCB" and t == "ATTR" and b.get("parentId"):
            pcb_attr[b["parentId"]][b.get("key")] = b.get("value")
        elif dt == "PCB" and t == "PAD_NET":
            _, comp, pad, _ = json.loads(h["id"])
            pad_net[comp][pad] = b.get("padNet") or ""

    # 符号: 引脚号 -> 引脚名
    sym_num2name = {
        s: {p.get("Pin Number"): p.get("Pin Name") for p in pins.values()}
        for s, pins in sym_pins.items()
    }

    rows = []
    nets = defaultdict(list)
    pins_by_part = {}
    for cid, comp in pcb_comp.items():
        attrs = pcb_attr.get(cid, {})
        des = attrs.get("Designator") or cid
        dev = devices.get(attrs.get("Device"), {})
        names = sym_num2name.get(dev.get("Symbol"), {})
        pads = pad_net.get(cid, {})
        rows.append({
            "designator": des,
            "part": dev.get("Manufacturer Part") or dev.get("_title") or "",
            "value": dev.get("Value") or dev.get("LCSC Part Name") or "",
            "lcsc": dev.get("Supplier Part", ""),
            "manufacturer": dev.get("Manufacturer", ""),
            "pads": len(pads),
            "layer": "TOP" if comp.get("layerId") == 1 else "BOTTOM",
        })
        plist = []
        for pad, net in sorted(pads.items(), key=lambda x: (len(x[0]), x[0])):
            pname = names.get(pad, "")
            label = f"{des}.{pad}" + (f"({pname})" if pname and pname != pad else "")
            nets[net or "<未连接>"].append(label)
            plist.append((pad, pname, net))
        pins_by_part[des] = (rows[-1]["part"], plist)

    def des_key(d):
        letters = "".join(c for c in d if c.isalpha())
        digits = "".join(c for c in d if c.isdigit())
        return (letters, int(digits) if digits else 0)

    rows.sort(key=lambda r: des_key(r["designator"]))
    with open(f"{outdir}/components.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    with open(f"{outdir}/nets.txt", "w", encoding="utf-8") as f:
        for net in sorted(nets):
            f.write(f"{net}: {' '.join(sorted(nets[net]))}\n")

    with open(f"{outdir}/pins_by_part.txt", "w", encoding="utf-8") as f:
        for des in sorted(pins_by_part, key=des_key):
            part, plist = pins_by_part[des]
            f.write(f"== {des} {part}\n")
            for pad, pname, net in plist:
                f.write(f"  {pad:>4} {pname:<16} {net}\n")

    print(f"器件 {len(rows)} 个，网络 {len(nets)} 个，器件型号 {len(devices)} 种")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
