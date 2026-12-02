# Steamalytics — Dashboard Analisis Popularitas dan Eksplorasi Game Steam

Proyek akhir Data Visualization kelompok Farenheit ini membantu pengguna Steam dan calon pembeli menjelajahi aplikasi berdasarkan harga, genre, popularitas, estimasi jumlah pemilik, dan dukungan platform. Pertanyaan utamanya: apakah aplikasi berbayar memiliki Peak CCU lebih tinggi dibandingkan aplikasi Harga 0?

## Dashboard dan halaman pengembangan

Dashboard utama menampilkan total aplikasi, jumlah aplikasi Harga 0 dan Berbayar, serta Peak CCU tertinggi. Grafik Plotly menampilkan 10 aplikasi teratas berdasarkan Peak CCU, komposisi kategori harga, 10 genre dengan aplikasi terbanyak, dan histogram harga berbayar. Histogram hanya menampilkan harga sampai persentil ke-99 kelompok berbayar agar distribusinya terbaca; dataset dan indikator lain tetap utuh.

Tiga halaman berikut masih berupa kerangka:

- **Harga 0 vs Berbayar:** rata-rata, median, distribusi dan proporsi Peak CCU positif, peringkat per kategori, estimasi pemilik, serta persentase ulasan positif sebagai pendukung.
- **Jelajahi Game:** katalog dengan pencarian, filter harga, genre, platform, Peak CCU, estimasi pemilik dan ulasan, urutan awal berdasarkan Peak CCU, serta tautan Steam.
- **Insight Game:** perbandingan dalam genre, hubungan harga dan estimasi pemilik dengan Peak CCU, serta pilihan game berdasarkan platform.

## Dataset

`data/steamalytics_games_dashboard.csv` merupakan hasil pengolahan di Google Colab dari [Steam Games Dataset (Kaggle)](https://www.kaggle.com/datasets/artermiloff/steam-games-dataset), snapshot Maret 2025. Revisi ini memuat 89.618 baris dan 24 atribut:

| Kelompok | Kolom |
| --- | --- |
| Identitas dan tautan | `appid`, `name`, `steam_url` |
| Rilis | `release_date`, `release_year`, `release_month` |
| Harga | `price`, `price_status` |
| Genre dan pengembang | `genres_text`, `developers_text` |
| Ulasan keseluruhan dan terkini | `num_reviews_total`, `pct_pos_total`, `num_reviews_recent`, `pct_pos_recent` |
| Popularitas | `peak_ccu` |
| Platform | `windows`, `mac`, `linux` |
| Rentang dan titik tengah estimasi pemilik | `estimated_owners`, `owners_min`, `owners_max`, `owners_midpoint` |
| Penanda kecukupan ulasan | `layak_ulasan_100`, `layak_ulasan_500` |

Semua halaman membaca CSV melalui `load_data()` di `data_loader.py`. Fungsi ini memeriksa skema dan identitas aplikasi tanpa membersihkan ulang data. `app.py` berisi dashboard utama dan navigasi ke `pages/`. Tema dark navy diatur di `.streamlit/config.toml`.

### Cara membaca angka

- Peak CCU adalah jumlah pemain serentak tertinggi yang tercatat per aplikasi, bukan pengguna unik atau pemain online saat ini. Puncak tiap aplikasi tidak boleh dijumlahkan sebagai total pengguna Steam. Nilai nol bukan bukti bahwa aplikasi tidak pernah dimainkan.
- Harga 0 berlaku pada snapshot dan tidak selalu berarti gratis permanen. Dashboard tidak mengasumsikan satuan mata uang.
- Dataset dapat mencakup aplikasi non-game. Setiap aplikasi dihitung sekali per genre, tetapi genre dapat tumpang tindih.
- Estimasi jumlah pemilik berupa rentang, bukan angka pasti. Titik tengah hanya pendekatan deskriptif; rentang 0–0 bukan bukti tidak ada pemilik.
- Batas default 100 ulasan hanya untuk analisis persentase ulasan positif, bukan Peak CCU. Hubungan yang terlihat tidak menyatakan sebab-akibat.

## Instalasi dan menjalankan dashboard

Buka folder proyek di PowerShell. Pastikan CSV berada di lokasi yang disebutkan di atas, lalu jalankan:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Buka alamat lokal yang ditampilkan Streamlit di terminal (biasanya `http://localhost:8501`).

## Tim Pengembang

Kelompok Farenheit

- Zaldy Seno Yudhanto
- Rafaisya Dwi Adrianto
- Syafiq Affiful Azmi

Program Studi Informatika  
Fakultas Ilmu Komputer  
Universitas Singaperbangsa Karawang  
2026
