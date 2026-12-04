# One Line, One Map

A tutorial by [OSGeo Indonesia](https://osgeo.id/) that makes maps with **GDAL and OGR from the command line**, for raster
and vector data. Each chapter starts from a question, answers it with one line where GDAL allows it and a few where it does
not, and then uses the same method for other questions and other data. The axes of the maps are not only longitude and
latitude, but also depth, clock time, distance or positions in the night sky, and GDAL itself draws the pictures.
Bahasa Indonesia: [README.id.md](README.id.md).

**Read it at [osgeo.id/gdal-oneliners](https://osgeo.id/gdal-oneliners/)**, in English or Bahasa Indonesia.

| | Chapter | Bab |
|---|---|---|
| | **Introduction and examples:** How do I ...? | **Pengantar dan contoh:** Bagaimana caranya ...? |
| 0 | [One command, one file](en/00-one-command-one-file.ipynb) | [Satu perintah, satu file](id/00-one-command-one-file.ipynb) |
| | **I. Places:** Where? | **I. Tempat:** Di mana? |
| 1 | [The other side of the Earth](en/01-other-side-of-the-earth.ipynb) | [Sisi lain Bumi](id/01-other-side-of-the-earth.ipynb) |
| 2 | [Choosing a map projection](en/02-choosing-a-map-projection.ipynb) | [Memilih proyeksi peta](id/02-choosing-a-map-projection.ipynb) |
| 3 | [Maps of the night sky](en/03-maps-of-the-night-sky.ipynb) | [Peta langit malam](id/03-maps-of-the-night-sky.ipynb) |
| 4 | [Earthquakes by depth](en/04-earthquakes-by-depth.ipynb) | [Gempa bumi menurut kedalaman](id/04-earthquakes-by-depth.ipynb) |
| | **II. Paths:** When, and where next? | **II. Lintasan:** Kapan, dan ke mana berikutnya? |
| 5 | [Storm tracks from points](en/05-storm-tracks-from-points.ipynb) | [Lintasan badai dari titik](id/05-storm-tracks-from-points.ipynb) |
| 6 | [Graphs and maps from a bus timetable](en/06-graphs-and-maps-from-a-timetable.ipynb) | [Grafik dan peta dari jadwal bus](id/06-graphs-and-maps-from-a-timetable.ipynb) |
| | **III. Areas:** Whose is it, and how far? | **III. Wilayah:** Milik siapa, dan seberapa jauh? |
| 7 | [Simplifying borders without gaps](en/07-simplifying-borders.ipynb) | [Menyederhanakan batas tanpa celah](id/07-simplifying-borders.ipynb) |
| 8 | [The most inland place](en/08-most-inland-place.ipynb) | [Tempat terjauh dari laut](id/08-most-inland-place.ipynb) |
| | **IV. Surfaces:** How high, which way, and how much? | **IV. Permukaan:** Setinggi apa, ke arah mana, dan seberapa banyak? |
| 9 | [Relief drawn with profile lines](en/09-relief-with-profile-lines.ipynb) | [Relief dengan garis profil](id/09-relief-with-profile-lines.ipynb) |
| 10 | [Contour lines with light and shade](en/10-contour-lines-with-light-and-shade.ipynb) | [Garis kontur dengan terang dan bayangan](id/10-contour-lines-with-light-and-shade.ipynb) |
| 11 | [Terrain commands for other data](en/11-terrain-commands-for-other-data.ipynb) | [Perintah medan untuk data lain](id/11-terrain-commands-for-other-data.ipynb) |
| 12 | [What is visible from a summit](en/12-visible-from-a-summit.ipynb) | [Apa yang terlihat dari puncak](id/12-visible-from-a-summit.ipynb) |
| 13 | [When the rain peaks](en/13-when-the-rain-peaks.ipynb) | [Kapan hujan memuncak](id/13-when-the-rain-peaks.ipynb) |
| | **V. Then and now:** What has changed? | **V. Dulu dan kini:** Apa yang berubah? |
| 14 | [An old map and satellite images compared](en/14-old-map-and-satellite-images.ipynb) | [Membandingkan peta lama dan citra satelit](id/14-old-map-and-satellite-images.ipynb) |
| | **VI. Decisions:** What does it mean for people? | **VI. Keputusan:** Apa artinya bagi manusia? |
| 15 | [Walking times to safety in a tsunami](en/15-tsunami-walking-times.ipynb) | [Waktu berjalan ke tempat aman saat tsunami](id/15-tsunami-walking-times.ipynb) |
| | **VII. Repeating and sharing:** How can the work be repeated and shared? | **VII. Mengulang dan membagikan:** Bagaimana pekerjaan ini diulang dan dibagikan? |
| 16 | [Repeating and sharing the work](en/16-repeating-and-sharing.ipynb) | [Mengulang dan membagikan pekerjaan](id/16-repeating-and-sharing.ipynb) |
| 17 | [A complete map sheet](en/17-complete-map-sheet.ipynb) | [Lembar peta yang lengkap](id/17-complete-map-sheet.ipynb) |

## Who it is for

Beginners, and people who already use GDAL and want to do more with it. No experience with GDAL, SQL or Python is needed:
Chapter 0 starts with one command and one file. It also holds 166 everyday cases, which readers who know GDAL can use as a
collection. Each chapter continues with a question from the one before, but has its own data, so you can start with any of
them.

## What it is, and is not

- **A tutorial about GDAL on the command line, not a guide to the science of earthquakes, climate or tsunamis.** The maps
  are examples. They are not for navigation, and not for decisions about safety, and the borders are simplified for drawing.
- **GDAL at the centre, not alone.** The chapters use 69 commands of the newer `gdal` program, which is still provisional,
  nine of the classic programs, such as `ogr2ogr` and `gdalwarp`, and 54 spatial SQL functions (sources page, row L164).
  SQLite and SpatiaLite answer the queries, PROJ calculates the projections, and GEOS calculates with shapes. Python and
  Jupyter only run the lines and check the results.
- **The same lines in every shell.** They are written to run unchanged in bash, zsh, PowerShell and cmd. Where that is not
  possible, as with loops, each shell has its own version.

## Running the chapters

1. **Clone the repository.** It takes less than 300 MB, with the pictures of the chapters and the folder `sample-data`.
2. **Create the environment:** `conda env create -f environment.yml` (environment `gdal-oneliners`, with GDAL 3.12 from
   conda-forge). [Chapter 0](en/00-one-command-one-file.ipynb) explains this step.
3. **Choose a working folder, if you want.** The notebooks write to the folder `gdal-oneliners` in your home folder. Set the
   environment variable `GDAL_ONELINERS` to use another one. Keep it outside any folder that a cloud client synchronises
   (OneDrive, Dropbox): some chapters write several hundred megabytes, and Chapter 17 about 1 GB.
4. **Open the notebooks in `en/` or `id/`** with that environment's kernel, or paste the lines into a terminal. Each chapter
   opens with "At a glance" (what it builds, what it needs, how long it took) and ends with a checkpoint that stops with an
   error if its results are not what the chapter expects.

The notebooks are stored with the outputs of the author's run; running them replaces those outputs with yours.

The lines were tested on Windows 11 with GDAL 3.12.3, in cmd, Windows PowerShell 5.1, PowerShell 7 and Git Bash. For bash and
zsh on Linux, only the text of the lines was tested. GDAL itself was not run on Linux or macOS yet, and `environment.yml` has
not been used for a new installation yet.

## Data

Most chapters read public data directly from the web, without an account. The small files of each chapter, and copies of many
of the larger ones, are in [`sample-data`](sample-data). Chapters 0, 2, 7 and 13 need no download at all.
[Chapter 1](en/01-other-side-of-the-earth.ipynb), section 9, lists all downloads with their sizes, and shows how to work
without a connection.

## Where the numbers come from

Every number in the chapters comes from a cell output in the same chapter or from a row of [`ledger.md`](ledger.md),
published as the sources page of the website. Each row says how a fact was measured, or where and when it was read;
"L164" above is a row of that table.

## Repository layout

| Path | What it holds |
|---|---|
| `en/`, `id/` | the chapters as notebooks with outputs, and the home pages, in English and Bahasa Indonesia |
| `sample-data/` | the small files that the chapters use, one folder for each chapter |
| `tutorial.yml` | chapter titles, parts and order in both languages; menus and chapter tables are built from it |
| `ledger.md` | the source ledger: every measured or cited fact |
| `environment.yml` | the conda environment |
| `src/oneline.py` | runs the command lines of a notebook cell unchanged in the shell of your computer |
| `tools/` | building and checking the website, testing the lines in every shell, checking colours and pictures, the translations, and scripts that measured numbers of the ledger |
| `_quarto.yml`, `index.qmd`, `assets/` | the website, in the structure and style of [osgeo.id](https://osgeo.id/) |
| `.github/` | the workflow that builds and publishes the website |

The website is built by GitHub Actions with [Quarto](https://quarto.org/) and Python with pyyaml, jupyter and nbformat: the notebooks already hold
their outputs, so publishing needs neither GDAL nor the data. To build it yourself: `python tools/site.py render` (add
`--outside <folder>` when the repository is in a cloud-synced folder).

## Contributing

Corrections, new chapters and translations are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Questions and corrections:
[issues](https://github.com/osgeoid/gdal-oneliners/issues).

## Licence and citation

Code under the [Mozilla Public License 2.0](LICENSE); text and figures under [CC BY 4.0](LICENSE-CONTENT.md), except the star
maps of Chapter 3, which are under CC BY-SA 4.0. The data keep their own terms, listed in
[LICENSE-CONTENT.md](LICENSE-CONTENT.md) and in the source ledger. To cite the tutorial, use [CITATION.cff](CITATION.cff)
("Cite this repository" on GitHub).

Maintained by Benny Istanto for OSGeo Indonesia.
