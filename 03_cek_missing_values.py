# =========================
# 3. Pembersihan Data - Cek Missing Values
# Input : hasil_perbaikan/*_02_dibaca.csv
# Output: hasil_perbaikan/<nama>_03_missing_values.csv
# =========================
import os
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(BASE, "hasil_perbaikan")

# Ambil file hasil tahap 2
csv_files = [f for f in os.listdir(FOLDER) if f.endswith("_02_dibaca.csv")]

for nama_file in csv_files:
    nama = nama_file.replace("_02_dibaca.csv", "")
    df = pd.read_csv(os.path.join(FOLDER, nama_file))

    # Hitung jumlah sel kosong di setiap kolom
    kosong = df.isna().sum()
    print(f"\nMissing values per kolom ({nama}):")
    if kosong.sum() == 0:
        print("Tidak ada missing values.")
    else:
        print(kosong[kosong > 0])   # tampilkan hanya kolom yang punya sel kosong

    # Simpan jumlah missing value untuk SEMUA kolom
    missing = kosong.reset_index()
    missing.columns = ["Kolom", "Jumlah_Missing"]
    missing.to_csv(os.path.join(FOLDER, f"{nama}_03_missing_values.csv"), index=False)
    print("Tersimpan:", f"{nama}_03_missing_values.csv")
