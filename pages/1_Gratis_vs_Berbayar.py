import streamlit as st
from data_loader import load_data

df = load_data()
st.title("Harga 0 vs Berbayar")
st.write("Apakah aplikasi berbayar memiliki Peak CCU lebih tinggi dibandingkan aplikasi Harga 0?")
st.subheader("Rencana perbandingan")
st.markdown("""
- Bandingkan rata-rata dan median Peak CCU pada seluruh data, lalu ulangi untuk aplikasi dengan Peak CCU positif.
- Tampilkan proporsi aplikasi dengan Peak CCU positif dan distribusi Peak CCU per kategori harga.
- Tampilkan 10 aplikasi dengan Peak CCU tertinggi untuk masing-masing kategori harga.
- Bandingkan rentang estimasi jumlah pemilik; gunakan titik tengah hanya sebagai pendekatan deskriptif.
- Bandingkan persentase ulasan positif sebagai informasi pendukung. Batas default 100 ulasan hanya berlaku untuk analisis ulasan, bukan Peak CCU.
""")
st.caption(f"Dalam pengembangan · {len(df):,} aplikasi tersedia".replace(",", "."))
