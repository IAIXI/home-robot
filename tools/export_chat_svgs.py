#!/usr/bin/env python3
"""把聊天里生成的 HTML 示意图导出成独立 SVG，放进 docs/images/，GitHub 上能直接显示。

用法: python3 tools/export_chat_svgs.py <HTML 所在目录> docs/images
HTML 里的主题变量 var(--x, 默认值) 一律换成默认值，保证在任何地方颜色都一样。
"""
import re
import sys
from pathlib import Path

VAR = re.compile(r"var\(--[\w-]+\s*,\s*([^()]+?)\)")

# (源文件, 第几个 svg, 输出文件名)
SINGLE = [
    ("elevator-dock-design-a3f9.html", 0, "elevator-front-view.svg"),
    ("elevator-dock-design-a3f9.html", 1, "elevator-platform-contacts.svg"),
    ("robot-design-v2-5d21.html", 0, "robot-side-view.svg"),
    ("robot-design-v2-5d21.html", 1, "robot-system-links.svg"),
    ("panda-concept-8b42.html", 0, "panda-concept-v1.svg"),
]
STYLES = ("robot-styles-c71e.html", "robot-style-options.svg")


def parts(html):
    style = "\n".join(re.findall(r"<style>(.*?)</style>", html, re.S))
    svgs = re.findall(r"<svg\b(.*?)>(.*?)</svg>", html, re.S)
    return VAR.sub(r"\1", style), svgs


def viewbox(attrs):
    return [float(v) for v in re.search(r'viewBox="([^"]+)"', attrs).group(1).split()]


def standalone(style, attrs, body):
    x, y, w, h = viewbox(attrs)
    body = VAR.sub(r"\1", body)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" '
        f'width="{w * 2:.0f}" height="{h * 2:.0f}" '
        f'font-family="PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif">\n'
        f"<style>{style}</style>\n"
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff"/>\n'
        f"{body}\n</svg>\n"
    )


def main(src, out):
    src, out = Path(src), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for name, idx, dest in SINGLE:
        style, svgs = parts((src / name).read_text(encoding="utf-8"))
        attrs, body = svgs[idx]
        (out / dest).write_text(standalone(style, attrs, body), encoding="utf-8")
        print("wrote", dest)

    # 造型方案：5 个小图拼成一张，下面配标题
    html = (src / STYLES[0]).read_text(encoding="utf-8")
    style, svgs = parts(html)
    titles = re.findall(r"<b>(.*?)</b>", html)
    cell, gap, cap = 120, 14, 22
    w = len(svgs) * cell + (len(svgs) - 1) * gap
    h = cell + cap
    inner = []
    for i, (attrs, body) in enumerate(svgs):
        vx, vy, vw, vh = viewbox(attrs)
        ox = i * (cell + gap)
        inner.append(
            f'<svg x="{ox}" y="0" width="{cell}" height="{cell}" viewBox="{vx} {vy} {vw} {vh}">'
            f"{VAR.sub(r'\\1', body)}</svg>"
            f'<text x="{ox + cell / 2}" y="{cell + 14}" text-anchor="middle" '
            f'font-size="8.5" fill="#171717">{titles[i]}</text>'
        )
    svg = standalone(style, f'viewBox="0 0 {w} {h}"', "\n".join(inner))
    (out / STYLES[1]).write_text(svg, encoding="utf-8")
    print("wrote", STYLES[1])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
