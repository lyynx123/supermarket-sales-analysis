#!/usr/bin/env bash
# Render 2 halaman PDF dashboard -> docs/dashboard-{1,2}.png
set -euo pipefail
cd "$(dirname "$0")/.."
pdftoppm -png -r 150 -f 1 -l 2 informasi_penjualan_super_market_indonesia.pdf docs/dashboard
ls -l docs/dashboard-*.png
