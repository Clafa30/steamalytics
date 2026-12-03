import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from data_loader import load_data


TITLE = "Steamalytics — Eksplorasi & Info Game Steam"
st.set_page_config(page_title=TITLE, page_icon="🧱", layout="wide")

# ---- Palet BLOCKY ala balok susun (LEGO-like) dari referensi style-blocky ----
# Warna primer cerah + latar putih. 1 warna primer + aksen + netral.
MERAH = "#D01012"
BIRU = "#0D69AB"
KUNING = "#F5C518"
HIJAU = "#00852B"
ORANYE = "#F57C20"
UNGUP = "#5C2D91"
DARK = "#1B1B1B"        # outline balok
LATAR = "#F4F5F7"       # latar putih keabuan
KARTU = "#FFFFFF"
MUTED = "#6B6B6B"

PALET_BRICK = [MERAH, BIRU, KUNING, HIJAU, ORANYE, UNGUP]

# ---- CSS BLOCKY: balok 3D, studs, tombol chunky, karakter blocky ----
# PAKAI st.html (BUKAN st.markdown): markdown-it di Streamlit 1.68 nge-strip
# tag <style>, bikin CSS bocor jadi teks di layar. st.html nyuntik raw HTML
# apa adanya, jadi <style> tetap utuh & style balok ke-apply beneran.
st.html(f"""
<link href="https://fonts.googleapis.com/css2?family=Bungee&family=Fredoka:wght@600;700&display=swap" rel="stylesheet">
<style>
  .stApp {{
    background: {LATAR};
    /* pola grid balok halus di latar */
    background-image:
      linear-gradient(rgba(27,27,27,.035) 1px, transparent 1px),
      linear-gradient(90deg, rgba(27,27,27,.035) 1px, transparent 1px);
    background-size: 28px 28px;
    color: {DARK};
  }}
  .block-container {{ padding-top: 1.2rem; padding-bottom: 3rem; max-width: 1320px; }}

  /* Judul super blocky */
  h1, h2, h3 {{ font-family: 'Bungee', 'Fredoka', system-ui, sans-serif; color: {DARK};
                letter-spacing: .5px; text-transform: uppercase; }}
  h1 {{ -webkit-text-stroke: 0; }}
  .markdown-text-container, p, label, .stCaption {{ font-family: 'Fredoka', system-ui, sans-serif; }}

  /* ===== BALOK (kartu 3D) ===== */
  .brick {{
    position: relative;
    background: {KARTU};
    border: 3px solid {DARK};
    border-radius: 8px;
    box-shadow: 7px 7px 0 rgba(27,27,27,.16);   /* bayangan balok = kesan 3D */
    padding: 16px 18px 14px;
    margin-top: 18px;
    overflow: visible;
  }}
  /* studs di atas balok */
  .studs {{ position:absolute; top:-13px; left:16px; display:flex; gap:7px; }}
  .stud {{ width:16px; height:16px; border-radius:50%;
          background: var(--c); border:3px solid {DARK};
          box-shadow: inset -2px -2px 0 rgba(0,0,0,.22), inset 2px 2px 0 rgba(255,255,255,.45); }}
  .brick-band {{ position:absolute; top:0; left:0; right:0; height:8px;
                background: var(--c); border-bottom:3px solid {DARK};
                border-radius: 5px 5px 0 0; }}
  .brick-label {{ font-family:'Fredoka',sans-serif; font-weight:700; color:{MUTED};
                 text-transform:uppercase; letter-spacing:.6px; font-size:.78rem; margin-top:6px; }}
  .brick-value {{ font-family:'Bungee',sans-serif; font-size:1.9rem; line-height:1.1; color:{DARK}; }}
  .brick-sub {{ font-family:'Fredoka',sans-serif; font-size:.82rem; color:{MUTED}; margin-top:4px; }}

  /* ===== HERO ===== */
  .hero {{
    border:4px solid #1B1B1B; border-radius:20px; background:linear-gradient(135deg,#FFFFFF 0%,#EDF0F4 100%);
    box-shadow:9px 9px 0 rgba(27,27,27,.16);
    padding:26px 26px 24px; margin:56px 0 10px; display:flex; flex-direction:column; align-items:center; text-align:center; gap:10px;
  }}
  .hero img {{ width:340px; height:auto; max-width:100%; object-fit:contain; }}
  .hero p {{ margin:0; color:{MUTED}; font-size:1rem; max-width:640px; }}

  /* ===== TOMBOL chunky (tekan turun) ===== */
  .stButton > button {{
    font-family:'Fredoka',sans-serif; font-weight:700; text-transform:uppercase;
    border:3px solid {DARK} !important; border-radius:8px !important;
    background:{KUNING} !important; color:{DARK} !important;
    box-shadow: 0 5px 0 {DARK} !important;
    transition: transform .05s ease, box-shadow .05s ease;
    min-height:44px;
  }}
  .stButton > button:hover {{ background:{ORANYE} !important; }}
  .stButton > button:active {{ transform: translateY(5px); box-shadow: 0 0 0 {DARK} !important; }}
  .stButton > button:focus-visible {{ outline:3px solid {BIRU}; outline-offset:3px; }}

  /* ===== TAB ===== */
  .stTabs [data-baseweb="tab-list"] {{ gap:6px; border:none; }}
  /* Bug 2.3: sembunyikan garis bawah merah bawaan Streamlit yang bentrok dgn border balok */
  .stTabs [data-baseweb="tab-highlight"] {{ display:none !important; }}
  .stTabs [data-baseweb="tab"] {{
    font-family:'Fredoka',sans-serif; font-weight:700; text-transform:uppercase;
    border:3px solid {DARK}; border-radius:8px; background:{KARTU}; color:{DARK};
    box-shadow: 0 4px 0 {DARK}; margin-right:4px;
  }}
  .stTabs [aria-selected="true"] {{ background:{BIRU} !important; color:#fff !important;
                                   transform: translateY(4px); box-shadow:0 0 0 {DARK}; }}

  /* ===== TABEL ===== */
  div[data-testid="stDataFrame"], div[data-testid="stDataEditor"] {{
    border:3px solid {DARK}; border-radius:10px; overflow:hidden;
    box-shadow: 7px 7px 0 rgba(27,27,27,.16);
  }}
  a {{ color:{BIRU}; font-weight:600; }}
  .stCaption, [data-testid="stCaptionContainer"] {{ color:{MUTED}; }}
  /* Bug #2 (dark-mode): paksa teks widget gelap — tema native Streamlit bisa balik
     putih di atas putih kalau OS/browser user Dark Mode, walau config.toml = light */
  .stApp, .stApp p, .stApp span, .stApp label, .stApp small,
  [data-testid="stSidebar"] p, [data-testid="stSidebar"] span,
  [data-testid="stSidebar"] label, [data-testid="stWidgetLabel"] p,
  [data-testid="stCaptionContainer"] p, .stRadio label div p,
  .stCheckbox label div p, .stSelectbox label, .stTextInput label
  {{ color:{DARK} !important; }}
  /* WARNA INLINE WAJIB MENANG: tanpa ini, .stCaption abu-abu menimpa
     teks berwarna (rating/badge) di dalam container caption -> jadi kabur. */
  .stCaption span, [data-testid="stCaptionContainer"] span {{ color: inherit; }}
  .stCaption b, [data-testid="stCaptionContainer"] b {{ color: inherit; }}
  :focus-visible {{ outline:3px solid {BIRU}; outline-offset:3px; }}
  hr {{ border-color: rgba(27,27,27,.15); }}
  [data-testid="stSidebar"] {{ background:{KARTU}; border-right:3px solid {DARK}; }}
  [data-testid="stSidebarNav"] {{ display:none; }}

  /* badge balok */
  .badge {{ display:inline-block; padding:3px 10px; border-radius:6px; font-weight:700;
           font-family:'Fredoka',sans-serif; border:2px solid {DARK}; }}
  .badge-gratis {{ background:{HIJAU}; color:#fff; }}
  .badge-bayar {{ background:{KUNING}; color:{DARK}; }}
  /* kartu hidden gem */
  .gem {{ background:{KARTU}; border:3px solid {DARK}; border-left:10px solid {HIJAU};
         border-radius:8px; padding:12px 16px; margin-bottom:10px;
         box-shadow:5px 5px 0 rgba(27,27,27,.14); }}
  /* kartu bandingkan */
  .compare {{ background:{KARTU}; border:3px solid {DARK}; border-radius:12px; padding:16px;
             text-align:center; height:100%; box-shadow:7px 7px 0 rgba(27,27,27,.16); }}
  .compare img {{ width:100%; border-radius:6px; border:2px solid {DARK}; margin-bottom:10px; }}
</style>
""")


# ---------------------------------------------------------------- komponen blocky

def karakter_blocky(warna=KUNING, ukuran=78):
    """Karakter blocky (kepala minifig) sebagai SVG — item/objek blocky."""
    return f"""
    <svg viewBox="0 0 100 100" width="{ukuran}" height="{ukuran}" aria-hidden="true">
      <rect x="40" y="6" width="20" height="16" rx="3" fill="{warna}" stroke="{DARK}" stroke-width="4"/>
      <rect x="14" y="20" width="72" height="66" rx="7" fill="{warna}" stroke="{DARK}" stroke-width="4"/>
      <rect x="31" y="43" width="10" height="13" fill="{DARK}"/>
      <rect x="59" y="43" width="10" height="13" fill="{DARK}"/>
      <path d="M34 67 q16 13 32 0" stroke="{DARK}" stroke-width="4" fill="none" stroke-linecap="round"/>
    </svg>"""


def balok(label, nilai, sub, warna):
    """Kartu KPI berbentuk balok 3D dengan studs."""
    studs = "".join(f'<span class="stud"></span>' for _ in range(3))
    return f"""
    <div class="brick" style="--c:{warna};">
      <div class="brick-band"></div>
      <div class="studs">{studs}</div>
      <div class="brick-label">{label}</div>
      <div class="brick-value">{nilai}</div>
      <div class="brick-sub">{sub}</div>
    </div>"""


# ---------------------------------------------------------------- util

def ribuan(v):
    return f"{int(round(v)):,}".replace(",", ".")


def ringkas(v):
    v = float(v)
    if v >= 1_000_000:
        return f"{v/1_000_000:.1f} jt".replace(".", ",")
    if v >= 1_000:
        return f"{v/1_000:.0f} rb"
    return ribuan(v)


def label_rating(pct):
    if pd.isna(pct):
        return "Tanpa ulasan", MUTED
    if pct >= 95:
        return "Overwhelmingly Positive", HIJAU
    if pct >= 85:
        return "Very Positive", BIRU
    if pct >= 75:
        return "Mostly Positive", "#2E7D32"   # ditingkatkan dari #3FA45B (3.15 FAIL) -> AA
    if pct >= 60:
        return "Mixed", "#C05300"             # ditingkatkan dari #F57C20 (2.7 FAIL) -> AA
    return "Negative", MERAH


def harga_teks(p):
    return "Gratis" if p == 0 else f"${p:,.2f}"


def tampilkan(fig):
    fig.update_layout(
        margin=dict(t=12, b=12), separators=",.",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=DARK, family="Fredoka, sans-serif"),
        colorway=PALET_BRICK,
    )
    fig.update_xaxes(gridcolor="rgba(27,27,27,.12)", linecolor=DARK)
    fig.update_yaxes(gridcolor="rgba(27,27,27,.12)", linecolor=DARK)
    st.plotly_chart(fig, config={"displayModeBar": False}, width="stretch")


GENRE_LIST = ["Action", "Adventure", "RPG", "Strategy", "Simulation",
              "Sports", "Racing", "Puzzle", "Shooter", "Horror",
              "Indie", "Casual", "Free To Play", "Massively Multiplayer"]

# Bug 3.3: genre/software non-game yang tidak boleh masuk pencarian game
NON_GAME_PATTERN = ("Utilities|Software|Animation & Modeling|"
                    "Video Production|Design & Illustration|Web Publishing")


# ---------------------------------------------------------------- data

@st.cache_data(show_spinner=False)
def siapkan_data():
    df = load_data().copy()
    df["genre_utama"] = df["genres_text"].fillna("").str.split(" | ", regex=False).str[0]
    df["cover"] = df["appid"].apply(
        lambda x: f"https://cdn.akamai.steamstatic.com/steam/apps/{x}/header.jpg")
    df["pemilik_ok"] = df["owners_midpoint"] >= df["peak_ccu"]
    return df


df = siapkan_data()


# ================================================================ HERO

# Logo brand di-embed base64 (thumbnail PNG 150px, ~77KB) agar tampil pasti
# di Streamlit Cloud tanpa tergantung static-file serving.
import base64
import os
_logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "logo.png")
try:
    LOGO_B64 = base64.b64encode(open(_logo_path, "rb").read()).decode()
except FileNotFoundError:
    LOGO_B64 = ""   # fallback: logo hilang -> hero tetap jalan (hanya tanpa gambar)

# st.html (BUKAN st.markdown): markdown-it Streamlit 1.68 nge-strip <svg>,
# bikin ikon minifig bocor jadi kode mentah di layar. st.html nyuntik raw HTML.
st.html(f"""
<div class="hero">
  <img src="data:image/png;base64,{LOGO_B64}" alt="Steamalytics">
  <p>Temukan game Steam terbaik, cek keramaian pemain, dan bandingkan sebelum membeli.</p>
</div>
""")


# ================================================================ SIDEBAR

with st.sidebar:
    st.markdown("### 🧱 Filter Game")
    st.caption("Susun kriteria game yang kamu cari.")

    # Nilai default reset (dipakai callback reset agar konsisten)
    def reset_filter():
        for k in ("cari", "kate", "tanpa_batas", "max_price", "rating_preset",
                  "min_ulasan", "genre", "plats", "urut", "show_idr",
                  "exclude_non_game", "skala_log"):
            st.session_state.pop(k, None)
        st.session_state["pilihan"] = []

    cari = st.text_input("Cari judul game", key="cari",
                         placeholder="Contoh: Stardew, Dota, Rust...")
    kate = st.radio("Model Harga", ["Semua Game", "Gratis (Free-to-Play)", "Berbayar"],
                    key="kate")

    harga_maks_data = float(df["price"].max())
    tanpa_batas = st.checkbox("Tanpa batas harga", value=True, key="tanpa_batas")
    if tanpa_batas:
        max_price = harga_maks_data + 1
    else:
        max_price = st.slider(
            "Batas Harga Maksimum", 0.0, float(np.ceil(harga_maks_data / 10) * 10), 60.0, 5.0,
            format="$%.0f", key="max_price")

    rating_preset = st.selectbox("Kualitas Ulasan", [
        "Semua Rating (0%+)", "Mixed ke atas (60%+)", "Mostly Positive ke atas (75%+)",
        "Very Positive ke atas (85%+)", "Overwhelmingly Positive (95%+)"], key="rating_preset")
    min_rating = {"Semua Rating (0%+)": 0, "Mixed ke atas (60%+)": 60,
                  "Mostly Positive ke atas (75%+)": 75, "Very Positive ke atas (85%+)": 85,
                  "Overwhelmingly Positive (95%+)": 95}[rating_preset]

    min_ulasan = st.selectbox("Minimal Ulasan", [0, 50, 100, 1000, 10000], index=1, key="min_ulasan")
    genre = st.selectbox("Genre", ["Semua"] + GENRE_LIST, key="genre")
    plats = st.multiselect("Sistem Operasi", ["Windows", "Mac", "Linux"], key="plats",
                           placeholder="Semua platform")
    # Bug 3.3: default aktif — kecualikan software non-game (Wallpaper Engine, dsb.)
    exclude_non_game = st.checkbox(
        "Kecualikan software non-game", value=True, key="exclude_non_game",
        help="Sembunyikan Wallpaper Engine & aplikasi utilitas lain dari daftar game.")

    st.divider()
    urut = st.selectbox("Urutkan", [
        "Paling ramai dimainkan", "Rating positif tertinggi", "Ulasan terbanyak",
        "Paling baru rilis", "Termurah", "Terbanyak dimiliki"], key="urut")
    show_idr = st.toggle("Tampilkan estimasi Rupiah (1 USD ≈ Rp16.000)",
                         value=False, key="show_idr")

    # Bug 1.1: pakai callback reset, BUKAN st.rerun() telanjang (yang tak balikin default)
    st.button("🔄 Reset Filter", width="stretch", on_click=reset_filter)


# ---- filter
hasil = df.copy()
if cari.strip():
    # Bug 4.2: regex=False agar karakter regex (C++, (...), [..]) tak bikin crash
    hasil = hasil[hasil["name"].str.contains(cari.strip(), case=False, na=False, regex=False)]
if kate == "Gratis (Free-to-Play)":
    hasil = hasil[hasil["price"] == 0]
elif kate == "Berbayar":
    hasil = hasil[hasil["price"] > 0]
if genre != "Semua":
    hasil = hasil[hasil["genres_text"].fillna("").str.contains(genre, case=False, regex=False)]
for p in plats:
    hasil = hasil[hasil[p.lower()]]
# Bug 3.3: opsi untuk mengecualikan software non-game (Wallpaper Engine, dsb.)
if exclude_non_game:
    hasil = hasil[~hasil["genres_text"].fillna("").str.contains(NON_GAME_PATTERN, case=False, regex=True)]
hasil = hasil[hasil["pct_pos_total"] >= min_rating]
hasil = hasil[hasil["num_reviews_total"] >= min_ulasan]
hasil = hasil[hasil["price"] <= max_price]

URUT = {"Paling ramai dimainkan": ("peak_ccu", False),
        "Rating positif tertinggi": ("pct_pos_total", False),
        "Ulasan terbanyak": ("num_reviews_total", False),
        "Paling baru rilis": ("release_year", False),
        "Termurah": ("price", True),
        "Termahal": ("price", False),
        "Terbanyak dimiliki": ("owners_midpoint", False)}
kolom, naik = URUT[urut]
hasil = hasil.sort_values(kolom, ascending=naik)


# ================================================================ KPI BALOK

col1, col2, col3, col4 = st.columns(4)
top_game = hasil.iloc[0] if not hasil.empty else None
warna_kpi = [MERAH, HIJAU, KUNING, BIRU]
nilai_kpi = [
    ("Game Ditemukan", ribuan(len(hasil)), "sesuai filter aktif"),
    ("Gratis (F2P)", ribuan((hasil["price"] == 0).sum()), "langsung main"),
    ("Game Berbayar", ribuan((hasil["price"] > 0).sum()), "mulai dari $0.99"),
    ("Rekor Pemain", ringkas(hasil["peak_ccu"].max()),
     top_game["name"][:20] if top_game is not None else "-"),
]
for c, (label, nilai, sub), warna in zip([col1, col2, col3, col4], nilai_kpi, warna_kpi):
    c.html(balok(label, nilai, sub, warna))

st.caption("🧱 Rekor Pemain Aktif = pemain online bersamaan tertinggi yang pernah tercatat, "
           "bukan total pemilik.")


# ================================================================ SECTIONS

# Bukan menu/tab lagi: semua jadi section yang di-scroll.
# Urutan: Tren & Visualisasi (atas) -> Katalog Game -> Perbandingan (paling bawah).


# ---------------------------------------------------------------- SECTION 1: VISUALISASI

st.markdown("### 📊 Tren & Visualisasi Steam")
st.caption(f"Ringkasan pasar Steam dari {ribuan(len(df))} game · snapshot Maret 2025.")

# ---- Grafik 1 & 2: Gratis vs Berbayar
c1, c2 = st.columns(2)
df["grup_harga"] = np.where(df["price"] == 0, "Gratis", "Berbayar")
# ---- Grafik Kategori Harga: filter minimum ulasan SENDIRI (pisah dari katalog)
# Catatan #4: filter min. ulasan katalog TIDAK boleh membatasi analisis kategori harga.
# Kita pakai kontrol lokal, default 100, bisa diubah.
scope_harga = st.radio(
    "Cakupan data (grafik harga):", ["Seluruh game", "Khusus Peak CCU > 0"],
    horizontal=True, key="scope_harga",
    help="Hasilnya berbeda: banyak game tidak punya rekor pemain (CCU 0).")
min_ulasan_harga = st.selectbox(
    "Minimal ulasan (grafik harga):", [0, 50, 100, 1000, 10000],
    index=2, key="min_ulasan_harga",
    help="Bersihkan bias: game minim ulasan punya rating tak stabil. Pisah dari filter katalog.")

dfh = df[df["num_reviews_total"] >= min_ulasan_harga]
if scope_harga == "Khusus Peak CCU > 0":
    dfh = dfh[dfh["peak_ccu"] > 0]

with c1:
    st.markdown("#### 🆓 Perbandingan Peak CCU: Gratis vs Berbayar")
    agg = dfh.groupby("grup_harga")["peak_ccu"].agg(
        rata="mean", median="median").reindex(["Gratis", "Berbayar"])
    plot_df = agg.reset_index().melt(id_vars="grup_harga",
                                     value_vars=["rata", "median"],
                                     var_name="Metrik", value_name="Peak CCU")
    plot_df["Metrik"] = plot_df["Metrik"].map({"rata": "Rata-rata", "median": "Median"})
    fig = px.bar(plot_df, x="grup_harga", y="Peak CCU", color="Metrik",
                 barmode="group", color_discrete_map={"Rata-rata": HIJAU, "Median": BIRU},
                 labels={"grup_harga": "Kategori Harga", "Peak CCU": "Peak CCU / game"},
                 text_auto=".0f")
    fig.update_layout(legend_title_text="")
    tampilkan(fig)
    def _fmt(v): return ribuan(int(round(v)))
    st.caption(f"Rata-rata per game — Gratis: {_fmt(agg.loc['Gratis','rata'])} · "
               f"Berbayar: {_fmt(agg.loc['Berbayar','rata'])} · "
               f"Median — Gratis: {_fmt(agg.loc['Gratis','median'])} · "
               f"Berbayar: {_fmt(agg.loc['Berbayar','median'])}")
with c2:
    st.markdown("#### ⭐ Perbandingan Ulasan Positif: Gratis vs Berbayar")
    # Catatan #2: rata-rata PERSENTASE ulasan positif (0-100%), pakai min. ulasan sama
    pos_grup = dfh.groupby("grup_harga")["pct_pos_total"].mean().reindex(["Gratis", "Berbayar"])
    # label HARUS 1-per-1 per batang: siapkan kolom teks lalu map ke tiap kategori
    # (update_traces dengan 1 array nempel label yang sama ke SEMUA trace -> nyasar)
    plot_pos = pos_grup.reset_index()
    plot_pos.columns = ["Kategori Harga", "pct"]
    plot_pos["Label"] = plot_pos["pct"].map(lambda v: f"{v:.1f}%")
    fig = px.bar(plot_pos, x="Kategori Harga", y="pct",
                 color="Kategori Harga", color_discrete_map={"Gratis": HIJAU, "Berbayar": BIRU},
                 labels={"pct": "Rata-rata % Ulasan Positif"}, text="Label",
                 custom_data=["pct"])
    fig.update_traces(textposition="outside", cliponaxis=False,
                      hovertemplate="%{x}<br>Rata-rata % Ulasan Positif = %{customdata[0]:.1f}%<extra></extra>")
    fig.update_yaxes(range=[0, 100])
    fig.update_layout(showlegend=False, uniformtext_minsize=13, uniformtext_mode="hide")
    tampilkan(fig)
    _g, _b = pos_grup["Gratis"], pos_grup["Berbayar"]
    st.caption(f"Rata-rata persentase ulasan positif per game (skala 0–100%). "
               f"Gratis **{_g:.1f}%** · Berbayar **{_b:.1f}%** — beda ~{_b - _g:.1f} poin persen.")

# ---- Grafik 3: Komposisi harga
st.markdown("#### 🥧 Komposisi Game Gratis dan Berbayar")
komp = df["grup_harga"].value_counts().reindex(["Gratis", "Berbayar"])
fig = px.pie(names=komp.index, values=komp.values, hole=0.4,
             color=komp.index, color_discrete_map={"Gratis": HIJAU, "Berbayar": ORANYE})
fig.update_traces(textinfo="percent")   # px.pie tak punya text_auto
tampilkan(fig)
st.caption(f"{ribuan(int(komp['Gratis']))} game gratis · {ribuan(int(komp['Berbayar']))} game berbayar.")

# ---- Grafik 4: Popularitas per genre
st.markdown("#### 🎮 Popularitas Berdasarkan Genre (Total Peak CCU)")
# explode genre -> pemisah genre di dataset adalah " | " (bukan koma)
gexp = (df[["peak_ccu", "price", "genres_text"]].dropna(subset=["genres_text"])
        .assign(genre_tok=lambda d: d["genres_text"].str.split(r"\s*\|\s*"))
        .explode("genre_tok"))
gexp["genre_tok"] = gexp["genre_tok"].str.strip()
gexp = gexp[gexp["genre_tok"].isin(GENRE_LIST)]
genre_ccu = gexp.groupby("genre_tok")["peak_ccu"].sum().nlargest(10).sort_values()
fig = px.bar(x=genre_ccu.values, y=genre_ccu.index, orientation="h",
             color_discrete_sequence=[BIRU], text_auto=".2s",
             labels={"x": "Total Peak CCU", "y": ""})
tampilkan(fig)
st.caption("Genre dengan rekor pemain serentak tertinggi yang pernah tercatat (10 besar).")

# ---- Grafik 4b: rata-rata Peak CCU gratis vs berbayar per genre (grouped bar)
# Catatan #3: pertahankan grafik di atas, tambah pembanding per-genre dgn 2 batang.
st.markdown("#### 🎮 Rata-rata Peak CCU: Gratis vs Berbayar per Genre")
gexp2 = gexp.copy()
gexp2["grup_harga"] = np.where(gexp2["price"] == 0, "Gratis", "Berbayar")
top10_genre = genre_ccu.nlargest(10).index   # pakai genre terpopuler dari grafik atas
gmean = (gexp2[gexp2["genre_tok"].isin(top10_genre)]
         .groupby(["genre_tok", "grup_harga"])["peak_ccu"].mean().reset_index())
fig = px.bar(gmean, x="genre_tok", y="peak_ccu", color="grup_harga", barmode="group",
             color_discrete_map={"Gratis": HIJAU, "Berbayar": BIRU},
             labels={"genre_tok": "Genre", "peak_ccu": "Rata-rata Peak CCU / game"})
fig.update_layout(legend_title_text="")
tampilkan(fig)
st.caption("Setiap genre punya dua batang pembanding (gratis vs berbayar) · rata-rata per game.")

# ---- Grafik 5: Harga vs Peak CCU
st.markdown("#### 💰 Hubungan Harga dengan Peak CCU")
samp = df[(df["peak_ccu"] > 0) & (df["price"] <= 100)].sample(min(3000, (df["price"] <= 100).sum()), random_state=42)
fig = px.scatter(samp, x="price", y="peak_ccu", color="grup_harga",
                 color_discrete_map={"Gratis": HIJAU, "Berbayar": BIRU},
                 labels={"price": "Harga (USD)", "peak_ccu": "Peak CCU (log)"},
                 hover_name="name", opacity=0.6)
fig.update_yaxes(type="log")
tampilkan(fig)
st.caption("Sumbu Y logaritmik · sampel acak 3.000 game berharga ≤ $100.")

# ---- Grafik 6: Estimasi Pemilik vs Peak CCU
st.markdown("#### 👥 Estimasi Pemilik vs Peak CCU")
own = df[(df["peak_ccu"] > 0) & (df["owners_midpoint"] > 0)].sample(min(3000, (df["peak_ccu"] > 0).sum()), random_state=42)
fig = px.scatter(own, x="owners_midpoint", y="peak_ccu",
                 color_discrete_sequence=[KUNING], labels={
                     "owners_midpoint": "Estimasi Pemilik (log)", "peak_ccu": "Peak CCU (log)"},
                 hover_name="name", opacity=0.5)   # tanpa trendline (butuh statsmodels)
fig.update_xaxes(type="log"); fig.update_yaxes(type="log")
tampilkan(fig)
st.caption("Korelasi antara perkiraan jumlah pemilik dan pemain aktif · sampel acak 3.000 game.")

# ---- Grafik 7: Popularitas per platform
st.markdown("#### 🖥️ Perbandingan Berdasarkan Platform")
plat = pd.DataFrame({
    "Platform": ["Windows", "Mac", "Linux"],
    "Jumlah Game": [int(df["windows"].sum()), int(df["mac"].sum()), int(df["linux"].sum())],
    "Total Peak CCU": [int(df[df["windows"]]["peak_ccu"].sum()),
                       int(df[df["mac"]]["peak_ccu"].sum()),
                       int(df[df["linux"]]["peak_ccu"].sum())],
})
fig = px.bar(plat, x="Platform", y="Jumlah Game", color_discrete_sequence=[MERAH])
fig.update_traces(text=plat["Jumlah Game"].map(ribuan), textposition="outside")
fig.update_layout(showlegend=False)
tampilkan(fig)
st.caption(" · ".join([f"{r['Platform']}: {ribuan(r['Jumlah Game'])} game / "
                       f"{ringkas(r['Total Peak CCU'])} CCU"
                       for _, r in plat.iterrows()]))

# ---- Hidden Gems (PALING BAWAH section visualisasi)
st.divider()
st.html(f"{karakter_blocky(HIJAU, 44)}")
st.markdown("#### 💎 Hidden Gems — rating tinggi, belum terlalu terkenal")
gems = df[(df["pct_pos_total"] >= 90) & (df["price"] <= 15) &
          (df["num_reviews_total"].between(500, 10000))].head(6)
if gems.empty:
    st.info("Belum ada game yang masuk kategori ini.")
else:
    for _, g in gems.iterrows():
        lab, warna = label_rating(g["pct_pos_total"])
        st.markdown(f"""
        <div class="gem">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <b style="font-size:1.05rem;">{g['name']}</b>
            <span class="badge {'badge-gratis' if g['price']==0 else 'badge-bayar'}">{harga_teks(g['price'])}</span>
          </div>
          <div style="color:{MUTED};font-size:.85rem;margin-top:4px;">
            ⭐ {g['pct_pos_total']:.0f}% — {lab} ({ribuan(g['num_reviews_total'])} ulasan) • {g['genre_utama']}
          </div>
        </div>
        """, unsafe_allow_html=True)


st.divider()

# ---------------------------------------------------------------- SECTION 2: KATALOG GAME

st.markdown("### 🕹️ Katalog Game")

if hasil.empty:
    st.warning("Tidak ada game yang cocok. Coba longgarkan batas harga, rating, "
               "atau ubah genre di panel kiri.")
else:
    st.caption(f"Menampilkan 100 teratas dari {ribuan(len(hasil))} game. "
               "Centang **⚖️** untuk memilih game ke bagian Perbandingan.")
    if urut in ("Termurah", "Termahal"):
        # Ada 14rb+ game gratis (price=0). Kalau sortir di dalam head(100), hasilnya kacau:
        # "Termurah" cuma dapat 100 game gratis semua; "Termahal" kepotong di ~$199.
        # Solusi: sortir di SELURUH hasil dengan grup semantik, lalu ambil 100.
        #  - Termurah (naik): Gratis -> $0.49 -> $0.50 -> ... naik
        #  - Termahal (turun): mahal -> murah -> ... -> Gratis paling bawah
        _asc = (urut == "Termurah")
        _grp = np.where(hasil["price"] == 0, -1, hasil["price"])
        _kat = hasil.assign(_grp=_grp).sort_values(["_grp", "price"], ascending=[_asc, _asc])
        if _asc:
            # Termurah: agar game berbayar termurah tetap terlihat setelah blok gratis,
            # bagikan slot: 50 gratis + 50 berbayar termurah.
            _gratis = _kat[_kat["_grp"] == -1].head(50)
            _bayar = _kat[_kat["_grp"] != -1].head(100 - len(_gratis))
            kat = pd.concat([_gratis, _bayar]).copy()
        else:
            kat = _kat.head(100).copy()
    else:
        kat = hasil.head(100).copy()

    def format_harga(x):
        if x == 0:
            return "Gratis"
        usd = f"${x:.0f}" if x == int(x) else f"${x:.2f}"
        if show_idr:
            return f"{usd}\nRp{ringkas(x * 16000)}"
        return usd

    kat["Harga"] = kat["price"].apply(format_harga)
    # Rating: cukup angka % + label singkat tanpa em-dash
    kat["Rating"] = kat["pct_pos_total"].fillna(0).astype(int).astype(str) + "%"
    # Bug #5: seragamkan pemisah ribuan ke TITIK (sama dgn kartu KPI 27.737),
    # bukan koma localized (8,632,939) yang bentrok dengan pemisah desimal ID.
    kat["Ulasan"] = kat["num_reviews_total"].fillna(0).astype(int).map(ribuan)
    kat["Rekor Pemain"] = kat["peak_ccu"].fillna(0).astype(int).map(ribuan)
    kat["Pilih"] = False

    edit = st.data_editor(
        kat[["name", "cover", "Harga", "Rating", "Ulasan", "Rekor Pemain",
             "steam_url", "Pilih"]]
        .rename(columns={"name": "Judul", "cover": "Cover", "steam_url": "Steam"}),
        column_config={
            "Judul": st.column_config.TextColumn("Judul", width="medium"),
            "Cover": st.column_config.ImageColumn("Cover", width="small"),
            "Harga": st.column_config.TextColumn("Harga", width="medium"),
            "Rating": st.column_config.TextColumn("Rating", width="small"),
            "Ulasan": st.column_config.TextColumn("Ulasan", width="small"),
            "Rekor Pemain": st.column_config.TextColumn("Rekor Pemain", width="small"),
            "Steam": st.column_config.LinkColumn(
                "Steam", display_text="Buka ↗", width="small"),
            "Pilih": st.column_config.CheckboxColumn("⚖️", default=False, width="small"),
        },
        hide_index=True, width="stretch", height=520,
        disabled=["Judul", "Cover", "Harga", "Rating", "Ulasan", "Rekor Pemain",
                  "Steam"],
    )
    st.session_state["pilihan"] = edit[edit["Pilih"]]["Judul"].tolist()


st.divider()

# ---------------------------------------------------------------- SECTION 3: PERBANDINGAN

st.markdown("### ⚖️ Perbandingan Game")
st.caption("Pilih 2–4 game untuk melihat mana yang lebih unggul.")
# Bug 1.4: pilihan dari tabel disimpan di session_state, jadi tak hilang saat filter berubah
pilihan = st.session_state.get("pilihan", [])
default = pilihan if len(pilihan) >= 2 else ["Counter-Strike 2", "Dota 2"]
compare_list = st.multiselect(
    "Pilih game (maksimal 4)", options=df["name"].tolist(),
    default=[g for g in default if g in set(df["name"])][:4],
    max_selections=4, placeholder="Ketik atau pilih judul game...")

if len(compare_list) < 2:
    st.info("Pilih minimal **2 game** untuk mulai membandingkan.")
else:
    # Bug 3.4: judul kembar (624 judul punya >1 entri) bikin kartu >4 & berantakan.
    # drop_duplicates ambil entri CCU tertinggi per judul, lalu batasi maks 4.
    b = (df[df["name"].isin(compare_list)]
         .sort_values("peak_ccu", ascending=False)
         .drop_duplicates(subset=["name"]))
    b = b.head(4).copy()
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
        <div class="compare">
          <img src="{row['cover']}" alt="{row['name']}">
          <h4 style="margin:0 0 8px;">{row['name']}</h4>
          <div style="margin-bottom:12px;">{badge}</div>
          <p style="margin:6px 0;font-size:.9rem;"><b>Rating:</b> {crown_r}<span style="color:{warna};">{row['pct_pos_total']:.0f}% {lab}</span></p>
          <p style="margin:6px 0;font-size:.9rem;"><b>Rekor Pemain:</b> {crown_c}{ribuan(row['peak_ccu'])}</p>
          <p style="margin:6px 0;font-size:.9rem;"><b>Perkiraan Pemilik:</b> {crown_h}{pemilik}</p>
          <p style="margin:6px 0;font-size:.85rem;color:{MUTED};">Rilis {int(row['release_year'])} • {row['genre_utama']}</p>
        </div>
        """, unsafe_allow_html=True)
        c.link_button("Buka di Steam ↗", row["steam_url"], width="stretch")


st.divider()
st.html(f"{karakter_blocky(BIRU, 44)}")
st.caption("🧱 Steamalytics · Data: [Steam Games Dataset (Kaggle)](https://www.kaggle.com/datasets/artermiloff/steam-games-dataset)"
           f" · {ribuan(len(df))} game · snapshot Maret 2025 · harga 0 berarti gratis pada snapshot.")
