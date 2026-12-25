# ==========================================================
# DASHBOARD LEAGUE OF LEGENDS (PERTANDINGAN KOMPETITIF) - STREAMLIT
# cara menjalankan (dari folder project, venv aktif):
#     streamlit run app.py
# Fungsi hitungan diambil dari analisis.py agar angka di dashboard
# sama dengan tabel CSV di folder hasil_analisis/.
# ==========================================================

# ---------- 1. IMPORT LIBRARY ----------
import pandas as pd
import plotly.express as px
import streamlit as st

import analisis as an
from analisis import KOLOM


# ---------- 2. PENGATURAN HALAMAN ----------
# harus menjadi perintah streamlit PERTAMA di dalam skrip
st.set_page_config(
    page_title="Dashboard League of Legends",
    page_icon="🎮",
    layout="wide",
)

# warna konsisten di semua grafik
WARNA_BIRU = "#2E6FD8"
WARNA_MERAH = "#D84A4A"
WARNA_NETRAL = "#6B7A90"


# ---------- 3. FUNGSI BANTU ----------
def fmt_angka(x, desimal=0):
    """1234567.8 -> '1.234.568' (pemisah ribuan titik, desimal koma)."""
    teks = f"{x:,.{desimal}f}"
    return teks.replace(",", "§").replace(".", ",").replace("§", ".")


def rapikan_grafik(fig):
    """Pengaturan tampilan yang sama untuk semua grafik."""
    fig.update_layout(
        separators=",.",
        margin=dict(l=10, r=10, t=50, b=10),
        legend_title_text="",
        hoverlabel=dict(font_size=13),
    )
    return fig


# ---------- 4. MEMBACA DATA (DENGAN CACHE) ----------
# @st.cache_data: file hanya dibaca SEKALI, interaksi berikutnya cepat.
@st.cache_data
def load_data():
    return an.baca_data()


try:
    df = load_data()
except (FileNotFoundError, ValueError) as e:
    st.error("Data bersih belum siap atau kolomnya tidak cocok.")
    st.code(str(e))
    st.info("Jalankan dulu:  python run_pipeline.py")
    st.stop()


# ---------- 5. SIDEBAR: FILTER ----------
st.sidebar.header("🔎 Filter Data")

# 5a. rentang tahun (dataset ini tidak punya tanggal, hanya tahun & musim)
tahun_min, tahun_max = int(df["Tahun"].min()), int(df["Tahun"].max())
if tahun_min < tahun_max:
    rentang_tahun = st.sidebar.slider("Rentang tahun", tahun_min, tahun_max, (tahun_min, tahun_max))
else:
    rentang_tahun = (tahun_min, tahun_max)
    st.sidebar.caption(f"Data hanya tahun {tahun_min}")

# 5b. filter kategori (pilihan ganda)
semua_musim = sorted(df[KOLOM["musim"]].unique())
pilih_musim = st.sidebar.multiselect("Musim", semua_musim, default=semua_musim)

semua_liga = sorted(df[KOLOM["liga"]].unique())
pilih_liga = st.sidebar.multiselect("Liga", semua_liga, default=semua_liga)

semua_tipe = sorted(df[KOLOM["tipe"]].unique())
pilih_tipe = st.sidebar.multiselect("Tipe pertandingan", semua_tipe, default=semua_tipe)

# 5c. filter durasi game
durasi_min = int(df[KOLOM["durasi"]].min())
durasi_max = int(df[KOLOM["durasi"]].max()) + 1
if durasi_min < durasi_max:
    rentang_durasi = st.sidebar.slider("Durasi game (menit)", durasi_min, durasi_max,
                                       (durasi_min, durasi_max))
else:
    rentang_durasi = (durasi_min, durasi_max)

# 5d. filter tim (kosong = semua tim)
semua_tim = sorted(pd.concat([df[KOLOM["tim_biru"]], df[KOLOM["tim_merah"]]]).dropna().unique())
pilih_tim = st.sidebar.multiselect("Hanya game yang melibatkan tim (kosong = semua)", semua_tim)

st.sidebar.caption("Sumber: data bersih (hasil_perbaikan/clean_*.csv)")


# ---------- 6. MENERAPKAN FILTER ----------
syarat = (
    df["Tahun"].between(rentang_tahun[0], rentang_tahun[1])
    & df[KOLOM["musim"]].isin(pilih_musim)
    & df[KOLOM["liga"]].isin(pilih_liga)
    & df[KOLOM["tipe"]].isin(pilih_tipe)
    & df[KOLOM["durasi"]].between(rentang_durasi[0], rentang_durasi[1])
)
if pilih_tim:
    syarat &= df[KOLOM["tim_biru"]].isin(pilih_tim) | df[KOLOM["tim_merah"]].isin(pilih_tim)
df_filter = df[syarat]

# jika filter menghasilkan data kosong, hentikan skrip dengan pesan ramah
if df_filter.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Silakan ubah filter di sidebar.")
    st.stop()


# ---------- 7. JUDUL ----------
st.title("🎮 Dashboard Pertandingan Kompetitif League of Legends")
st.caption(
    f"Tahun {rentang_tahun[0]}–{rentang_tahun[1]} · "
    f"{fmt_angka(len(df_filter))} dari {fmt_angka(len(df))} pertandingan ditampilkan"
)


# ---------- 8. KARTU KPI ----------
kpi = an.hitung_kpi(df_filter)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Pertandingan", fmt_angka(kpi["Total Pertandingan"]))
k2.metric("Jumlah Tim", fmt_angka(kpi["Jumlah Tim"]))
k3.metric("Rata-rata Durasi", f"{fmt_angka(kpi['Rata-rata Durasi (menit)'], 1)} menit")
k4.metric("Win Rate Blue Side", f"{fmt_angka(kpi['Win Rate Blue Side (%)'], 1)}%")
k5.metric("Champion Unik Dipakai", fmt_angka(kpi["Champion Unik Dipakai"]))

st.divider()


# ---------- 9. TAB HALAMAN ----------
tab1, tab2, tab3, tab4 = st.tabs(
    ["📈 Tren & Liga", "🛡️ Sisi & Tim", "🧙 Champion", "📄 Data"]
)

# ===== TAB 1: TREN & LIGA =====
with tab1:
    # PERTANYAAN 1: bagaimana jumlah game & durasi berubah dari periode ke periode?
    st.subheader("Bagaimana perkembangan jumlah game dan durasi dari periode ke periode?")
    tren = an.tren_per_periode(df_filter)

    kiri, kanan = st.columns(2)
    with kiri:
        fig_game = px.bar(
            tren, x="Periode", y="Jumlah_Game", text="Jumlah_Game",
            title="Jumlah Pertandingan per Periode",
            labels={"Jumlah_Game": "Jumlah game", "Periode": ""},
            color_discrete_sequence=[WARNA_BIRU],
        )
        st.plotly_chart(rapikan_grafik(fig_game))
    with kanan:
        fig_durasi = px.line(
            tren, x="Periode", y="Rata_Durasi_Menit", markers=True,
            title="Rata-rata Durasi Game per Periode",
            labels={"Rata_Durasi_Menit": "Menit", "Periode": ""},
            color_discrete_sequence=[WARNA_MERAH],
        )
        st.plotly_chart(rapikan_grafik(fig_durasi))

    # PERTANYAAN 2: liga mana yang paling banyak bertanding & paling lama durasinya?
    st.subheader("Liga mana yang paling banyak bertanding dan paling lama durasinya?")
    per_liga = an.ringkasan_per_kelompok(df_filter, KOLOM["liga"])

    kiri, kanan = st.columns(2)
    with kiri:
        fig_liga = px.bar(
            per_liga.sort_values("Jumlah_Game"), x="Jumlah_Game", y=KOLOM["liga"],
            orientation="h", text="Jumlah_Game", title="Jumlah Pertandingan per Liga",
            labels={"Jumlah_Game": "Jumlah game", KOLOM["liga"]: ""},
            color_discrete_sequence=[WARNA_BIRU],
        )
        st.plotly_chart(rapikan_grafik(fig_liga))
    with kanan:
        fig_dliga = px.bar(
            per_liga.sort_values("Rata_Durasi_Menit"), x="Rata_Durasi_Menit", y=KOLOM["liga"],
            orientation="h", text_auto=".1f", title="Rata-rata Durasi Game per Liga (menit)",
            labels={"Rata_Durasi_Menit": "Menit", KOLOM["liga"]: ""},
            color_discrete_sequence=[WARNA_NETRAL],
        )
        st.plotly_chart(rapikan_grafik(fig_dliga))

    # PERTANYAAN 3 (pivot table): kombinasi liga & tahun mana yang durasinya terpanjang?
    st.subheader("Kombinasi liga dan tahun mana yang permainannya paling lama?")
    pivot_durasi = an.pivot_liga_tahun(df_filter, "durasi")
    fig_heat = px.imshow(
        pivot_durasi, text_auto=".1f", aspect="auto", color_continuous_scale="Blues",
        title="Rata-rata Durasi (menit): Liga × Tahun",
        labels={"x": "Tahun", "y": "", "color": "Menit"},
    )
    st.plotly_chart(rapikan_grafik(fig_heat))

# ===== TAB 2: SISI & TIM =====
with tab2:
    # PERTANYAAN 4: apakah Blue side lebih diuntungkan?
    st.subheader("Apakah sisi Blue lebih diuntungkan daripada sisi Red?")
    sisi = an.winrate_sisi_per_tahun(df_filter)

    kiri, kanan = st.columns(2)
    with kiri:
        fig_sisi = px.line(
            sisi, x="Tahun", y=["Winrate_Blue_Persen", "Winrate_Red_Persen"], markers=True,
            title="Win Rate Blue vs Red per Tahun (%)",
            labels={"value": "Win rate (%)", "variable": ""},
            color_discrete_sequence=[WARNA_BIRU, WARNA_MERAH],
        )
        fig_sisi.add_hline(y=50, line_dash="dash", line_color="gray")
        fig_sisi.update_xaxes(dtick=1)
        st.plotly_chart(rapikan_grafik(fig_sisi))
    with kanan:
        per_durasi = an.winrate_per_durasi(df_filter)
        fig_wd = px.bar(
            per_durasi, x="Kelompok_Durasi", y="Winrate_Blue_Persen", text_auto=".1f",
            title="Win Rate Blue Side menurut Durasi Game (%)",
            labels={"Kelompok_Durasi": "Durasi game", "Winrate_Blue_Persen": "Win rate Blue (%)"},
            color_discrete_sequence=[WARNA_BIRU],
        )
        fig_wd.add_hline(y=50, line_dash="dash", line_color="gray")
        st.plotly_chart(rapikan_grafik(fig_wd))

    # PERTANYAAN 5: tim mana yang paling sering menang?
    st.subheader("Tim mana yang paling sering menang?")
    k_a, k_b = st.columns(2)
    min_game = k_a.slider("Minimal jumlah game per tim", 1, 100, 20)
    n_tim = k_b.slider("Tampilkan berapa tim teratas?", 3, 20, 10)

    tim = an.winrate_tim(df_filter, min_game=min_game).head(n_tim)
    if tim.empty:
        st.info("Tidak ada tim yang memenuhi syarat minimal game. Turunkan nilai slider.")
    else:
        fig_tim = px.bar(
            tim.sort_values("Winrate_Persen"), x="Winrate_Persen", y="Tim", orientation="h",
            text_auto=".1f", title=f"{len(tim)} Tim dengan Win Rate Tertinggi (min. {min_game} game)",
            labels={"Winrate_Persen": "Win rate (%)", "Tim": ""},
            color_discrete_sequence=[WARNA_BIRU],
        )
        fig_tim.add_vline(x=50, line_dash="dash", line_color="gray")
        st.plotly_chart(rapikan_grafik(fig_tim))

# ===== TAB 3: CHAMPION =====
with tab3:
    champ_long = an.format_champion(df_filter)
    if champ_long.empty:
        st.info("Kolom pilihan champion (berakhiran 'Champ') tidak ditemukan di data ini.")
    else:
        # PERTANYAAN 6: champion apa yang paling sering dipilih & seberapa sering menang?
        st.subheader("Champion apa yang paling sering dipilih, dan apakah sering menang?")
        k_a, k_b = st.columns(2)
        min_pick = k_a.slider("Minimal jumlah dipilih", 1, 200, 30)
        n_champ = k_b.slider("Tampilkan berapa champion teratas?", 5, 30, 15)

        champ = an.tabel_champion(champ_long, total_game=len(df_filter), min_pick=min_pick)
        if champ.empty:
            st.info("Tidak ada champion yang memenuhi syarat. Turunkan nilai slider.")
        else:
            kiri, kanan = st.columns(2)
            with kiri:
                teratas = champ.head(n_champ).sort_values("Dipilih")
                fig_pick = px.bar(
                    teratas, x="Dipilih", y="Champion", orientation="h",
                    color="Winrate_Persen", color_continuous_scale="RdBu", range_color=(40, 60),
                    title=f"{len(teratas)} Champion Paling Sering Dipilih (warna = win rate)",
                    labels={"Dipilih": "Jumlah dipilih", "Champion": "", "Winrate_Persen": "Win rate (%)"},
                )
                st.plotly_chart(rapikan_grafik(fig_pick))
            with kanan:
                fig_sc = px.scatter(
                    champ, x="Pick_Rate_Persen", y="Winrate_Persen", size="Dipilih",
                    hover_name="Champion", size_max=30,
                    title="Pick Rate vs Win Rate Champion",
                    labels={"Pick_Rate_Persen": "Pick rate (% game)", "Winrate_Persen": "Win rate (%)"},
                    color_discrete_sequence=[WARNA_BIRU],
                )
                fig_sc.add_hline(y=50, line_dash="dash", line_color="gray")
                st.plotly_chart(rapikan_grafik(fig_sc))

            # PERTANYAAN 7 (pivot table): di role mana champion teratas dimainkan?
            st.subheader("Di role mana champion teratas dimainkan?")
            pivot_role = an.pivot_role_champion(champ_long, top_n=min(n_champ, 15))
            fig_role = px.imshow(
                pivot_role, text_auto=True, aspect="auto", color_continuous_scale="Blues",
                title="Jumlah Dimainkan: Champion × Role",
                labels={"x": "Role", "y": "", "color": "Dimainkan"},
            )
            st.plotly_chart(rapikan_grafik(fig_role))

# ===== TAB 4: DATA =====
with tab4:
    st.subheader("Data Pertandingan (sesuai filter)")
    kolom_tampil = [c for c in [
        "Tahun", KOLOM["musim"], KOLOM["liga"], KOLOM["tipe"], KOLOM["tim_biru"],
        KOLOM["tim_merah"], "Sisi_Menang", "Tim_Menang", KOLOM["durasi"],
    ] if c in df_filter.columns]
    st.dataframe(
        df_filter[kolom_tampil].sort_values(["Tahun", KOLOM["liga"]], ascending=[False, True]),
        hide_index=True,
    )

    # tombol unduh data hasil filter
    csv = df_filter.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Unduh data (CSV)", data=csv,
                       file_name="data_pertandingan_terfilter.csv", mime="text/csv")

    with st.expander("🗺️ Peta kolom (Waktu / Angka / Kategori / Identitas)"):
        st.dataframe(an.peta_kolom(df), hide_index=True)


# ---------- 10. INSIGHT OTOMATIS ----------
st.divider()
st.subheader("💡 Insight Singkat")

liga_teratas = an.ringkasan_per_kelompok(df_filter, KOLOM["liga"]).iloc[0]
tren_filter = an.tren_per_periode(df_filter)
periode_terlama = tren_filter.loc[tren_filter["Rata_Durasi_Menit"].idxmax()]
wr_biru = kpi["Win Rate Blue Side (%)"]
sisi_unggul = "Blue" if wr_biru > 50 else "Red"

teks = [
    f"- Liga dengan pertandingan terbanyak: **{liga_teratas[KOLOM['liga']]}** "
    f"({fmt_angka(liga_teratas['Jumlah_Game'])} game).",
    f"- Periode dengan durasi rata-rata terpanjang: **{periode_terlama['Periode']}** "
    f"({fmt_angka(periode_terlama['Rata_Durasi_Menit'], 1)} menit).",
    f"- Sisi yang menang lebih sering: **{sisi_unggul}** "
    f"(Blue {fmt_angka(wr_biru, 1)}% vs Red {fmt_angka(100 - wr_biru, 1)}%).",
]
tim_terbaik = an.winrate_tim(df_filter, min_game=20)
if not tim_terbaik.empty:
    teks.append(f"- Tim dengan win rate tertinggi (min. 20 game): **{tim_terbaik.iloc[0]['Tim']}** "
                f"({fmt_angka(tim_terbaik.iloc[0]['Winrate_Persen'], 1)}%).")
st.markdown("\n".join(teks))
