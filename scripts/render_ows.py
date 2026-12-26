#!/usr/bin/env python3
"""Render diagram workflow Orange .ows -> PNG (fallback tanpa aplikasi Orange)."""
from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BOX_W, BOX_H, SCALE, MARGIN = 190, 62, 1.0, 60


def font(size):
    for p in ("DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ows", type=Path)
    ap.add_argument("--out", type=Path, default=Path("docs/orange-workflow-render.png"))
    args = ap.parse_args()

    root = ET.parse(args.ows).getroot()
    nodes = {}
    for n in root.iter("node"):
        x, y = map(float, re.findall(r"-?\d+\.?\d*", n.get("position", "(0,0)")))
        nodes[n.get("id")] = {"name": n.get("name"), "x": x * SCALE, "y": y * SCALE}
    links = [
        (l.get("source_node_id"), l.get("sink_node_id"), l.get("source_channel"), l.get("sink_channel"))
        for l in root.iter("link")
        if l.get("source_node_id") in nodes and l.get("sink_node_id") in nodes
    ]
    if not nodes:
        print("tidak ada node di file", args.ows)
        return 1

    minx = min(v["x"] for v in nodes.values()) - MARGIN
    miny = min(v["y"] for v in nodes.values()) - MARGIN
    maxx = max(v["x"] for v in nodes.values()) + BOX_W + MARGIN
    maxy = max(v["y"] for v in nodes.values()) + BOX_H + MARGIN
    img = Image.new("RGB", (int(maxx - minx), int(maxy - miny)), "white")
    d = ImageDraw.Draw(img)
    f, fs = font(15), font(12)

    def pos(nid):
        n = nodes[nid]
        return n["x"] - minx, n["y"] - miny

    for src, dst, sc, sk in links:
        x1, y1 = pos(src)
        x2, y2 = pos(dst)
        d.line([(x1 + BOX_W // 2, y1 + BOX_H // 2), (x2 + BOX_W // 2, y2 + BOX_H // 2)], fill="#6b7280", width=2)
        if sc:
            d.text(((x1 + x2) // 2 + BOX_W // 2, (y1 + y2) // 2), sc, font=fs, fill="#374151")

    for nid, n in nodes.items():
        x, y = pos(nid)
        d.rounded_rectangle([x, y, x + BOX_W, y + BOX_H], radius=10, fill="#e0f2fe", outline="#0284c7", width=2)
        label = n["name"]
        w = d.textlength(label, font=f)
        d.text((x + (BOX_W - w) / 2, y + BOX_H / 2 - 9), label, font=f, fill="#0f172a")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    img.save(args.out)
    print("wrote", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
