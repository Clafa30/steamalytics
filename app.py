import plotly.express as px
import streamlit as st

from data_loader import load_data


TITLE = "Steamalytics — Dashboard Analisis Popularitas dan Eksplorasi Game Steam"
st.set_page_config(page_title=TITLE, layout="wide")


def angka(value):
    return f"{value:,}".replace(",", ".")


def tampilkan(fig):
    fig.update_layout(margin=dict(t=12, b=12), separators=",.")
    st.plotly_chart(fig, config={"displayModeBar": False}, width="stretch")


def dashboard():
    df = load_data()
    kategori = ["Harga 0", "Berbayar"]
    jumlah = df["price_status"].value_counts().reindex(kategori, fill_value=0)
    st.title(TITLE)
    st.caption("Peak CCU adalah jumlah pemain serentak tertinggi yang tercatat untuk satu aplikasi, bukan pengguna unik atau pemain yang sedang online.")
    for kolom, label, nilai in zip(st.columns(4),
            ["Total aplikasi", "Aplikasi Harga 0", "Aplikasi berbayar", "Peak CCU tertinggi"],
            [len(df), *jumlah, df["peak_ccu"].max()]):
        kolom.metric(label, angka(nilai))

    kiri, kanan = st.columns(2)
    with kiri:
        st.subheader("10 aplikasi dengan Peak CCU tertinggi")
        top = df.nlargest(10, "peak_ccu")
        fig = px.bar(top, x="peak_ccu", y="name", orientation="h",
                     labels={"name": "Aplikasi", "peak_ccu": "Peak CCU"})
        fig.update_yaxes(autorange="reversed", type="category", automargin=True)
        tampilkan(fig)
    with kanan:
        st.subheader("Komposisi kategori harga")
        fig = px.pie(names=jumlah.index, values=jumlah.values, hole=0.55,
                     color_discrete_sequence=["#66C0F4", "#8A82C8"])
        fig.update_traces(textinfo="label+percent", hovertemplate="%{label}: %{value:,d} aplikasi<extra></extra>")
        fig.update_layout(showlegend=False)
        tampilkan(fig)

    kiri, kanan = st.columns(2)
    with kiri:
        st.subheader("10 genre dengan aplikasi terbanyak")
        genre = df[["appid", "genres_text"]].assign(
            genre=df["genres_text"].str.split(" | ", regex=False)).explode("genre")
        per_genre = genre.groupby("genre")["appid"].nunique().nlargest(10)
        fig = px.bar(x=per_genre.values, y=per_genre.index, orientation="h",
                     labels={"x": "Jumlah aplikasi", "y": "Genre"})
        fig.update_yaxes(autorange="reversed", automargin=True)
        tampilkan(fig)
        st.caption("Satu aplikasi dapat dihitung dalam lebih dari satu genre.")
    with kanan:
        st.subheader("Distribusi harga aplikasi berbayar")
        harga = df.loc[df["price_status"].eq("Berbayar"), "price"]
        batas = harga.quantile(0.99)
        fig = px.histogram(x=harga[harga.le(batas)], nbins=40, labels={"x": "Harga"})
        fig.update_yaxes(title="Jumlah aplikasi")
        fig.update_traces(hovertemplate="Harga: %{x}<br>Jumlah aplikasi: %{y}<extra></extra>")
        tampilkan(fig)
        st.caption(f"Grafik dibatasi sampai persentil ke-99 (harga {batas:.2f}".replace(".", ",") +
                   "). Harga di atas batas tetap ada dalam dataset. Satuan mata uang belum terverifikasi.")

    with st.expander("Informasi dan keterbatasan dataset"):
        st.markdown(f"[Steam Games Dataset di Kaggle](https://www.kaggle.com/datasets/artermiloff/steam-games-dataset) · Snapshot Maret 2025 · **{angka(len(df))} baris dan {len(df.columns)} atribut**.")
        st.write("Dataset dapat mencakup aplikasi non-game. Harga 0 pada snapshot tidak selalu berarti gratis permanen. Peak CCU nol bukan bukti bahwa aplikasi belum pernah dimainkan.")
        st.write("Estimasi jumlah pemilik berupa rentang; titik tengahnya hanya pendekatan deskriptif. Rentang 0–0 tidak membuktikan ketiadaan pemilik. Perbandingan tidak menunjukkan sebab-akibat.")


st.navigation([
    st.Page(dashboard, title="Dashboard Utama", default=True),
    st.Page("pages/1_Gratis_vs_Berbayar.py", title="Harga 0 vs Berbayar"),
    st.Page("pages/2_Jelajahi_Game.py", title="Jelajahi Game"),
    st.Page("pages/3_Insight_Game.py", title="Insight Game"),
]).run()
