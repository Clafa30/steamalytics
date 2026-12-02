import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from data_loader import load_data


TITLE = "Steamalytics — Eksplorasi & Info Game Steam"
st.set_page_config(page_title=TITLE, page_icon="🎮", layout="wide")

# ---- Palet ala Steam Store Modern (dari catatan) ----
BIRU = "#66c0f4"        # aksen utama (electric blue)
HIJAU = "#a4d007"       # gratis / diskon / positif
EMAS = "#e5a93b"        # mixed / peringatan
MERAH = "#d9534f"       # negatif
MUTED = "#8f98a0"
TEKS = "#c7d5e0"
PUTIH = "#ffffff"
GARIS = "#2a475e"
LATAR_KARTU = "#171d25"

# ---- CSS ala Steam (dari catatan redesign) ----
st.markdown(f"""
<style>
  .stApp {{
    background: radial-gradient(circle at top right, #1b2838 0%, #0b121e 45%, #080d16 100%);
    color: {TEKS};
  }}
  .block-container {{ padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1320px; }}
  h1, h2, h3 {{ color: {PUTIH}; font-weight: 800; letter-spacing: -0.02em; }}
  [data-testid="stMetric"] {{
    background: linear-gradient(180deg, {LATAR_KARTU} 0%, #12171e 100%);
    border: 1px solid {GARIS}; border-top: 3px solid {BIRU};
    border-radius: 12px; padding: 18px 20px;
  }}
  [data-testid="stMetricLabel"] {{ color: {MUTED}; text-transform: uppercase; letter-spacing: .8px; font-weight: 600; }}
  [data-testid="stMetricValue"] {{ color: {PUTIH}; font-weight: 800; }}
  div[data-testid="stDataFrame"], div[data-testid="stDataEditor"] {{
    border: 1px solid {GARIS}; border-radius: 12px; overflow: hidden;
  }}
  a {{ color: {BIRU}; }} a:hover {{ color: {HIJAU}; }}
  .stCaption, [data-testid="stCaptionContainer"] {{ color: {MUTED}; }}
  :focus-visible {{ outline: 2px solid {BIRU} !important; outline-offset: 2px; }}
  button[kind="primary"] {{ min-height: 44px; }}
  hr {{ border-color: {GARIS}; }}
  /* satu halaman: sembunyikan navigasi halaman lama di sidebar, filter tetap tampil */
  [data-testid="stSidebarNav"] {{ display: none; }}
  .badge {{ display:inline-block; padding:3px 10px; border-radius:6px; font-weight:700; font-size:.85rem; }}
  .badge-gratis {{ background:#4c6b22; color:{HIJAU}; }}
  .badge-bayar {{ background:{GARIS}; color:{BIRU}; }}
  .gem {{ background:#16202d; border-left:4px solid {HIJAU}; padding:12px 16px; border-radius:8px; margin-bottom:10px; }}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------- util

def ribuan(v):
    """Format angka dengan pemisah ribuan titik (bacaan Indonesia)."""
    return f"{int(round(v)):,}".replace(",", ".")


def ringkas(v):
    """Angka besar jadi ringkas ramah baca: 8,6 jt / 1,2 rb."""
    v = float(v)
    if v >= 1_000_000:
        return f"{v/1_000_000:.1f} jt".replace(".", ",")
    if v >= 1_000:
        return f"{v/1_000:.0f} rb"
    return ribuan(v)


def label_rating(pct):
    """Label konsensus ulasan ala Steam + warna."""
    if pd.isna(pct):
        return "Tanpa ulasan", MUTED
    if pct >= 95:
        return "Overwhelmingly Positive", "#4ade80"
    if pct >= 85:
        return "Very Positive", BIRU
    if pct >= 75:
        return "Mostly Positive", "#5c9dd6"
    if pct >= 60:
        return "Mixed", EMAS
    return "Negative", MERAH


def harga_teks(p):
    """Harga 0 -> 'Gratis', selain itu tampil $."""
    return "Gratis" if p == 0 else f"${p:,.2f}"


def tampilkan(fig):
    fig.update_layout(
        margin=dict(t=12, b=12), separators=",.",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEKS), colorway=[BIRU, HIJAU, EMAS, MERAH],
    )
    fig.update_xaxes(gridcolor=GARIS)
    fig.update_yaxes(gridcolor=GARIS)
    st.plotly_chart(fig, config={"displayModeBar": False}, width="stretch")


GENRE_LIST = ["Action", "Adventure", "RPG", "Strategy", "Simulation",
              "Sports", "Racing", "Puzzle", "Shooter", "Horror",
              "Indie", "Casual", "Free To Play", "Massively Multiplayer"]


# ---------------------------------------------------------------- data

@st.cache_data(show_spinner=False)
def siapkan_data():
    df = load_data()
    df = df.copy()
    df["genre_utama"] = df["genres_text"].fillna("").str.split(" | ", regex=False).str[0]
    # Cover header dari CDN Steam (catatan B5)
    df["cover"] = df["appid"].apply(
        lambda x: f"https://cdn.akamai.steamstatic.com/steam/apps/{x}/header.jpg")
    # Pemilik masuk akal? (catatan A2) — kalau lebih kecil dari Peak CCU, anggap tak tersedia
    df["pemilik_ok"] = df["owners_midpoint"] >= df["peak_ccu"]
    return df


df = siapkan_data()


# ================================================================ HEADER

st.markdown(f"""
<div style="background:linear-gradient(135deg, rgba(27,40,56,.9) 0%, rgba(42,71,94,.6) 100%);
            border:1px solid {GARIS}; border-radius:14px; padding:24px 28px; margin-bottom:16px;">
  <h1 style="margin:0; font-size:2.1rem; color:{PUTIH};">🎮 Steam<span style="color:{BIRU};">alytics</span></h1>
  <p style="color:{MUTED}; margin:6px 0 0;">Temukan game Steam terbaik, cek keramaian pemain aktif,
     dan bandingkan sebelum membeli.</p>
</div>
""", unsafe_allow_html=True)


# ================================================================ SIDEBAR FILTER

with st.sidebar:
    st.markdown("### 🎛️ Filter Pencarian Game")
    st.caption("Sesuaikan kriteria game yang ingin kamu cari.")

    cari = st.text_input("Cari judul game", placeholder="Contoh: Stardew, Dota, Rust...")

    kate = st.radio("Model Harga", ["Semua Game", "Gratis (Free-to-Play)", "Berbayar"])

    # catatan A5: batas harga dari data + opsi tanpa batas
    harga_maks_data = float(df["price"].max())
    tanpa_batas = st.checkbox("Tanpa batas harga", value=True)
    if not tanpa_batas:
        max_price = st.slider("Batas Harga Maksimum", 0.0,
                              float(np.ceil(harga_maks_data / 10) * 10), 60.0, 5.0,
                              format="$%.0f")
    else:
        max_price = harga_maks_data + 1

    # catatan A4/C4: preset rating, default "Semua"
    rating_preset = st.selectbox("Kualitas Ulasan Pemain", [
        "Semua Rating (0%+)", "Mixed ke atas (60%+)",
        "Mostly Positive ke atas (75%+)", "Very Positive ke atas (85%+)",
        "Overwhelmingly Positive (95%+)"])
    min_rating = {"Semua Rating (0%+)": 0, "Mixed ke atas (60%+)": 60,
                  "Mostly Positive ke atas (75%+)": 75,
                  "Very Positive ke atas (85%+)": 85,
                  "Overwhelmingly Positive (95%+)": 95}[rating_preset]

    # catatan C4: default minimal ulasan masuk akal
    min_ulasan = st.selectbox("Minimal Jumlah Ulasan", [0, 50, 100, 1000, 10000], index=1)

    genre = st.selectbox("Genre", ["Semua"] + GENRE_LIST)

    plats = st.multiselect("Sistem Operasi", ["Windows", "Mac", "Linux"],
                           placeholder="Semua platform")  # catatan C2

    st.divider()
    urut = st.selectbox("Urutkan Berdasarkan", [
        "Paling ramai dimainkan", "Rating positif tertinggi",
        "Ulasan terbanyak", "Paling baru rilis", "Termurah", "Terbanyak dimiliki"])
    show_idr = st.toggle("Tampilkan estimasi Rupiah (1 USD ≈ Rp16.000)", value=False)

    if st.button("🔄 Reset Filter", use_container_width=True):  # catatan C3
        st.rerun()


# ---- terapkan filter
hasil = df.copy()
if cari.strip():
    hasil = hasil[hasil["name"].str.contains(cari.strip(), case=False, na=False)]
if kate == "Gratis (Free-to-Play)":
    hasil = hasil[hasil["price"] == 0]
elif kate == "Berbayar":
    hasil = hasil[hasil["price"] > 0]
if genre != "Semua":
    hasil = hasil[hasil["genres_text"].fillna("").str.contains(genre, case=False, regex=False)]
for p in plats:
    hasil = hasil[hasil[p.lower()]]
hasil = hasil[hasil["pct_pos_total"] >= min_rating]
hasil = hasil[hasil["num_reviews_total"] >= min_ulasan]
hasil = hasil[hasil["price"] <= max_price]

URUT = {
    "Paling ramai dimainkan": ("peak_ccu", False),
    "Rating positif tertinggi": ("pct_pos_total", False),
    "Ulasan terbanyak": ("num_reviews_total", False),
    "Paling baru rilis": ("release_year", False),
    "Termurah": ("price", True),
    "Terbanyak dimiliki": ("owners_midpoint", False),
}
kolom, naik = URUT[urut]
hasil = hasil.sort_values(kolom, ascending=naik)


# ================================================================ KPI

col1, col2, col3, col4 = st.columns(4)
top_game = hasil.iloc[0] if not hasil.empty else None
with col1:
    st.metric("Game Ditemukan", ribuan(len(hasil)), "sesuai filter aktif")
with col2:
    st.metric("Gratis (Free-to-Play)", ribuan((hasil["price"] == 0).sum()), "langsung main")
with col3:
    st.metric("Game Berbayar", ribuan((hasil["price"] > 0).sum()), "mulai dari $0.99")
with col4:
    st.metric("Rekor Pemain Aktif",
              ringkas(hasil["peak_ccu"].max()),
              top_game["name"][:22] if top_game is not None else "-")

st.caption("💡 Rekor Pemain Aktif = jumlah pemain online bersamaan tertinggi yang pernah tercatat, bukan total pemilik.")


# ================================================================ TABS

tab_explore, tab_compare, tab_stats = st.tabs([
    "🕹️ Eksplorasi Katalog", "⚖️ Bandingkan Game", "📊 Tren & Rekomendasi"])


# ---------------------------------------------------------------- TAB 1: KATALOG

with tab_explore:
    if hasil.empty:
        st.warning("Tidak ada game yang cocok. Coba longgarkan batas harga, rating, "
                   "atau ubah genre di panel kiri.")
    else:
        st.caption(f"Menampilkan 100 teratas dari {ribuan(len(hasil))} game. "
                   "Centang **Bandingkan** untuk memilih game ke tab sebelah.")

        # catatan A8: harga -> "Gratis"; A2: sembunyikan pemilik tak masuk akal
        kat = hasil.head(100).copy()
        kat["Harga"] = kat["price"].apply(
            lambda x: "Gratis" if x == 0 else
            (f"${x:,.2f} (Rp{int(x*16000):,})".replace(",", ".") if show_idr else f"${x:,.2f}"))
        lab = kat["pct_pos_total"].apply(lambda p: label_rating(p)[0])
        kat["Rating"] = kat["pct_pos_total"].fillna(0).astype(int).astype(str) + "% — " + lab
        kat["Pemilik"] = np.where(kat["pemilik_ok"],
                                  kat["owners_midpoint"].apply(ringkas), "-")
        kat["Pilih"] = False

        edit = st.data_editor(
            kat[["name", "cover", "Harga", "Rating", "num_reviews_total",
                 "peak_ccu", "Pemilik", "release_year", "genre_utama", "steam_url", "Pilih"]]
            .rename(columns={"name": "Judul", "cover": "Cover", "num_reviews_total": "Ulasan",
                             "peak_ccu": "Rekor Pemain", "release_year": "Rilis",
                             "genre_utama": "Genre", "steam_url": "Toko Steam"}),
            column_config={
                "Judul": st.column_config.TextColumn("Judul", width="large"),
                "Cover": st.column_config.ImageColumn("Cover", width="medium"),
                "Harga": st.column_config.TextColumn("Harga", width="small"),
                "Rating": st.column_config.TextColumn("Rating Ulasan", width="medium"),
                "Ulasan": st.column_config.NumberColumn("Total Ulasan", format="localized"),
                "Rekor Pemain": st.column_config.NumberColumn("Rekor Pemain", format="localized"),
                "Pemilik": st.column_config.TextColumn("Perkiraan Pemilik", width="small"),
                "Rilis": st.column_config.NumberColumn("Rilis", format="%d", width="small"),
                "Genre": st.column_config.TextColumn("Genre", width="medium"),
                "Toko Steam": st.column_config.LinkColumn(
                    "Toko Steam", display_text="Buka di Steam ↗", width="small"),
                "Pilih": st.column_config.CheckboxColumn("Bandingkan", default=False, width="small"),
            },
            hide_index=True, use_container_width=True, height=520,
            disabled=["Judul", "Cover", "Harga", "Rating", "Ulasan", "Rekor Pemain",
                      "Pemilik", "Rilis", "Genre", "Toko Steam"],
        )
        # simpan pilihan ke session biar tab bandingkan bisa pakai
        st.session_state["pilihan"] = edit[edit["Pilih"]]["Judul"].tolist()


# ---------------------------------------------------------------- TAB 2: BANDINGKAN

with tab_compare:
    st.subheader("⚖️ Bandingkan Game Head-to-Head")
    st.caption("Pilih 2–4 game untuk melihat mana yang lebih unggul di harga, rating, dan keramaian.")

    pilihan_sebelumnya = st.session_state.get("pilihan", [])
    default = pilihan_sebelumnya if len(pilihan_sebelumnya) >= 2 else \
        ["Counter-Strike 2", "Dota 2"]  # catatan D2: contoh bawaan
    compare_list = st.multiselect(
        "Pilih game (maksimal 4)", options=df["name"].tolist(),
        default=[g for g in default if g in set(df["name"])][:4],
        max_selections=4, placeholder="Ketik atau pilih judul game...")

    if len(compare_list) < 2:
        st.info("Pilih minimal **2 game** untuk mulai membandingkan.")
    else:
        b = df[df["name"].isin(compare_list)].copy()
        best_rating = b["pct_pos_total"].max()
        best_ccu = b["peak_ccu"].max()
        best_harga = b.loc[b["price"] > 0, "price"].min() if (b["price"] > 0).any() else None
        cols = st.columns(len(b))
        for c, (_, row) in zip(cols, b.iterrows()):
            lab, warna = label_rating(row["pct_pos_total"])
            crown_r = "🏆 " if row["pct_pos_total"] == best_rating else ""
            crown_c = "🔥 " if row["peak_ccu"] == best_ccu else ""
            crown_h = "💰 " if best_harga is not None and row["price"] == best_harga and row["price"] > 0 else ""
            badge = ('<span class="badge badge-gratis">GRATIS</span>' if row["price"] == 0
                     else f'<span class="badge badge-bayar">${row["price"]:.2f}</span>')
            pemilik = ringkas(row["owners_midpoint"]) if row["pemilik_ok"] else "Belum tersedia"
            c.markdown(f"""
            <div style="background:#16202d;border:1px solid {GARIS};border-radius:12px;padding:16px;text-align:center;height:100%;">
              <img src="{row['cover']}" alt="{row['name']}" style="width:100%;border-radius:8px;margin-bottom:12px;">
              <h4 style="color:{PUTIH};margin:0 0 8px;">{row['name']}</h4>
              <div style="margin-bottom:12px;">{badge}</div>
              <p style="margin:6px 0;font-size:.9rem;"><b>Rating:</b> {crown_r}<span style="color:{warna};">{row['pct_pos_total']:.0f}% {lab}</span></p>
              <p style="margin:6px 0;font-size:.9rem;"><b>Rekor Pemain:</b> {crown_c}{ribuan(row['peak_ccu'])}</p>
              <p style="margin:6px 0;font-size:.9rem;"><b>Perkiraan Pemilik:</b> {crown_h}{pemilik}</p>
              <p style="margin:6px 0;font-size:.85rem;color:{MUTED};">Rilis {int(row['release_year'])} • {row['genre_utama']}</p>
            </div>
            """, unsafe_allow_html=True)
            c.link_button("Buka di Steam ↗", row["steam_url"], use_container_width=True)


# ---------------------------------------------------------------- TAB 3: TREN & REKOMENDASI

with tab_stats:
    # catatan F2: hidden gems
    st.markdown("#### 💎 Hidden Gems — rating tinggi, belum terlalu terkenal")
    gems = hasil[(hasil["pct_pos_total"] >= 90) & (hasil["price"] <= 15) &
                 (hasil["num_reviews_total"].between(500, 10000))].head(6)
    if gems.empty:
        st.info("Belum ada game yang masuk kategori ini dengan filter aktif.")
    else:
        for _, g in gems.iterrows():
            lab, warna = label_rating(g["pct_pos_total"])
            st.markdown(f"""
            <div class="gem">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <b style="color:{PUTIH};font-size:1.05rem;">{g['name']}</b>
                <span class="badge {'badge-gratis' if g['price']==0 else 'badge-bayar'}">{harga_teks(g['price'])}</span>
              </div>
              <div style="color:{MUTED};font-size:.85rem;margin-top:4px;">
                ⭐ {g['pct_pos_total']:.0f}% — {lab} ({ribuan(g['num_reviews_total'])} ulasan) • {g['genre_utama']}
              </div>
            </div>
            """, unsafe_allow_html=True)

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        # catatan E2: Top 10 rekor pemain
        st.markdown("#### 🔥 10 Game Paling Ramai Dimainkan")
        top = df.nlargest(10, "peak_ccu").sort_values("peak_ccu")
        fig = px.bar(top, x="peak_ccu", y="name", orientation="h",
                     color="peak_ccu", color_continuous_scale=["#2a475e", BIRU],
                     text_auto=".2s", labels={"name": "", "peak_ccu": "Rekor Pemain Aktif"})
        fig.update_layout(coloraxis_showscale=False)
        tampilkan(fig)
    with c2:
        # catatan E3: konsensus urut sentimen, pisahkan tanpa ulasan
        st.markdown("#### 🗳️ Konsensus Ulasan Pemain")
        urutan_sentimen = ["Overwhelmingly Positive", "Very Positive", "Mostly Positive",
                           "Mixed", "Negative"]
        kons = df["pct_pos_total"].apply(lambda p: label_rating(p)[0])
        tanpa = (kons == "Tanpa ulasan").sum()
        nilai = kons.value_counts().reindex(urutan_sentimen).fillna(0)
        fig = px.bar(x=nilai.values, y=nilai.index, orientation="h",
                     color=nilai.index, color_discrete_map={
                         "Overwhelmingly Positive": "#4ade80", "Very Positive": BIRU,
                         "Mostly Positive": "#5c9dd6", "Mixed": EMAS, "Negative": MERAH},
                     labels={"x": "Jumlah game", "y": ""})
        fig.update_layout(showlegend=False)
        tampilkan(fig)
        st.caption(f"{ribuan(tanpa)} game lain belum memiliki ulasan (tidak ditampilkan). "
                   "Steam punya 9 tingkat; di sini diringkas jadi 5.")

    # catatan E1: distribusi rilis per tahun + tanda data parsial
    st.markdown("#### 📅 Kapan game paling banyak rilis?")
    tahun_maks = int(df["release_year"].max())
    per_tahun = df["release_year"].value_counts().sort_index()
    per_tahun = per_tahun[per_tahun.index >= 2010]
    fig = px.area(x=per_tahun.index, y=per_tahun.values,
                  labels={"x": "Tahun rilis", "y": "Jumlah game"})
    tampilkan(fig)
    st.caption(f"Tahun {tahun_maks} masih berjalan / snapshot belum lengkap, "
               f"jadi jumlahnya turun tajam — bukan berarti industri anjlok. "
               f"Snapshot data: Maret 2025.")

    # catatan E5: harga per kelompok
    st.markdown("#### 💵 Berapa biasanya harga game berbayar?")
    bayar = df[df["price"] > 0].copy()
    batas_bin = [0, 5, 10, 20, 30, 40, 60, np.inf]
    label_bin = ["< $5", "$5–10", "$10–20", "$20–30", "$30–40", "$40–60", "$60+"]
    bayar["kelompok"] = pd.cut(bayar["price"], bins=batas_bin, labels=label_bin, right=False)
    kel = bayar["kelompok"].value_counts().reindex(label_bin).fillna(0)
    fig = px.bar(x=kel.index, y=kel.values, labels={"x": "Kisaran harga", "y": "Jumlah game"})
    tampilkan(fig)
    st.caption(f"Semua harga dalam USD. Game di atas ${harga_maks_data:.0f} tetap ada di dataset.")


st.divider()
st.caption(f"🎮 Steamalytics · Data: [Steam Games Dataset (Kaggle)](https://www.kaggle.com/datasets/artermiloff/steam-games-dataset)"
           f" · {ribuan(len(df))} game · snapshot Maret 2025 · harga 0 berarti gratis pada snapshot, "
           "bukan selalu gratis permanen.")
