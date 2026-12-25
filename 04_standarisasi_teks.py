# =========================
# 4. Hapus spasi berlebih & samakan format huruf di kolom teks
# Input : hasil_perbaikan/*_02_dibaca.csv
# Output: hasil_perbaikan/<nama>_04_standar.csv
# =========================
import os
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(BASE, "hasil_perbaikan")

# Kolom ini hanya di-strip, TIDAK di-title():
# - Address        : berisi alamat/ID, kalau diubah hurufnya tidak valid lagi
# - League & TeamTag: singkatan (NALCS, TSM, SKT) akan rusak jadi "Nalcs", "Tsm", "Skt"
KOLOM_JANGAN_DI_TITLE = ["Address", "League", "blueTeamTag", "redTeamTag"]

# Ambil file hasil tahap 2
csv_files = [f for f in os.listdir(FOLDER) if f.endswith("_02_dibaca.csv")]

for nama_file in csv_files:
    nama = nama_file.replace("_02_dibaca.csv", "")
    df = pd.read_csv(os.path.join(FOLDER, nama_file))

    # Nama kolom: hapus spasi di awal & akhir
    df.columns = df.columns.str.strip()

    # Kolom teks = kolom yang isinya bukan angka/boolean
    kolom_teks = [k for k in df.columns if pd.api.types.is_string_dtype(df[k])]

    for kolom in kolom_teks:
        df[kolom] = df[kolom].str.strip()           # hapus spasi di awal & akhir
        if kolom not in KOLOM_JANGAN_DI_TITLE:
            df[kolom] = df[kolom].str.title()       # samakan format huruf (Title Case)

    print(f"{nama}: {len(kolom_teks)} kolom teks distandarisasi")

    # Simpan hasil tahap ini (index=False agar index tidak jadi kolom baru)
    df.to_csv(os.path.join(FOLDER, f"{nama}_04_standar.csv"), index=False)
    print("Tersimpan:", f"{nama}_04_standar.csv")
