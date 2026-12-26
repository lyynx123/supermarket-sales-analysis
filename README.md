# Analisis Penjualan Supermarket Indonesia (2014–2017)

Analisis end-to-end data penjualan supermarket sintetis Indonesia: pembersihan data di spreadsheet, query analisis, dashboard interaktif Looker Studio, dan model prediktif keuntungan (Linear Regression vs Random Forest) di Orange.

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-Looker%20Studio-4285F4?logo=google)](https://datastudio.google.com/reporting/a4dc135a-bf9b-46d1-8ff9-4cd593864af9)
[![Dataset](https://img.shields.io/badge/Dataset-Google%20Sheets-34A853?logo=googlesheets)](https://docs.google.com/spreadsheets/d/1M0WEBJLfNhjqMjOUvbKlGvAaU-AWXwJ_2weWf2bNVFc/edit?usp=sharing)

![Dashboard Penjualan](docs/dashboard-1.png)

## Masalah Bisnis

Manajer toko butuh gambaran kinerja penjualan 2014–2017: wilayah dan kategori mana yang paling berkontribusi, tren dari tahun ke tahun, produk terlaris, serta perkiraan **keuntungan** untuk transaksi baru. Pertanyaan yang dijawab:

1. Berapa total penjualan dan kuantitas produk pada tahun 2016?
2. Berapa jumlah pemesanan dengan metode pengiriman *First Class* 2014–2017?
3. Kota mana yang punya jumlah pelanggan dan rata-rata penjualan tertinggi?
4. Hari apa yang paling ramai transaksi?
5. Produk apa saja dengan penjualan tertinggi?
6. Berapa perkiraan keuntungan untuk transaksi berdasarkan fitur-fiturnya?

## Dataset

| Item | Nilai |
|---|---|
| File | `syntethic_store_indonesia.xlsx` |
| Baris data (`sources`) | 10.493 transaksi |
| Kolom | 24 kolom (order, pelanggan, lokasi, produk, penjualan, diskon, keuntungan) |
| Periode | 2014–2017 |
| Sifat | Data **sintetis** berbahasa Indonesia; hasil tidak merepresentasikan supermarket nyata |

Sheet pendukung: `README` (dokumentasi pembersihan), `sources` (data mentah), `reference_province_to_city` & `reference_postal_code` (tabel referensi), `basic_analysis`, `query_analysis`, `top_lima_produk`, `pivot_penjualan_produk_kota`.

## Alur Kerja

```mermaid
flowchart LR
    A[sources mentah] --> B[Pembersihan data<br/>kolom clean_*]
    B --> C[Query analisis<br/>QUERY spreadsheet]
    B --> D[Dashboard<br/>Looker Studio]
    B --> E[Model prediktif<br/>Orange]
    E --> F[Linear Regression]
    E --> G[Random Forest]
    F --> H[Test and Score]
    G --> H
    H --> I[Predictions keuntungan]
```

### 1. Pembersihan Data

Detail lengkap ada di sheet `README`. Ringkasnya:

- Hapus baris duplikat.
- Buat kolom baru `clean_tanggal_pengiriman`, `clean_kota`, `clean_kode_pos` dari kolom asli yang tidak valid/kosong, memakai tabel referensi provinsi–kota dan kode pos; kolom asli **tetap dipertahankan** agar proses bisa ditelusuri.
- Nilai penjualan 0 yang tidak wajar ditangani.
- Validasi akhir: format tanggal konsisten, tidak ada nilai kosong di kolom hasil cleaning, tidak ada duplikat.

![Contoh hasil analisis dasar](docs/sheet-basic_analysis.png)

### 2. Query Analisis

![Query analisis](docs/sheet-query_analysis.png)

Contoh insight dari query:

- Pelanggan terbanyak: **Makassar** (1.103), Surabaya (1.101), Denpasar (1.069).
- Rata-rata penjualan tertinggi: **Balikpapan** (±Rp4,09 juta).
- Transaksi paling ramai: **Senin** (1.887), terendah Rabu (374).

### 3. Dashboard

[Live Dashboard (Looker Studio)](https://datastudio.google.com/reporting/a4dc135a-bf9b-46d1-8ff9-4cd593864af9)

KPI utama 2014–2017:

| Metrik | Nilai |
|---|---|
| Total Penjualan | Rp34.679.574.266 |
| Total Pesanan | 5.009 |
| Total Keuntungan | Rp4.310.163.913 |

Insight dashboard:

- Penjualan meningkat pada 2015–2017 dan mencapai puncak di **2017**.
- **Central** menyumbang proporsi pesanan terbesar (38,6%), diikuti West (21,2%), South (19,5%), East (20,7%).
- **Technology** menghasilkan penjualan tertinggi antar kategori.

![Halaman insight dashboard](docs/dashboard-2.png)

### 4. Produk Terlaris

![Top lima produk](docs/sheet-top_lima_produk.png)

Pivot penjualan per produk per kota tersedia di sheet `pivot_penjualan_produk_kota` (1.850 produk × 10 kota).

![Pivot produk x kota](docs/sheet-pivot_penjualan_produk_kota.png)

### 5. Model Prediktif (Orange)

Workflow `analisis-prediktif-supermarket.ows`: `File → Select Columns → Data Sampler → Preprocess → Linear Regression / Random Forest → Test and Score → Predictions`. Target prediksi: **keuntungan**.

![Workflow Orange](docs/orange-workflow.png)

Evaluasi memakai Test & Score dengan split 8.395 data latih dan 2.098 data uji. Metrik: RMSE, MAE, SMAPE, dan R².

![Test and Score Orange](docs/orange-test-score.png)

| Model | RMSE | MAE | SMAPE | R² |
|---|---|---|---|---|
| Random Forest | 1.984.087,55 | 312.934,25 | 42,359 | 0,707 |
| Linear Regression | 3.156.583,08 | 923.882,82 | 122,107 | 0,259 |

MAPE tidak terpakai (`inf`) karena sebagian nilai target keuntungan bernilai 0 atau negatif.

**Kesimpulan:** Random Forest jauh lebih baik (R² 0,707 vs 0,259; RMSE ±Rp1,98 juta vs ±Rp3,16 juta) sehingga dipilih untuk estimasi keuntungan. Widget Predictions masih menampilkan warning untuk instance dengan target kosong — perlu ditinjau sebelum model dipakai di luar rentang data.

## Cara Menjalankan Ulang

**Dashboard & dataset**

- Dashboard: buka link Looker Studio di atas.
- Dataset: buka link Google Sheets di atas, atau pakai `syntethic_store_indonesia.xlsx`.

**Render gambar dari file lokal**

```bash
bash scripts/render_pdf.sh
python3 scripts/render_xlsx.py syntethic_store_indonesia.xlsx --list
python3 scripts/render_xlsx.py syntethic_store_indonesia.xlsx \
  --sheets basic_analysis,query_analysis,top_lima_produk,pivot_penjualan_produk_kota \
  --out docs --max-rows 40 --max-cols 12
python3 scripts/render_ows.py analisis-prediktif-supermarket.ows   # fallback diagram jika Orange belum terpasang
python3 scripts/check_readme.py
```

Butuh `pdftoppm` (poppler-utils) dan `pillow`. Script `render_xlsx.py` membaca XLSX hanya dengan stdlib `zipfile` + `xml`.

**Model Orange**

1. Install Orange3 di Ubuntu (disarankan venv Python 3.11/3.12 atau conda) — WSLg akan menampilkan window di Windows.
2. Jalankan `orange-canvas analisis-prediktif-supermarket.ows`.
3. Arahkan widget `File` ke `syntethic_store_indonesia.xlsx` di folder ini.
4. Buka widget Test & Score untuk melihat metrik; screenshot sudah tersedia di `docs/orange-workflow.png` dan `docs/orange-test-score.png`.

## Struktur Project

```
submission_supermarket_advanced/
├── analisis-prediktif-supermarket.ows      # workflow Orange
├── informasi_penjualan_super_market_indonesia.pdf  # dashboard (PDF)
├── syntethic_store_indonesia.xlsx          # dataset + sheet analisis
├── url.txt                                 # link Sheets & Looker Studio
├── docs/                                   # gambar untuk README
├── scripts/
│   ├── render_pdf.sh                       # PDF -> PNG
│   ├── render_xlsx.py                      # XLSX -> PNG tabel
│   ├── render_ows.py                       # fallback diagram .ows -> PNG
│   └── check_readme.py                     # cek gambar & self-check
└── README.md
```

## Batasan

- Data sintetis; insight tidak untuk keputusan bisnis nyata.
- Pemodelan hanya memakai dua algoritma dan evaluasi default Orange, belum ada tuning hyperparameter atau validasi silang.
- Model memprediksi keuntungan per transaksi dari fitur yang tersedia; di luar rentang data 2014–2017 prediksi tidak terjamin.

## Pengembangan Lanjutan

- Feature importance dan analisis error model Random Forest.
- Penanganan class/target skew (mis. transformasi `log(keuntungan)`).
- Cross-validation dan tuning hyperparameter; bandingkan baseline sederhana.
- Otomatisasi refresh data dan dashboard.
