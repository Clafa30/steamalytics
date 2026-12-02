import streamlit as st
from data_loader import load_data

df = load_data()
st.title("Insight Game")
st.write("Halaman ini akan mengeksplorasi pola popularitas dan pilihan game menurut platform.")
st.subheader("Rencana analisis")
st.markdown("""
- Lihat Peak CCU berdasarkan genre dan bandingkan aplikasi Harga 0 dengan aplikasi berbayar dalam genre yang sama.
- Amati hubungan harga dengan Peak CCU.
- Amati hubungan estimasi jumlah pemilik dengan Peak CCU, tanpa menganggap estimasi sebagai angka pasti.
- Jelajahi pilihan game berdasarkan kompatibilitas Windows, Mac, dan Linux.
""")
st.caption(f"Dalam pengembangan · {len(df):,} aplikasi tersedia".replace(",", "."))
