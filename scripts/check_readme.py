#!/usr/bin/env python3
"""Cek semua gambar yang di-embed di README benar-benar ada + self-check render_xlsx."""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from render_xlsx import load_workbook  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    refs = [r for r in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", readme) if not r.startswith("http")]
    missing = [r for r in refs if not (ROOT / r).exists()]
    for r in refs:
        print(("OK  " if (ROOT / r).exists() else "MISS"), r)
    if missing:
        print("Hilang:", missing)
        return 1

    sheets = load_workbook(ROOT / "syntethic_store_indonesia.xlsx")
    assert sheets["basic_analysis"][0][:2] == ["Pertanyaan", "Jawaban"], sheets["basic_analysis"][0]
    assert sheets["top_lima_produk"][0][0] == "Pertanyaan"
    assert any("Mesin Fotokopi 5577" in c for c in sheets["top_lima_produk"][2])
    print("self-check xlsx OK; refs:", len(refs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
