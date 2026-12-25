# =========================
# 5. Hapus baris duplikat (setelah strip & title)
# Input : hasil_perbaikan/*_04_standar.csv
# Output: hasil_perbaikan/<nama>_05_unik.csv
#         hasil_perbaikan/clean_<nama>.csv  (data bersih FINAL untuk dashboard)
# =========================
import os
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(BASE, "hasil_perbaikan")

# Ambil file hasil tahap 4
csv_files = [f for f in os.listdir(FOLDER) if f.endswith("_04_standar.csv")]

for nama_file in csv_files:
    nama = nama_file.replace("_04_standar.csv", "")
    df = pd.read_csv(os.path.join(FOLDER, nama_file))

    sebelum = len(df)
    df = df.drop_duplicates()
    print(f"Duplikat dihapus ({nama}): {sebelum - len(df)} baris | sisa {len(df)} baris")

    # Simpan hasil tahap ini (index=False agar index tidak jadi kolom baru)
    df.to_csv(os.path.join(FOLDER, f"{nama}_05_unik.csv"), index=False)
    print("Tersimpan:", f"{nama}_05_unik.csv")

    # Simpan data bersih final (dipakai analisis.py dan app.py)
    df.to_csv(os.path.join(FOLDER, f"clean_{nama}.csv"), index=False)
    print("Data bersih final:", f"clean_{nama}.csv")
