# ==========================================================
# ANALISIS DATA - LEAGUE OF LEGENDS (matchinfo.csv)
# input : hasil_perbaikan/clean_*.csv   (data bersih dari 05_hapus_duplikat.py)
# output: hasil_analisis/*.csv          (semua tabel hasil analisis)
#
# TUJUAN (ditentukan dulu sebelum analisis, ini yang akan tampil di dashboard):
#   1. Bagaimana perkembangan jumlah pertandingan & durasi game dari waktu ke waktu?
#   2. Liga mana yang paling banyak bertanding dan paling lama durasinya?
#   3. Apakah sisi Blue lebih diuntungkan daripada sisi Red?
#   4. Tim mana yang paling sering menang?
#   5. Champion mana yang paling sering dipilih dan seberapa sering menang?
#
# cara pakai (dari folder project):  python analisis.py
# File ini juga di-import oleh app.py, jadi hitungan di dashboard
# sama persis dengan hitungan di sini.
# ==========================================================

# import library yang dibutuhkan
import re
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).parent
FOLDER_DATA = BASE / "hasil_perbaikan"
FOLDER_HASIL = BASE / "hasil_analisis"

# ==========================================================
# 1. PEMETAAN NAMA KOLOM
# Kalau nama kolom di datamu berbeda, cukup ubah isi dictionary ini.
# ==========================================================
KOLOM = {
    "id": "Address",         # identitas unik 1 pertandingan
    "liga": "League",        # kategori
    "tahun": "Year",         # waktu
    "musim": "Season",       # waktu (Spring / Summer)
    "tipe": "Type",          # kategori (Season / Playoffs / International, dst.)
    "tim_biru": "blueTeamTag",
    "tim_merah": "redTeamTag",
    "hasil_biru": "bResult",     # 1 = Blue menang, 0 = Red menang
    "durasi": "gamelength",      # angka (menit)
}

# kolom turunan yang kita buat sendiri
URUTAN_MUSIM = {"Spring": 1, "Summer": 2}
BATAS_DURASI = [0, 30, 35, 40, 45, 1000]
LABEL_DURASI = ["< 30 mnt", "30-35 mnt", "35-40 mnt", "40-45 mnt", "> 45 mnt"]

# peran kolom (untuk tabel pemetaan)
KOLOM_WAKTU = {"Year", "Season", "Tahun", "Periode", "Urut_Periode"}


# ==========================================================
# 2. MEMBACA DATA BERSIH
# ==========================================================
def kolom_wajib():
    """Kolom yang harus ada supaya analisis bisa berjalan."""
    return [KOLOM[k] for k in ["id", "liga", "tahun", "musim", "tipe",
                               "tim_biru", "tim_merah", "hasil_biru", "durasi"]]


def cari_file_data():
    """Cari file clean_*.csv yang memiliki semua kolom wajib."""
    if not FOLDER_DATA.exists():
        raise FileNotFoundError("Folder hasil_perbaikan/ belum ada. Jalankan run_pipeline.py dulu.")
    kandidat = sorted(f for f in FOLDER_DATA.iterdir()
                      if f.name.startswith("clean_") and f.suffix == ".csv")
    if not kandidat:
        raise FileNotFoundError("Belum ada file clean_*.csv. Jalankan run_pipeline.py dulu.")
    for file in kandidat:
        kolom_ada = pd.read_csv(file, nrows=0).columns
        if all(k in kolom_ada for k in kolom_wajib()):
            return file
    # tidak ada yang cocok: beri tahu kolom apa saja yang ditemukan
    pesan = [f"Tidak ada file clean_*.csv yang memuat kolom {kolom_wajib()}."]
    for file in kandidat:
        pesan.append(f"- {file.name}: {list(pd.read_csv(file, nrows=0).columns)}")
    pesan.append("Sesuaikan isi dictionary KOLOM di analisis.py dengan nama kolom datamu.")
    raise ValueError("\n".join(pesan))


def baca_data():
    """Baca data bersih lalu tambahkan kolom turunan."""
    df = pd.read_csv(cari_file_data())
    return siapkan_data(df)


# ==========================================================
# 3. KOLOM TURUNAN (dari kolom Waktu & Angka)
# Dataset ini hanya punya Tahun & Musim (tidak ada bulan/tanggal),
# jadi "periode" = Tahun + Musim, misalnya "2016 Spring".
# ==========================================================
def siapkan_data(df):
    df = df.copy()

    # pastikan kolom angka bertipe angka, buang baris yang rusak
    for k in ["tahun", "durasi", "hasil_biru"]:
        df[KOLOM[k]] = pd.to_numeric(df[KOLOM[k]], errors="coerce")
    df = df.dropna(subset=[KOLOM["tahun"], KOLOM["durasi"], KOLOM["hasil_biru"]])

    # --- kolom turunan dari Waktu ---
    df["Tahun"] = df[KOLOM["tahun"]].astype(int)
    df["Periode"] = df["Tahun"].astype(str) + " " + df[KOLOM["musim"]].astype(str)
    df["Urut_Periode"] = df["Tahun"] * 10 + df[KOLOM["musim"]].map(URUTAN_MUSIM).fillna(3).astype(int)

    # --- kolom turunan dari hasil pertandingan ---
    biru_menang = df[KOLOM["hasil_biru"]] == 1
    df["Sisi_Menang"] = np.where(biru_menang, "Blue", "Red")
    df["Tim_Menang"] = np.where(biru_menang, df[KOLOM["tim_biru"]], df[KOLOM["tim_merah"]])
    df["Tim_Kalah"] = np.where(biru_menang, df[KOLOM["tim_merah"]], df[KOLOM["tim_biru"]])

    # --- kolom turunan dari durasi (dikelompokkan) ---
    df["Kelompok_Durasi"] = pd.cut(df[KOLOM["durasi"]], bins=BATAS_DURASI,
                                   labels=LABEL_DURASI).astype(str)
    return df.reset_index(drop=True)


# ==========================================================
# 4. PEMETAAN PERAN KOLOM (Waktu / Angka / Kategori / Identitas)
# ==========================================================
def peran_kolom(nama, seri):
    if nama == KOLOM["id"]:
        return "Identitas"
    if nama in KOLOM_WAKTU:
        return "Waktu"
    if pd.api.types.is_numeric_dtype(seri):
        return "Angka"
    return "Kategori"


def peta_kolom(df):
    baris = []
    for nama in df.columns:
        baris.append({
            "Kolom": nama,
            "Peran": peran_kolom(nama, df[nama]),
            "Tipe_Data": str(df[nama].dtype),
            "Nilai_Unik": df[nama].nunique(),
            "Contoh_Nilai": str(df[nama].dropna().iloc[0]) if df[nama].notna().any() else "",
        })
    return pd.DataFrame(baris)


# ==========================================================
# 5. KPI (5 indikator utama)
# ==========================================================
def kolom_champion(df):
    """Semua kolom pilihan champion, misalnya blueTopChamp, redADCChamp."""
    return [c for c in df.columns if c.lower().endswith("champ")]


def hitung_kpi(df):
    tim_unik = pd.concat([df[KOLOM["tim_biru"]], df[KOLOM["tim_merah"]]]).nunique()
    kol_champ = kolom_champion(df)
    champ_unik = pd.unique(df[kol_champ].values.ravel()).size if kol_champ else 0
    return {
        "Total Pertandingan": len(df),
        "Jumlah Tim": tim_unik,
        "Rata-rata Durasi (menit)": df[KOLOM["durasi"]].mean(),
        "Win Rate Blue Side (%)": (df[KOLOM["hasil_biru"]] == 1).mean() * 100,
        "Champion Unik Dipakai": champ_unik,
    }


# ==========================================================
# 6. PENGELOMPOKAN (GROUPING) - total & rata-rata per kategori
# ==========================================================
def ringkasan_per_kelompok(df, kolom):
    """Total & rata-rata per kelompok, diurutkan dari yang terbesar."""
    hasil = (
        df.groupby(kolom)
        .agg(Jumlah_Game=(KOLOM["id"], "count"),
             Total_Durasi_Menit=(KOLOM["durasi"], "sum"),
             Rata_Durasi_Menit=(KOLOM["durasi"], "mean"),
             Winrate_Blue_Persen=(KOLOM["hasil_biru"], "mean"))
        .reset_index()
        .sort_values("Jumlah_Game", ascending=False)
    )
    hasil["Winrate_Blue_Persen"] = hasil["Winrate_Blue_Persen"] * 100
    hasil["Porsi_Persen"] = hasil["Jumlah_Game"] / hasil["Jumlah_Game"].sum() * 100
    return hasil.round(2).reset_index(drop=True)


# ==========================================================
# 7. TREN & PERTUMBUHAN
# ==========================================================
def tren_per_periode(df):
    """Tabel per periode (Tahun + Musim) + pertumbuhan dari periode sebelumnya."""
    hasil = (
        df.groupby(["Urut_Periode", "Periode"])
        .agg(Jumlah_Game=(KOLOM["id"], "count"),
             Rata_Durasi_Menit=(KOLOM["durasi"], "mean"),
             Winrate_Blue_Persen=(KOLOM["hasil_biru"], "mean"))
        .reset_index()
        .sort_values("Urut_Periode")
    )
    hasil["Winrate_Blue_Persen"] = hasil["Winrate_Blue_Persen"] * 100
    hasil["Pertumbuhan_Game_Persen"] = hasil["Jumlah_Game"].pct_change() * 100
    return hasil.round(2).reset_index(drop=True)


def pertumbuhan_tahunan(df):
    """Tabel per tahun + pertumbuhan tahun ke tahun (YoY)."""
    hasil = (
        df.groupby("Tahun")
        .agg(Jumlah_Game=(KOLOM["id"], "count"),
             Rata_Durasi_Menit=(KOLOM["durasi"], "mean"))
        .reset_index()
        .sort_values("Tahun")
    )
    hasil["Pertumbuhan_Game_Persen"] = hasil["Jumlah_Game"].pct_change() * 100
    hasil["Perubahan_Durasi_Menit"] = hasil["Rata_Durasi_Menit"].diff()
    return hasil.round(2)


# ==========================================================
# 8. WIN RATE SISI, TIM, DAN CHAMPION
# ==========================================================
def winrate_sisi_per_tahun(df):
    hasil = (
        df.groupby("Tahun")
        .agg(Jumlah_Game=(KOLOM["id"], "count"),
             Winrate_Blue_Persen=(KOLOM["hasil_biru"], "mean"))
        .reset_index()
    )
    hasil["Winrate_Blue_Persen"] = hasil["Winrate_Blue_Persen"] * 100
    hasil["Winrate_Red_Persen"] = 100 - hasil["Winrate_Blue_Persen"]
    return hasil.round(2)


def winrate_per_durasi(df):
    """Apakah keunggulan Blue berubah pada game yang makin lama?"""
    hasil = (
        df.groupby("Kelompok_Durasi")
        .agg(Jumlah_Game=(KOLOM["id"], "count"),
             Winrate_Blue_Persen=(KOLOM["hasil_biru"], "mean"))
        .reset_index()
    )
    hasil["Winrate_Blue_Persen"] = hasil["Winrate_Blue_Persen"] * 100
    # urutkan sesuai urutan durasi, bukan abjad
    hasil["urut"] = hasil["Kelompok_Durasi"].map({l: i for i, l in enumerate(LABEL_DURASI)})
    return hasil.sort_values("urut").drop(columns="urut").round(2).reset_index(drop=True)


def format_tim(df):
    """Ubah 1 baris pertandingan menjadi 2 baris (1 untuk Blue, 1 untuk Red)."""
    biru = pd.DataFrame({
        "Tim": df[KOLOM["tim_biru"]], "Sisi": "Blue",
        "Menang": (df[KOLOM["hasil_biru"]] == 1).astype(int),
    })
    merah = pd.DataFrame({
        "Tim": df[KOLOM["tim_merah"]], "Sisi": "Red",
        "Menang": (df[KOLOM["hasil_biru"]] == 0).astype(int),
    })
    return pd.concat([biru, merah], ignore_index=True)


def winrate_tim(df, min_game=20):
    """Win rate per tim (hanya tim dengan minimal `min_game` pertandingan)."""
    tim = format_tim(df).groupby("Tim").agg(Jumlah_Game=("Menang", "count"),
                                             Menang=("Menang", "sum")).reset_index()
    tim["Kalah"] = tim["Jumlah_Game"] - tim["Menang"]
    tim["Winrate_Persen"] = tim["Menang"] / tim["Jumlah_Game"] * 100
    tim = tim[tim["Jumlah_Game"] >= min_game]
    return tim.sort_values(["Winrate_Persen", "Jumlah_Game"], ascending=False).round(2).reset_index(drop=True)


def format_champion(df):
    """Ubah kolom champion (blueTopChamp, redADCChamp, ...) menjadi satu tabel panjang."""
    potongan = []
    for kol in kolom_champion(df):
        sisi = "Blue" if kol.lower().startswith("blue") else "Red"
        # nama role = nama kolom tanpa awalan blue/red dan akhiran Champ
        role = re.sub(r"^(blue|red)", "", kol, flags=re.IGNORECASE)
        role = re.sub(r"champ$", "", role, flags=re.IGNORECASE)
        menang = (df[KOLOM["hasil_biru"]] == 1) if sisi == "Blue" else (df[KOLOM["hasil_biru"]] == 0)
        potongan.append(pd.DataFrame({
            "Champion": df[kol], "Role": role, "Sisi": sisi, "Menang": menang.astype(int),
        }))
    if not potongan:
        return pd.DataFrame(columns=["Champion", "Role", "Sisi", "Menang"])
    hasil = pd.concat(potongan, ignore_index=True)
    return hasil.dropna(subset=["Champion"]).query("Champion != ''")


def tabel_champion(champ_long, total_game, min_pick=30):
    """Jumlah dipilih, pick rate, dan win rate tiap champion."""
    if champ_long.empty:
        return pd.DataFrame(columns=["Champion", "Dipilih", "Menang", "Pick_Rate_Persen", "Winrate_Persen"])
    hasil = champ_long.groupby("Champion").agg(Dipilih=("Menang", "count"),
                                                Menang=("Menang", "sum")).reset_index()
    hasil["Pick_Rate_Persen"] = hasil["Dipilih"] / total_game * 100
    hasil["Winrate_Persen"] = hasil["Menang"] / hasil["Dipilih"] * 100
    hasil = hasil[hasil["Dipilih"] >= min_pick]
    return hasil.sort_values("Dipilih", ascending=False).round(2).reset_index(drop=True)


def pivot_role_champion(champ_long, top_n=10):
    """Pivot table: berapa kali champion teratas dimainkan di tiap role."""
    if champ_long.empty:
        return pd.DataFrame()
    teratas = champ_long["Champion"].value_counts().head(top_n).index
    data = champ_long[champ_long["Champion"].isin(teratas)]
    pivot = pd.pivot_table(data, index="Champion", columns="Role", values="Menang",
                           aggfunc="count", fill_value=0)
    return pivot.loc[teratas]


# ==========================================================
# 9. TABEL SILANG (PIVOT TABLE) LIGA x TAHUN
# ==========================================================
def pivot_liga_tahun(df, nilai="durasi"):
    """nilai='durasi' -> rata-rata durasi; nilai='game' -> jumlah pertandingan."""
    if nilai == "game":
        return pd.pivot_table(df, index=KOLOM["liga"], columns="Tahun",
                              values=KOLOM["id"], aggfunc="count", fill_value=0)
    return pd.pivot_table(df, index=KOLOM["liga"], columns="Tahun",
                          values=KOLOM["durasi"], aggfunc="mean").round(1)


# ==========================================================
# 10. MENJALANKAN SEMUA ANALISIS & MENYIMPAN KE CSV
# ==========================================================
def judul(teks):
    print()
    print("=" * 60)
    print(teks)
    print("=" * 60)


def simpan(tabel, nama_file):
    """Simpan tabel ke folder hasil_analisis (index=False)."""
    FOLDER_HASIL.mkdir(exist_ok=True)
    tabel.to_csv(FOLDER_HASIL / nama_file, index=False)
    print(f"  -> tersimpan: hasil_analisis/{nama_file}")


def main():
    pd.set_option("display.width", 160)
    pd.set_option("display.max_columns", 15)

    df = baca_data()
    print("Data dipakai:", cari_file_data().name, "| ukuran:", df.shape)

    # ----- 1. PEMETAAN KOLOM -----
    judul("1. PETA KOLOM (Waktu / Angka / Kategori / Identitas)")
    peta = peta_kolom(df)
    print(peta.to_string(index=False))
    simpan(peta, "01_peta_kolom.csv")

    # ----- 2. KPI -----
    judul("2. KPI UTAMA")
    kpi = hitung_kpi(df)
    for nama, nilai in kpi.items():
        print(f"{nama:28}: {nilai:,.2f}")
    simpan(pd.DataFrame({"KPI": list(kpi.keys()), "Nilai": list(kpi.values())}).round(2), "02_kpi.csv")

    # ----- 3. GROUPING -----
    judul("3. RINGKASAN PER LIGA (terbesar -> terkecil)")
    per_liga = ringkasan_per_kelompok(df, KOLOM["liga"])
    print(per_liga)
    simpan(per_liga, "03_ringkasan_per_liga.csv")

    judul("4. RINGKASAN PER TIPE PERTANDINGAN")
    per_tipe = ringkasan_per_kelompok(df, KOLOM["tipe"])
    print(per_tipe)
    simpan(per_tipe, "04_ringkasan_per_tipe.csv")

    # ----- 4. TREN -----
    judul("5. TREN PER PERIODE (Tahun + Musim)")
    tren = tren_per_periode(df)
    print(tren)
    simpan(tren, "05_tren_per_periode.csv")

    judul("6. PERTUMBUHAN PER TAHUN")
    tahunan = pertumbuhan_tahunan(df)
    print(tahunan)
    simpan(tahunan, "06_pertumbuhan_per_tahun.csv")

    # ----- 5. SISI, TIM, CHAMPION -----
    judul("7. WIN RATE SISI BLUE vs RED PER TAHUN")
    sisi = winrate_sisi_per_tahun(df)
    print(sisi)
    simpan(sisi, "07_winrate_sisi_per_tahun.csv")

    judul("8. WIN RATE BLUE PER KELOMPOK DURASI")
    durasi = winrate_per_durasi(df)
    print(durasi)
    simpan(durasi, "08_winrate_per_durasi.csv")

    judul("9. WIN RATE TIM (minimal 20 game)")
    tim = winrate_tim(df, min_game=20)
    print(tim.head(10))
    simpan(tim, "09_winrate_tim.csv")

    judul("10. PICK RATE & WIN RATE CHAMPION (minimal 30 dipilih)")
    champ_long = format_champion(df)
    champ = tabel_champion(champ_long, total_game=len(df), min_pick=30)
    print(champ.head(10))
    simpan(champ, "10_champion.csv")

    # ----- 6. PIVOT TABLE -----
    judul("11. PIVOT: RATA-RATA DURASI (LIGA x TAHUN)")
    pivot_durasi = pivot_liga_tahun(df, "durasi")
    print(pivot_durasi)
    simpan(pivot_durasi.reset_index(), "11_pivot_liga_tahun_durasi.csv")

    judul("12. PIVOT: JUMLAH GAME (LIGA x TAHUN)")
    pivot_game = pivot_liga_tahun(df, "game")
    print(pivot_game)
    simpan(pivot_game.reset_index(), "12_pivot_liga_tahun_game.csv")

    judul("13. PIVOT: CHAMPION x ROLE")
    pivot_role = pivot_role_champion(champ_long, top_n=10)
    print(pivot_role)
    simpan(pivot_role.reset_index(), "13_pivot_champion_role.csv")

    # ----- 7. PERINGKAT / NILAI TERTINGGI -----
    judul("14. NILAI TERTINGGI")
    tertinggi = [
        ("Periode dengan game terbanyak", tren.loc[tren["Jumlah_Game"].idxmax(), "Periode"],
         tren["Jumlah_Game"].max()),
        ("Periode dengan durasi rata-rata terpanjang", tren.loc[tren["Rata_Durasi_Menit"].idxmax(), "Periode"],
         tren["Rata_Durasi_Menit"].max()),
        ("Liga dengan game terbanyak", per_liga.iloc[0][KOLOM["liga"]], per_liga.iloc[0]["Jumlah_Game"]),
        ("Liga dengan durasi rata-rata terpanjang",
         per_liga.loc[per_liga["Rata_Durasi_Menit"].idxmax(), KOLOM["liga"]],
         per_liga["Rata_Durasi_Menit"].max()),
    ]
    if not tim.empty:
        tertinggi.append(("Tim dengan win rate tertinggi", tim.iloc[0]["Tim"], tim.iloc[0]["Winrate_Persen"]))
    if not champ.empty:
        tertinggi.append(("Champion paling sering dipilih", champ.iloc[0]["Champion"], champ.iloc[0]["Dipilih"]))
    tabel_tertinggi = pd.DataFrame(tertinggi, columns=["Hal", "Nama", "Nilai"])
    print(tabel_tertinggi.to_string(index=False))
    simpan(tabel_tertinggi, "14_nilai_tertinggi.csv")

    print("\nSELESAI. Semua tabel analisis ada di folder hasil_analisis/")


if __name__ == "__main__":
    main()
