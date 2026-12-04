# Berkontribusi

Terima kasih atas bantuan Anda. Koreksi, bab baru, dan terjemahan sangat diterima, dalam bahasa Indonesia
atau bahasa Inggris. English: [CONTRIBUTING.md](CONTRIBUTING.md).

Untuk perbaikan kecil (salah ketik, tautan rusak), sunting file langsung di GitHub dan buka pull request.
Untuk perubahan yang lebih besar, buka issue terlebih dahulu agar pekerjaan yang sama tidak dikerjakan dua kali.

## Persiapan

```bash
git clone https://github.com/osgeoid/gdal-oneliners.git
cd gdal-oneliners
conda env create -f environment.yml
conda activate gdal-oneliners
python tools/site.py preview
```

Anda juga memerlukan [Quarto](https://quarto.org/docs/get-started/) 1.11 atau lebih baru di PATH. `preview`
membuka situs di peramban dan memuatnya ulang setiap kali Anda menyimpan file.

## Menulis atau mengubah sebuah bab

- Mulai bab baru sebagai `id/NN-nama.ipynb` (`en/` untuk bahasa Inggris, `.qmd` untuk halaman tanpa kode), lalu
  tambahkan slug, judul, dan ringkasannya ke `tutorial.yml`.
- Ikuti susunan dan gaya penulisan bab-bab yang sudah ada: front matter dengan `glance` (dan hubungan bab itu dengan bab sebelumnya), tujuan
  pembelajaran, pemanasan dengan beberapa perintah pendek tanpa SQL, bagian bernomor, "Periksa sebelum lanjut" setelah keluaran, checkpoint di akhir,
  pemecahan masalah, dan bagian selanjutnya.
- **Pakai bahasa yang lugas dan harfiah,** di judul dan di teks: tanpa idiom, tanpa kiasan, dan tanpa file atau program yang "tahu" atau "ingin" sesuatu.
- **Ukur atau kutip.** Setiap angka dan fakta berasal dari keluaran sel di bab yang sama atau dari baris
  `ledger.md`, dirujuk dalam teks sebagai "ledger L1". Tambahkan barisnya dulu, baru kalimatnya.
- Baris perintah ditulis di sel yang diawali `%%line` (lihat `src/oneline.py`), persis seperti yang akan ditempelkan
  pembaca di terminal. Ikuti kebiasaan di Bab 1 bagian 5, lalu jalankan `python tools/test_lines.py en/NN-nama.ipynb`:
  alat ini menjalankan setiap baris di setiap shell di komputer Anda dan membandingkan hasilnya.
- Beri setiap gambar teks alternatif: baris `#| fig-alt: "..."` di awal sel yang menggambarnya.
- Sebelum melakukan commit notebook, mulai ulang kernel dan jalankan semua sel, agar keluaran yang
  tersimpan lengkap dan berurutan. Jangan masukkan data ke repositori, kecuali file kecil di `sample-data/`.

## Memilih warna

Gambar dibuat dengan file warna kecil di `sample-data/chNN/`. Baris pertamanya menyatakan kegunaannya, dan
`python tools/check_colours.py` mengukur apakah janji itu ditepati (ledger L49, L50):

- `# ramp: from 0` untuk besaran. Kecerahan harus naik mengikuti nilai, dengan langkah yang merata. Pada latar gelap, nilai tinggi
  berwarna terang.
- `# order: 2 3 4` untuk kelas yang berurutan, misalnya kategori badai. Kecerahan harus mengikuti urutannya.
- `# apart: 3 4 5` untuk kelas tanpa urutan. Warnanya harus tetap berbeda bagi pembaca dengan buta warna merah-hijau.

Data di sekitar nilai tengah (lebih atau kurang dari normal) memerlukan dua warna yang bertemu pada warna terang dan netral. Nilai
yang hilang atau yang hanya diasumsikan berwarna abu-abu. `python tools/check_colours.py ramp ...` membuat gradasi baru dalam ruang
warna yang mengikuti mata.

## Menerjemahkan sebuah bab

1. `python tools/translations.py` menampilkan setiap bab, bahasa sumbernya, dan status terjemahannya:
   current (mutakhir), stale (tidak mutakhir), unstamped (belum di-stamp), atau missing (belum ada).
2. Untuk memulai terjemahan yang belum ada: `python tools/translations.py start id/NN-nama`. Perintah ini
   menyalin bab sumber sebagai titik awal.
3. Terjemahkan teks, teks alternatif gambar, dan komentar yang menjelaskan suatu langkah; biarkan kode, nama file, perintah,
   dan tautan apa adanya. Tambahkan judul dalam bahasa lainnya ke `tutorial.yml`.
4. Setelah selesai, catat versi sumber yang Anda terjemahkan: `python tools/translations.py stamp id/NN-nama`.

Untuk memperbaiki kalimat dalam terjemahan yang sudah ada, sunting langsung babnya di `id/`. Untuk memutakhirkan terjemahan
yang tidak mutakhir, bandingkan sumber dengan versi sebelumnya (`git log -p` pada file sumber menampilkan perubahannya; mulai
dari perubahan setelah stamp terakhir), perbarui terjemahannya, lalu stamp kembali.

## Sebelum membuka pull request

```bash
python tools/site.py render
```

Perintah ini menyiapkan halaman yang dibuat otomatis, memeriksa ukuran notebook, merender situs, dan
memeriksanya. Hasil akhirnya harus `check_site: ok`. Pemeriksaan yang sama berjalan di GitHub untuk setiap
pull request.

## File yang tidak perlu Anda sunting

`tools/prepare.py` menulis file-file berikut sebelum setiap render, dan file-file itu tidak di-commit:
`_nav.yml`, `_translation-status.json`, `en/_chapters.md`, `id/_chapters.md`, `en/untranslated/`,
`id/untranslated/`, `en/sources.qmd`, `id/sources.qmd`. Sunting `tutorial.yml` dan `ledger.md` saja.
