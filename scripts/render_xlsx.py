#!/usr/bin/env python3
"""Render sheet XLSX -> PNG pakai stdlib + Pillow.

Contoh:
  python3 scripts/render_xlsx.py syntethic_store_indonesia.xlsx --list
  python3 scripts/render_xlsx.py syntethic_store_indonesia.xlsx --sheets basic_analysis,query_analysis --out docs
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def col_index(ref: str) -> int:
    letters = re.match(r"[A-Z]+", ref).group(0)
    n = 0
    for ch in letters:
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def load_workbook(path: Path) -> dict[str, list[list[str]]]:
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        root = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in root.findall("m:si", NS):
            shared.append("".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    targets = {r.get("Id"): r.get("Target") for r in rels}
    out = {}
    for sh in wb.find("m:sheets", NS):
        name = sh.get("name")
        rid = sh.get(f"{{{NS['m']}}}id") or sh.get(
            "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
        )
        tgt = targets[rid].lstrip("/")
        sheet_path = tgt if tgt.startswith("xl/") else "xl/" + tgt
        root = ET.fromstring(z.read(sheet_path))
        rows: list[list[str]] = []
        for row in root.iter(f"{{{NS['m']}}}row"):
            cells: dict[int, str] = {}
            for c in row.findall("m:c", NS):
                idx = col_index(c.get("r"))
                t = c.get("t")
                if t == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter(f"{{{NS['m']}}}t"))
                else:
                    v = c.find("m:v", NS)
                    val = "" if v is None else (v.text or "")
                    if t == "s" and val:
                        val = shared[int(val)]
                    elif t == "b":
                        val = "TRUE" if val == "1" else "FALSE"
                cells[idx] = val
            if cells:
                width = max(cells) + 1
                rows.append([cells.get(i, "") for i in range(width)])
        out[name] = rows
    return out


def font(size: int, bold: bool = False):
    candidates = [
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for c in candidates:
        try:
            return ImageFont.truetype(c, size)
        except OSError:
            continue
    return ImageFont.load_default()


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", str(text)).strip()


def render_sheet(name: str, rows: list[list[str]], out: Path, max_rows=30, max_cols=12) -> Path:
    rows = rows[:max_rows]
    rows = [r[:max_cols] for r in rows]
    ncols = max((len(r) for r in rows), default=1) or 1
    f, fb = font(16), font(16, bold=True)
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    pad, line_h = 10, 22

    col_w = [0] * ncols
    for ri, r in enumerate(rows):
        ff = fb if ri == 0 else f
        for i, cell in enumerate(r):
            col_w[i] = max(col_w[i], probe.textlength(clean(cell), font=ff))
    col_w = [int(min(max(w + pad * 2 + 8, 70), 380)) for w in col_w]

    wrapped: list[list[list[str]]] = []
    for r in rows:
        r2 = (r + [""] * ncols)[:ncols]
        wrapped.append([wrap(clean(c), f, col_w[i] - pad * 2, probe) for i, c in enumerate(r2)])

    heights = [max(len(cell) for cell in r) * line_h + pad for r in wrapped]
    width = sum(col_w) + pad * 2
    title_h = 52
    height = sum(heights) + title_h + pad * 2

    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    d.text((pad, pad), name, font=font(22, bold=True), fill="#111827")
    y = pad + title_h
    for ri, (r, h) in enumerate(zip(wrapped, heights)):
        x = pad
        fill = "#f3f4f6" if ri == 0 else ("#ffffff" if ri % 2 else "#fafafa")
        d.rectangle([pad, y, pad + sum(col_w), y + h], fill=fill, outline="#d1d5db")
        for ci, cell in enumerate(r):
            ff = fb if ri == 0 else f
            ty = y + pad // 2
            for line in cell:
                d.text((x + pad, ty), line, font=ff, fill="#111827")
                ty += line_h
            x += col_w[ci]
        y += h
        for cx in [pad]:
            pass
    for ci in range(ncols + 1):
        x = pad + sum(col_w[:ci])
        d.line([x, pad + title_h, x, y], fill="#d1d5db")
    img.save(out)
    return out


def wrap(text: str, f, max_w: float, probe) -> list[str]:
    if not text:
        return [""]
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if probe.textlength(cand, font=f) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines[:6]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx", type=Path)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--sheets", default="")
    ap.add_argument("--out", type=Path, default=Path("docs"))
    ap.add_argument("--max-rows", type=int, default=30)
    ap.add_argument("--max-cols", type=int, default=12)
    args = ap.parse_args()

    sheets = load_workbook(args.xlsx)
    if args.list:
        for name, rows in sheets.items():
            cols = max((len(r) for r in rows), default=0)
            filled = sum(1 for r in rows if any(clean(c) for c in r))
            print(f"{name:32s} rows={filled:6d} cols={cols}")
        return 0

    names = [s.strip() for s in args.sheets.split(",") if s.strip()]
    if not names:
        ap.error("--sheets wajib diisi (atau pakai --list)")
    args.out.mkdir(parents=True, exist_ok=True)
    for name in names:
        if name not in sheets:
            ap.error(f"sheet tidak ada: {name}")
        path = args.out / f"sheet-{name}.png"
        render_sheet(name, sheets[name], path, args.max_rows, args.max_cols)
        print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
