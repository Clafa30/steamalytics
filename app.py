import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from data_loader import load_data


TITLE = "Steamalytics — Sistem Informasi Game Steam"
st.set_page_config(page_title=TITLE, layout="wide", initial_sidebar_state="collapsed")

# ---- Palet & token (CSS variables) — hindari biru generik ----
PRIMER = "#7DD3A0"        # mint/hijau aksen (warna merek)
AKSEN = "#E0A458"         # amber hangat untuk sorotan
MUTED = "#93A3B8"
GARIS = "#26324A"
LATAR = "#0B1220"
LATAR2 = "#141E33"
TEKS = "#E8EEF6"

WARNA_RATING = {
    "Overwhelmingly Positive": "#4ADE80",
    "Very Positive": "#7DD3A0",
    "Mostly Positive": "#E0A458",
    "Mixed": "#D9A441",
    "Negative": "#F0705A",
    "Tanpa ulasan": "#93A3B8",
}
SERI_WARNA = [PRIMER, AKSEN, "#5EA8D8", "#C084E8", MUTED]

# ---- CSS: spacing scale 4/8px, kartu, kontras, fokus, empty state ----
st.markdown(f"""
<style>
  :root {{
    --primer:{PRIMER}; --aksen:{AKSEN}; --muted:{MUTED};
    --garis:{GARIS}; --latar:{LATAR}; --latar2:{LATAR2}; --teks:{TEKS};
  }}
  .block-container {{ padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1280px; }}
  h1 {{ font-weight: 800; letter-spacing: -0.02em; }}
  h2, h3 {{ font-weight: 700; letter-spacing: -0.01em; }}
  h2 {{ border-left: 3px solid var(--primer); padding-left: 0.6rem; }}
  [data-testid="stMetric"] {{
    background: var(--latar2); border: 1px solid var(--garis);
    border-radius: 12px; padding: 1rem;
  }}
  [data-testid="stMetricLabel"] {{ color: var(--muted); }}
  [data-testid="stMetricValue"] {{ color: var(--teks); font-weight: 700; }}
  div[data-testid="stDataFrame"] {{
    border: 1px solid var(--garis); border-radius: 12px; overflow: hidden;
  }}
  .stSelectbox, .stTextInput, .stSlider, .stMultiSelect label {{ color: var(--teks); }}
  a {{ color: var(--primer); }}
  a:hover {{ color: var(--aksen); }}
  /* fokus terlihat jelas untuk aksesibilitas keyboard */
  :focus-visible {{ outline: 2px solid var(--aksen) !important; outline-offset: 2px; }}
  /* tombol & kontrol area sentuh minimal */
  button[kind="primary"], .stDownloadButton > button {{ min-height: 44px; }}
  .stCaption, [data-testid="stCaptionContainer"] {{ color: var(--muted); }}
  hr {{ border-color: var(--garis); }}
  /* satu halaman: sembunyikan sidebar multi-halaman lama */
  [data-testid="stSidebar"] {{ display: none; }}
  [data-testid="collapsedControl"] {{ display: none; }}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------- util

def angka(value):
    return f"{int(value):,}".replace(",", ".")


def tampilkan(fig):
    fig.update_layout(
        margin=dict(t=12, b=12), separators=",.",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=MUTED),
        colorway=SERI_WARNA,
    )
    fig.update_xaxes(gridcolor=GARIS)
    fig.update_yaxes(gridcolor=GARIS)
    st.plotly_chart(fig, config={"displayModeBar": False}, width="stretch")


def label_rating(pct):
    """Label konsensus ulasan ala Steam berdasarkan persentase positif."""
    if pd.isna(pct):
        return "Tanpa ulasan"
    if pct >= 95:
        return "Overwhelmingly Positive"
    if pct >= 85:
        return "Very Positive"
    if pct >= 75:
        return "Mostly Positive"
    if pct >= 60:
        return "Mixed"
    return "Negative"


GENRE_LIST = ["Action", "Adventure", "RPG", "Strategy", "Simulation",
              "Sports", "Racing", "Puzzle", "Shooter", "Horror",
              "Indie", "Casual", "Free To Play", "Massively Multiplayer"]


# ---------------------------------------------------------------- data

@st.cache_data(show_spinner=False)
def siapkan_data():
    df = load_data()
    df = df.copy()
    # Satu genre utama (genre pertama) untuk filter cepat
    df["genre_utama"] = df["genres_text"].fillna("").str.split(" | ", regex=False).str[0]
    df["label_rating"] = df["pct_pos_total"].apply(label_rating)
    return df


df = siapkan_data()


# ================================================================ 1. HEADER

st.title(TITLE)
st.caption("Peak CCU adalah jumlah pemain serentak tertinggi yang tercatat untuk satu aplikasi, "
           "bukan pengguna unik. Angka estimasi pemilik berupa rentang; titik tengahnya hanya pendekatan.")

kategori = df["price_status"].value_counts().reindex(["Harga 0", "Berbayar"], fill_value=0)
for kolom, label, nilai in zip(
        st.columns(4),
        ["Total aplikasi", "Aplikasi Harga 0", "Aplikasi berbayar", "Peak CCU tertinggi"],
        [len(df), *kategori, df["peak_ccu"].max()]):
    kolom.metric(label, angka(nilai))

st.divider()


# ================================================================ 2. CARI & FILTER

st.subheader("Cari & filter game")
st.write("Gabungkan filter di bawah untuk menemukan game yang cocok. "
         "Semua hasil langsung terhubung ke halaman Steam-nya.")

k1, k2, k3 = st.columns(3)
cari = k1.text_input("Cari nama game", placeholder="mis. dota, stardew...")
kate = k2.selectbox("Kategori harga", ["Semua", "Harga 0", "Berbayar"])
genre = k3.selectbox("Genre", ["Semua"] + GENRE_LIST)

k4, k5, k6 = st.columns(3)
plats = k4.multiselect("Platform", ["Windows", "Mac", "Linux"])
min_rating = k5.slider("Rating positif minimum (%)", 0, 100, 0)
min_ulasan = k6.selectbox("Minimal jumlah ulasan", [0, 100, 1000, 10000, 100000])

k7, k8 = st.columns(2)
budget = k7.slider("Harga maksimum (satuan dataset, 0 = gratis)", 0.0, 70.0, 70.0, 0.5)
urut = k8.selectbox("Urutkan berdasarkan", [
    "Peak CCU (tertinggi)", "Estimasi pemilik (terbanyak)",
    "Rating positif (tertinggi)", "Jumlah ulasan (terbanyak)",
    "Tahun rilis (terbaru)", "Harga (termurah)"])

# ---- terapkan filter
hasil = df.copy()
if cari.strip():
    hasil = hasil[hasil["name"].str.contains(cari.strip(), case=False, na=False)]
if kate != "Semua":
    hasil = hasil[hasil["price_status"] == kate]
if genre != "Semua":
    hasil = hasil[hasil["genres_text"].fillna("").str.contains(genre, case=False, regex=False)]
for p in plats:
    hasil = hasil[hasil[p.lower()]]
if min_rating > 0:
    hasil = hasil[hasil["pct_pos_total"] >= min_rating]
if min_ulasan > 0:
    hasil = hasil[hasil["num_reviews_total"] >= min_ulasan]
hasil = hasil[hasil["price"] <= budget]

urutan = {
    "Peak CCU (tertinggi)": ("peak_ccu", False),
    "Estimasi pemilik (terbanyak)": ("owners_midpoint", False),
    "Rating positif (tertinggi)": ("pct_pos_total", False),
    "Jumlah ulasan (terbanyak)": ("num_reviews_total", False),
    "Tahun rilis (terbaru)": ("release_year", False),
    "Harga (termurah)": ("price", True),
}
kolom_urut, naik = urutan[urut]
hasil = hasil.sort_values(kolom_urut, ascending=naik)

st.write(f"**{angka(len(hasil))} game** ditemukan dari {angka(len(df))} aplikasi.")

# ================================================================ 3. KATALOG

st.subheader("Hasil pencarian")
TAMPIL = ["name", "price", "pct_pos_total", "num_reviews_total", "peak_ccu",
          "owners_midpoint", "release_year", "steam_url"]
RENAM = {
    "name": "Nama", "price": "Harga", "pct_pos_total": "Rating positif (%)",
    "num_reviews_total": "Jumlah ulasan", "peak_ccu": "Peak CCU",
    "owners_midpoint": "Estimasi pemilik", "release_year": "Tahun", "steam_url": "Steam",
}
if len(hasil) == 0:
    st.info("Tidak ada game yang cocok dengan filter ini. Coba longgarkan rating minimum, "
            "budget harga, atau pilih 'Semua' di kategori/genre.")
else:
    katalog = hasil.head(100)[TAMPIL].rename(columns=RENAM).copy()
    katalog["Steam"] = katalog["Steam"].apply(
        lambda u: f"[buka]({u})" if isinstance(u, str) else "")
    st.dataframe(katalog, use_container_width=True, hide_index=True, height=420)
    st.caption("Menampilkan 100 hasil teratas sesuai urutan yang dipilih. Klik 'buka' untuk halaman Steam.")


# ================================================================ 4. BANDINGKAN

st.divider()
st.subheader("Bandingkan game")
st.write("Pilih 2-4 game dari daftar di atas untuk membandingkan secara berdampingan.")

pilihan = st.multiselect(
    "Pilih game",
    hasil.head(50)["name"].tolist(),
    max_selections=4)

if len(pilihan) >= 2:
    banding = hasil[hasil["name"].isin(pilihan)].copy()
    metrik = ["Peak CCU", "Estimasi pemilik", "Rating positif (%)",
              "Jumlah ulasan", "Harga", "Tahun"]

    b = banding.rename(columns={v: k for k, v in RENAM.items()})
    chart = px.bar(b, x="name", y=["peak_ccu", "owners_midpoint"],
                   barmode="group", color_discrete_sequence=SERI_WARNA,
                   labels={"name": "Game", "value": "Nilai",
                           "variable": "Metrik", "peak_ccu": "Peak CCU",
                           "owners_midpoint": "Estimasi pemilik"})
    tampilkan(chart)

    ringkas = b[["name", "price", "pct_pos_total", "num_reviews_total",
                 "peak_ccu", "owners_midpoint", "release_year"]].rename(columns=RENAM)
    st.dataframe(ringkas, use_container_width=True, hide_index=True)
    st.caption("Peak CCU = puncak pemain serentak. Estimasi pemilik = titik tengah rentang pemilik.")
else:
    st.info("Pilih minimal 2 game untuk membandingkan.")


# ================================================================ 5. GRAFIK ANALISIS

st.divider()
st.subheader("Analisis dataset")

g1, g2 = st.columns(2)
with g1:
    st.markdown("**10 game dengan Peak CCU tertinggi**")
    top = df.nlargest(10, "peak_ccu")
    fig = px.bar(top, x="peak_ccu", y="name", orientation="h",
                 labels={"name": "Aplikasi", "peak_ccu": "Peak CCU"})
    fig.update_yaxes(autorange="reversed", type="category", automargin=True)
    tampilkan(fig)

with g2:
    st.markdown("**Konsensus ulasan (semua aplikasi)**")
    kons = df["label_rating"].value_counts()
    fig = px.bar(x=kons.values, y=kons.index, orientation="h",
                 color=kons.index, color_discrete_map=WARNA_RATING,
                 labels={"x": "Jumlah aplikasi", "y": "Konsensus"})
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(showlegend=False)
    tampilkan(fig)
    st.caption("Label mengikuti ambang persentase ulasan positif ala Steam.")

g3, g4 = st.columns(2)
with g3:
    st.markdown("**Kategori harga**")
    fig = px.pie(names=kategori.index, values=kategori.values, hole=0.55,
                 color_discrete_sequence=[PRIMER, AKSEN])
    fig.update_traces(textinfo="label+percent",
                      hovertemplate="%{label}: %{value:,d} aplikasi<extra></extra>")
    fig.update_layout(showlegend=False)
    tampilkan(fig)

with g4:
    st.markdown("**Distribusi harga berbayar**")
    harga = df.loc[df["price_status"].eq("Berbayar"), "price"]
    batas = harga.quantile(0.99)
    fig = px.histogram(x=harga[harga.le(batas)], nbins=40, labels={"x": "Harga"})
    fig.update_yaxes(title="Jumlah aplikasi")
    tampilkan(fig)
    st.caption(f"Grafik dibatasi sampai persentil ke-99 (harga {batas:.2f}). "
               "Satuan mata uang belum terverifikasi.")

st.markdown("**Distribusi rilis per tahun**")
per_tahun = df["release_year"].value_counts().sort_index()
per_tahun = per_tahun[per_tahun.index >= 2005]
fig = px.area(x=per_tahun.index, y=per_tahun.values,
              labels={"x": "Tahun rilis", "y": "Jumlah aplikasi"})
tampilkan(fig)
st.caption("Satu aplikasi dihitung dalam lebih dari satu genre bila relevan. "
           "Perbandingan antar-metrik tidak menyatakan sebab-akibat.")

st.divider()
st.caption("Data: [Steam Games Dataset (Kaggle)](https://www.kaggle.com/datasets/artermiloff/steam-games-dataset)"
           f" - snapshot Maret 2025 - {angka(len(df))} baris. "
           "Harga 0 pada snapshot belum tentu gratis permanen. Peak CCU nol bukan bukti aplikasi tak pernah dimainkan.")
