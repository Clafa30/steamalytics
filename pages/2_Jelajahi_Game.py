import streamlit as st
from data_loader import load_data

df = load_data()
st.title("Jelajahi Game")
st.write("Katalog ini dirancang untuk membantu calon pembeli menemukan game sesuai anggaran dan perangkatnya.")
st.subheader("Rencana fitur katalog")
st.markdown("""
- Cari berdasarkan nama game dan filter berdasarkan genre.
- Pilih kategori Harga 0 atau Berbayar, rentang harga, serta platform Windows, Mac, atau Linux.
- Tentukan minimum Peak CCU dan filter estimasi jumlah pemilik.
- Gunakan filter persentase ulasan positif bila diperlukan.
- Lihat tabel katalog dengan urutan awal Peak CCU tertinggi dan tautan ke halaman Steam setiap aplikasi.
""")
st.caption(f"Dalam pengembangan · {len(df):,} aplikasi tersedia".replace(",", "."))
