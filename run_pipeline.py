# ==========================================================
# MENJALANKAN SELURUH PROSES PEMBERSIHAN DATA SEKALIGUS
# cara pakai (dari folder project):  python run_pipeline.py
# ==========================================================
import subprocess
import sys

# urutan skrip, dari download sampai data bersih final
langkah = [
    "01_download_dataset.py",    # 1. download dataset ke data_mentah/
    "02_baca_data.py",           # 2. baca data
    "03_cek_missing_values.py",  # 3. cek missing values
    "04_standarisasi_teks.py",   # 4. strip + title
    "05_hapus_duplikat.py",      # 5. hapus duplikat + simpan data final
]

for nomor, skrip in enumerate(langkah, start=1):
    print("=" * 60)
    print(f"LANGKAH {nomor}: {skrip}")
    print("=" * 60)
    # sys.executable = python milik virtual environment yang sedang aktif
    hasil = subprocess.run([sys.executable, skrip])
    if hasil.returncode != 0:
        print(f"\nBERHENTI: {skrip} gagal dijalankan. Periksa pesan error di atas.")
        sys.exit(1)
    print()

print("SELESAI. Data bersih final ada di folder hasil_perbaikan/ (clean_*.csv)")
print("Lanjut:  python analisis.py   lalu   streamlit run app.py")
