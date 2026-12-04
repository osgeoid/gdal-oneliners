# Satu Baris, Satu Peta

Tutorial dari [OSGeo Indonesia](https://osgeo.id/) yang membuat peta dengan **GDAL dan OGR dari baris perintah**, untuk data
raster dan vektor. Setiap bab dimulai dengan sebuah pertanyaan, menjawabnya dengan satu baris jika GDAL memungkinkan dan
beberapa baris jika tidak, lalu memakai cara yang sama untuk pertanyaan dan data lain. Sumbu petanya bukan hanya bujur dan
lintang, tetapi juga kedalaman, jam, jarak, atau posisi di langit malam, dan GDAL sendiri yang menggambarnya.
English: [README.md](README.md).

**Baca di [osgeo.id/gdal-oneliners](https://osgeo.id/gdal-oneliners/)**, dalam bahasa Indonesia atau bahasa Inggris.

| | Bab | Chapter |
|---|---|---|
| | **Pengantar dan contoh:** Bagaimana caranya ...? | **Introduction and examples:** How do I ...? |
| 0 | [Satu perintah, satu file](id/00-one-command-one-file.ipynb) | [One command, one file](en/00-one-command-one-file.ipynb) |
| | **I. Tempat:** Di mana? | **I. Places:** Where? |
| 1 | [Sisi lain Bumi](id/01-other-side-of-the-earth.ipynb) | [The other side of the Earth](en/01-other-side-of-the-earth.ipynb) |
| 2 | [Memilih proyeksi peta](id/02-choosing-a-map-projection.ipynb) | [Choosing a map projection](en/02-choosing-a-map-projection.ipynb) |
| 3 | [Peta langit malam](id/03-maps-of-the-night-sky.ipynb) | [Maps of the night sky](en/03-maps-of-the-night-sky.ipynb) |
| 4 | [Gempa bumi menurut kedalaman](id/04-earthquakes-by-depth.ipynb) | [Earthquakes by depth](en/04-earthquakes-by-depth.ipynb) |
| | **II. Lintasan:** Kapan, dan ke mana berikutnya? | **II. Paths:** When, and where next? |
| 5 | [Lintasan badai dari titik](id/05-storm-tracks-from-points.ipynb) | [Storm tracks from points](en/05-storm-tracks-from-points.ipynb) |
| 6 | [Grafik dan peta dari jadwal bus](id/06-graphs-and-maps-from-a-timetable.ipynb) | [Graphs and maps from a bus timetable](en/06-graphs-and-maps-from-a-timetable.ipynb) |
| | **III. Wilayah:** Milik siapa, dan seberapa jauh? | **III. Areas:** Whose is it, and how far? |
| 7 | [Menyederhanakan batas tanpa celah](id/07-simplifying-borders.ipynb) | [Simplifying borders without gaps](en/07-simplifying-borders.ipynb) |
| 8 | [Tempat terjauh dari laut](id/08-most-inland-place.ipynb) | [The most inland place](en/08-most-inland-place.ipynb) |
| | **IV. Permukaan:** Setinggi apa, ke arah mana, dan seberapa banyak? | **IV. Surfaces:** How high, which way, and how much? |
| 9 | [Relief dengan garis profil](id/09-relief-with-profile-lines.ipynb) | [Relief drawn with profile lines](en/09-relief-with-profile-lines.ipynb) |
| 10 | [Garis kontur dengan terang dan bayangan](id/10-contour-lines-with-light-and-shade.ipynb) | [Contour lines with light and shade](en/10-contour-lines-with-light-and-shade.ipynb) |
| 11 | [Perintah medan untuk data lain](id/11-terrain-commands-for-other-data.ipynb) | [Terrain commands for other data](en/11-terrain-commands-for-other-data.ipynb) |
| 12 | [Apa yang terlihat dari puncak](id/12-visible-from-a-summit.ipynb) | [What is visible from a summit](en/12-visible-from-a-summit.ipynb) |
| 13 | [Kapan hujan memuncak](id/13-when-the-rain-peaks.ipynb) | [When the rain peaks](en/13-when-the-rain-peaks.ipynb) |
| | **V. Dulu dan kini:** Apa yang berubah? | **V. Then and now:** What has changed? |
| 14 | [Membandingkan peta lama dan citra satelit](id/14-old-map-and-satellite-images.ipynb) | [An old map and satellite images compared](en/14-old-map-and-satellite-images.ipynb) |
| | **VI. Keputusan:** Apa artinya bagi manusia? | **VI. Decisions:** What does it mean for people? |
| 15 | [Waktu berjalan ke tempat aman saat tsunami](id/15-tsunami-walking-times.ipynb) | [Walking times to safety in a tsunami](en/15-tsunami-walking-times.ipynb) |
| | **VII. Mengulang dan membagikan:** Bagaimana pekerjaan ini diulang dan dibagikan? | **VII. Repeating and sharing:** How can the work be repeated and shared? |
| 16 | [Mengulang dan membagikan pekerjaan](id/16-repeating-and-sharing.ipynb) | [Repeating and sharing the work](en/16-repeating-and-sharing.ipynb) |
| 17 | [Lembar peta yang lengkap](id/17-complete-map-sheet.ipynb) | [A complete map sheet](en/17-complete-map-sheet.ipynb) |

## Untuk siapa

Pemula, dan orang yang sudah memakai GDAL dan ingin memakainya untuk lebih banyak hal. Pengalaman dengan GDAL, SQL, atau
Python tidak diperlukan: Bab 0 dimulai dengan satu perintah dan satu file. Bab itu juga berisi 166 kasus sehari-hari, yang dapat
dipakai sebagai koleksi oleh pembaca yang sudah mengenal GDAL. Setiap bab melanjutkan pertanyaan dari bab sebelumnya, tetapi
memiliki datanya sendiri, sehingga Anda dapat mulai dari bab mana pun.

## Cakupan dan batasannya

- **Tutorial tentang GDAL di baris perintah, bukan panduan ilmu gempa bumi, iklim, atau tsunami.** Petanya hanya contoh. Peta
  itu bukan untuk navigasi, dan bukan untuk keputusan tentang keselamatan, dan batas wilayahnya disederhanakan untuk digambar.
- **GDAL sebagai inti, bukan satu-satunya.** Bab-babnya memakai 69 perintah dari program `gdal` yang lebih baru, yang masih
  bersifat sementara, sembilan program klasik, misalnya `ogr2ogr` dan `gdalwarp`, dan 54 fungsi SQL spasial (halaman sumber,
  baris L164). SQLite dan SpatiaLite menjawab kuerinya, PROJ menghitung proyeksinya, dan GEOS menghitung dengan bentuk. Python
  dan Jupyter hanya menjalankan barisnya dan memeriksa hasilnya.
- **Baris yang sama di setiap shell.** Barisnya ditulis agar berjalan tanpa perubahan di bash, zsh, PowerShell, dan cmd. Jika
  tidak memungkinkan, misalnya untuk perulangan, setiap shell memiliki versinya sendiri.

## Menjalankan bab-bab

1. **Buat *clone* repositori ini.** Ukurannya kurang dari 300 MB, termasuk gambar di bab-babnya dan folder `sample-data`.
2. **Buat environment:** `conda env create -f environment.yml` (environment `gdal-oneliners`, dengan GDAL 3.12 dari
   conda-forge). [Bab 0](id/00-one-command-one-file.ipynb) menjelaskan langkah ini.
3. **Pilih folder kerja, jika perlu.** Notebook menulis ke folder `gdal-oneliners` di folder *home* Anda. Isi variabel
   environment `GDAL_ONELINERS` untuk memakai folder lain. Simpan folder itu di luar folder yang disinkronkan layanan cloud
   (OneDrive, Dropbox): beberapa bab menulis beberapa ratus megabyte, dan Bab 17 sekitar 1 GB.
4. **Buka notebook di `id/` atau `en/`** dengan kernel environment tersebut, atau tempelkan barisnya ke terminal. Setiap bab
   dibuka dengan "Sekilas" (apa yang dibangun, apa yang diperlukan, berapa lama waktunya) dan diakhiri dengan checkpoint yang
   berhenti dengan galat jika hasilnya tidak sesuai dengan yang diharapkan.

Notebook disimpan bersama keluaran dari eksekusi penulis; menjalankannya akan mengganti keluaran itu dengan keluaran Anda.

Barisnya diuji di Windows 11 dengan GDAL 3.12.3, di cmd, Windows PowerShell 5.1, PowerShell 7, dan Git Bash. Untuk bash dan zsh
di Linux, hanya teks barisnya yang diuji. GDAL sendiri belum dijalankan di Linux atau macOS, dan `environment.yml` belum pernah
dipakai untuk pemasangan baru.

## Data

Sebagian besar bab membaca data publik langsung dari web, tanpa akun. File-file kecil untuk setiap bab, dan salinan banyak file
yang lebih besar, ada di [`sample-data`](sample-data). Bab 0, 2, 7, dan 13 tidak memerlukan unduhan sama sekali.
[Bab 1](id/01-other-side-of-the-earth.ipynb), bagian 9, memuat daftar semua unduhan beserta ukurannya, dan menunjukkan cara
bekerja tanpa koneksi.

## Asal angka-angka

Setiap angka dalam bab berasal dari keluaran sel di bab yang sama atau dari satu baris [`ledger.md`](ledger.md), yang
diterbitkan sebagai halaman sumber di situs. Setiap baris menyebutkan bagaimana sebuah fakta diukur, atau di mana dan kapan
fakta itu dibaca; "L164" di atas adalah salah satu baris tabel itu.

## Susunan repositori

| Lokasi | Isi |
|---|---|
| `en/`, `id/` | bab-bab sebagai notebook beserta keluarannya, dan halaman beranda, dalam bahasa Inggris dan bahasa Indonesia |
| `sample-data/` | file-file kecil yang dipakai bab-babnya, satu folder untuk setiap bab |
| `tutorial.yml` | judul, bagian, dan urutan bab dalam kedua bahasa; menu dan tabel bab dibangun dari file ini |
| `ledger.md` | daftar sumber: setiap fakta yang diukur atau dikutip |
| `environment.yml` | environment conda |
| `src/oneline.py` | menjalankan baris perintah di sebuah sel notebook tanpa perubahan di shell komputer Anda |
| `tools/` | pembangunan dan pemeriksaan situs, pengujian baris di setiap shell, pemeriksaan warna dan gambar, terjemahan, dan skrip yang mengukur angka-angka di daftar sumber |
| `_quarto.yml`, `index.qmd`, `assets/` | situs web, dengan struktur dan gaya [osgeo.id](https://osgeo.id/) |
| `.github/` | workflow yang membangun dan menerbitkan situs |

Situs dibangun oleh GitHub Actions dengan [Quarto](https://quarto.org/) dan Python dengan pyyaml, jupyter, dan nbformat: notebook sudah berisi
keluarannya, sehingga penerbitan tidak memerlukan GDAL maupun data. Untuk membangunnya sendiri: `python tools/site.py render`
(tambahkan `--outside <folder>` jika repositori berada di folder yang disinkronkan layanan cloud).

## Berkontribusi

Koreksi, bab baru, dan terjemahan sangat diterima: lihat [CONTRIBUTING.id.md](CONTRIBUTING.id.md). Pertanyaan dan koreksi:
[issues](https://github.com/osgeoid/gdal-oneliners/issues).

## Lisensi dan sitasi

Kode berlisensi [Mozilla Public License 2.0](LICENSE); teks dan gambar berlisensi [CC BY 4.0](LICENSE-CONTENT.md), kecuali peta
bintang di Bab 3, yang berlisensi CC BY-SA 4.0. Data mengikuti ketentuannya masing-masing, yang tercantum di
[LICENSE-CONTENT.md](LICENSE-CONTENT.md) dan di daftar sumber. Untuk mengutip tutorial ini, gunakan
[CITATION.cff](CITATION.cff) ("Cite this repository" di GitHub).

Dikelola oleh Benny Istanto untuk OSGeo Indonesia.
