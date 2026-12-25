# =========================
# 2. Input & Pembacaan Data
# Input : data_mentah/*.csv
# Output: hasil_perbaikan/<nama>_02_dibaca.csv
# =========================
import os
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
FOLDER_IN = os.path.join(BASE, "data_mentah")
FOLDER_OUT = os.path.join(BASE, "hasil_perbaikan")
os.makedirs(FOLDER_OUT, exist_ok=True)

pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 12)

# Ambil semua file CSV di folder data_mentah
csv_files = [f for f in os.listdir(FOLDER_IN) if f.lower().endswith(".csv")]
if not csv_files:
    raise SystemExit("Folder data_mentah kosong. Jalankan 01_download_dataset.py dulu.")

for nama_file in csv_files:
    nama = os.path.splitext(nama_file)[0]
    print("\n" + "=" * 60)
    print("FILE:", nama_file)
    print("=" * 60)

    lokasi = os.path.join(FOLDER_IN, nama_file)
    df = pd.read_csv(lokasi)
    # Kalau semua data menumpuk di 1 kolom, berarti pemisahnya titik koma (;)
    if df.shape[1] == 1:
        df = pd.read_csv(lokasi, sep=";")

    print("Shape (baris, kolom):", df.shape)
    print(df.head())

    # Simpan hasil tahap ini (index=False agar index tidak jadi kolom baru)
    df.to_csv(os.path.join(FOLDER_OUT, f"{nama}_02_dibaca.csv"), index=False)
    print("Tersimpan:", f"{nama}_02_dibaca.csv")
