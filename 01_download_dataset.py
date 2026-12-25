# =========================
# 1. Download dataset
# Output: data_mentah/<file>.csv  (salinan data asli, tidak diubah)
# =========================
import os
import shutil
import kagglehub

BASE = os.path.dirname(os.path.abspath(__file__))
FOLDER_MENTAH = os.path.join(BASE, "data_mentah")
os.makedirs(FOLDER_MENTAH, exist_ok=True)

# File utama untuk dashboard (1 baris = 1 pertandingan).
# Dataset ini berisi beberapa file CSV; file lain bisa sangat besar,
# jadi hanya file ini yang dipakai agar ringan saat upload ke GitHub.
FILE_DIPAKAI = ["matchinfo.csv"]

# Download dataset (disimpan sementara di cache kagglehub)
path = kagglehub.dataset_download("chuckephron/leagueoflegends")
print("Path to dataset files:", path)

# Melihat isi folder dataset
files = os.listdir(path)
print("Isi folder dataset:")
print(files)

# Ambil semua file CSV di folder dataset
csv_files = [f for f in files if f.lower().endswith(".csv")]
if not csv_files:
    raise SystemExit("Tidak ada file CSV di dataset ini.")

# Pilih file yang dipakai; kalau namanya tidak ada, pakai semua file CSV
dipilih = [f for f in csv_files if f.lower() in FILE_DIPAKAI]
if not dipilih:
    print("\nPERINGATAN: file", FILE_DIPAKAI, "tidak ditemukan, semua CSV disalin.")
    dipilih = csv_files

# Simpan salinan data mentah ke folder data_mentah/
for nama_file in dipilih:
    shutil.copy(os.path.join(path, nama_file), os.path.join(FOLDER_MENTAH, nama_file))
    print("Tersimpan:", os.path.join("data_mentah", nama_file))
