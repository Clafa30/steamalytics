# 🧱 Panduan Custom Style Blocky — Steamalytics

Style sekarang = **blocky ala balok susun (LEGO-like)**. Ini referensi bagian mana yang
mengatur apa, biar gampang diubah-ubah.

> Cadangan style lama (Steam biru): `app_style_normal.py`.
> Mau balik ke style lama? Cukup: `cp app_style_normal.py app.py` lalu push.

---

## 1. Palet warna (baris ~12–22 di app.py)

```
MERAH   = "#D01012"   # warna primer / balok utama / rating negatif
BIRU    = "#0D69AB"   # aksen biru / rating very positive / tombol fokus
KUNING  = "#F5C518"   # tombol / badge berbayar / karakter minifig hero
HIJAU   = "#00852B"   # gratis / rating positive / hidden gem
ORANYE  = "#F57C20"   # rating mixed / hover tombol / histogram harga
UNGUP   = "#5C2D91"   # aksen tambahan di chart
DARK    = "#1B1B1B"   # outline balok + teks (WAJIB tetap kontras AA)
LATAR   = "#F4F5F7"   # latar putih keabuan (ganti -> "#FFFFFF" biar lebih terang)
KARTU   = "#FFFFFF"   # warna balok/kartu
MUTED   = "#6B6B6B"   # teks abu (label, caption)
```

- `PALET_BRICK` = urutan warna chart (bar/area otomatis ikut ini).
- Mau ganti mood warna? Cukup ubah 6 baris `MERAH..UNGUP`, seluruh UI ikut berubah.

## 2. Gaya balok (CSS, bagian `st.markdown(...)` atas)

- **Bayangan balok (kesan 3D)**: `box-shadow: 7px 7px 0 rgba(27,27,27,.16)`
  - Naikin angkanya (mis. `10px 10px`) = bayangan makin tebal/makin "timbul".
  - Ganti `0` di akhir jadi `0.3` = bayangan lebih pekat.
- **Border balok**: `border: 3px solid {DARK}` (semua elemen pakai ini).
  - Naikin jadi `4px` = makin chunky. Turunin ke `2px` = lebih halus.
- **Studs (tonjolan bulat)**: kelas `.studs` dan `.stud`.
  - Ukuran: `width/height: 16px`. Jumlah studs per kartu: di fungsi `balok()` (baris
    `range(3)` = 3 studs, ubah angkanya jadi 2/4/dst).
- **Latar grid balok halus**: cari `background-size: 28px 28px` (ukuran kotak grid).
- **Radius sudut**: `border-radius` (balok 8px, hero 12px, tombol 8px).

## 3. Font

- **Judul** (`h1/h2/h3`, angka KPI, label): `Bungee` — blocky tebal uppercase.
- **Body/label**: `Fredoka` — rounded, ramah.
- Ganti font: ubah di `<link href="...">` + properti `font-family`.
  Alternatif blocky: `Titan One`, `Luckiest Guy`, `Press Start 2P` (piksel), `Rubik`.

## 4. Komponen blocky (fungsi Python)

- **`karakter_blocky(warna, ukuran)`** — SVG kepala minifig. Muncul di hero (kuning),
  atas tab statistik (hijau), footer (biru). Ubah `warna`/`ukuran` di tiap pemanggilan.
- **`balok(label, nilai, sub, warna)`** — kartu KPI 3D + studs. Warna dari `warna_kpi`.
- **`.compare`** — kartu bandingkan head-to-head (ada `img` cover + border hitam).
- **`.gem`** — kartu hidden gem (border kiri tebal hijau).
- **`.badge-gratis` / `.badge-bayar`** — badge harga.

## 5. Elemen 3D vs 2D

- **3D (berbayangan)**: kartu KPI `.brick`, hero `.hero`, tombol, tab, tabel, `.gem`, `.compare`.
- **2D (flat)**: chart Plotly (biar data tetap jelas), sidebar, badge.
- Mau semua flat? Hapus `box-shadow` di tiap selector.

## 6. Yang TIDAK diubah (logika data)

Filter, sorting, hidden gems, bandingkan, chart, cache — semua logika asli tetap sama
persis. Hanya lapisan visual (CSS + fungsi `balok`/`karakter_blocky`) yang diganti.

---

## Checklist kalau mau ganti style lagi
1. Ubah palet di bagian 1.
2. Kalau mau beda nuansa 3D: ubah `box-shadow` + border.
3. Kalau mau font lain: ubah `<link>` + `font-family`.
4. Cek kontras teks tetap AA (teks `#1B1B1B` di atas latar terang, atau teks terang di atas `#1B1B1B`).
5. Jalankan app + refresh keras (Ctrl+Shift+R).
