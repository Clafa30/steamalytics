from pathlib import Path

import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).resolve().parent / "data" / "steamalytics_games_dashboard.csv"
KOLOM = set("""appid name release_date release_year release_month price price_status
    genres_text developers_text num_reviews_total pct_pos_total num_reviews_recent
    pct_pos_recent peak_ccu windows mac linux estimated_owners owners_min owners_max
    owners_midpoint layak_ulasan_100 layak_ulasan_500 steam_url""".split())


def load_data():
    if not DATA_PATH.is_file():
        raise FileNotFoundError(f"Dataset tidak ditemukan: {DATA_PATH}")
    if DATA_PATH.stat().st_size == 0:
        raise FileNotFoundError(
            "Dataset kosong (0 byte). Ini biasanya karena CSV belum selesai "
            "diunduh saat deploy. Tunggu beberapa detik lalu muat ulang halaman.")
    return _baca(DATA_PATH, DATA_PATH.stat().st_mtime_ns)


@st.cache_data(show_spinner=False)
def _baca(path, versi_file):
    # Waktu modifikasi menjadi bagian kunci cache ketika CSV diganti.
    df = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    kolom = set(df.columns)
    if kolom != KOLOM:
        raise ValueError(f"Skema dataset tidak sesuai. Kolom kurang: {sorted(KOLOM - kolom)}; "
                         f"kolom tambahan: {sorted(kolom - KOLOM)}.")
    if df["appid"].isna().any() or not df["appid"].is_unique:
        raise ValueError("AppID harus terisi dan unik untuk setiap aplikasi.")
    return df
