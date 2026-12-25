# Dashboard League of Legends (Streamlit)

Project UAS **Data Raya dan Pemrograman**: membersihkan data pertandingan kompetitif
League of Legends lalu menampilkannya sebagai dashboard interaktif dengan Streamlit.

Dataset: [chuckephron/leagueoflegends](https://www.kaggle.com/datasets/chuckephron/leagueoflegends)
(file yang dipakai: `matchinfo.csv`, 1 baris = 1 pertandingan).

## Cara menjalankan

```bash
# 1. aktifkan virtual environment
venv\Scripts\activate             # Windows
source venv/bin/activate          # macOS / Linux

# 2. pasang library (sekali saja)
pip install -r requirements.txt

# 3. download + bersihkan data (langkah 1-5)
python run_pipeline.py

# 4. analisis -> tabel CSV di folder hasil_analisis/
python analisis.py

# 5. jalankan dashboard -> terbuka di http://localhost:8501
streamlit run app.py
```

## Alur data

| Langkah | Skrip | Output |
| --- | --- | --- |
| 1 | `01_download_dataset.py` | `data_mentah/matchinfo.csv` |
| 2 | `02_baca_data.py` | `hasil_perbaikan/matchinfo_02_dibaca.csv` |
| 3 | `03_cek_missing_values.py` | `hasil_perbaikan/matchinfo_03_missing_values.csv` |
| 4 | `04_standarisasi_teks.py` (`str.strip()` + `str.title()`) | `hasil_perbaikan/matchinfo_04_standar.csv` |
| 5 | `05_hapus_duplikat.py` | `hasil_perbaikan/matchinfo_05_unik.csv` dan `clean_matchinfo.csv` |
| 6 | `analisis.py` | 14 tabel CSV di `hasil_analisis/` |
| 7 | `app.py` | dashboard Streamlit |

## Struktur folder

```
LoL_Dashboard/
├── .streamlit/config.toml     tema dashboard
├── data_mentah/               data asli dari Kaggle (tidak diubah)
├── hasil_perbaikan/           CSV hasil tiap tahap + clean_matchinfo.csv
├── hasil_analisis/            tabel hasil analisis (CSV)
├── 01_ ... 05_*.py            skrip pembersihan per tahap
├── run_pipeline.py            menjalankan langkah 1-5 berurutan
├── analisis.py                analisis (KPI, grouping, tren, peringkat)
├── app.py                     dashboard Streamlit
├── requirements.txt           daftar library
└── catatan/                   laporan Word + revisi (untuk pengumpulan)
```

## Isi dashboard

- **KPI**: total pertandingan, jumlah tim, rata-rata durasi, win rate Blue side, champion unik.
- **Filter**: rentang tahun, musim, liga, tipe pertandingan, durasi game, dan tim.
- **Visualisasi berbasis pertanyaan**: tren per periode, perbandingan liga, keunggulan sisi Blue/Red,
  peringkat tim, pick rate & win rate champion, serta dua pivot table (liga × tahun, champion × role).

Catatan: dataset ini tidak memiliki kolom tanggal/bulan, hanya **tahun** dan **musim**
(Spring/Summer), sehingga "periode" = tahun + musim.
