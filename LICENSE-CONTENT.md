# Licence of the tutorial text and figures

The code in this repository (the code cells of the chapters, `tools/`, `assets/*.lua` and the other
scripts) is under the Mozilla Public License 2.0 in [`LICENSE`](LICENSE).

The text of the chapters and pages, and the figures they contain, are under the
**Creative Commons Attribution 4.0 International licence (CC BY 4.0)**: you may share and adapt them for
any purpose, provided you give appropriate credit, link to the licence and say whether you made changes.

- Summary: <https://creativecommons.org/licenses/by/4.0/>
- Full legal text: <https://creativecommons.org/licenses/by/4.0/legalcode>

Suggested credit: "From *One Line, One Map* by OSGeo Indonesia, https://osgeo.id/gdal-oneliners/,
CC BY 4.0."

The OSGeo Indonesia logo and emblem in `assets/brand/` and the fonts in `assets/fonts/` are not covered
by either licence: the fonts keep their own licences (the `OFL-*.txt` files next to them), and the logo
belongs to OSGeo Indonesia.

Exception: the star maps in Chapter 3 are made from the [HYG catalogue](https://codeberg.org/astronexus/hyg) v4.4 by
astronexus, which is under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Those pictures are under the same
licence, CC BY-SA 4.0.

`sample-data/ch17/letters.gpkg.zip` holds letters made from two fonts under the SIL Open Font License 1.1 and stays under that licence. The texts are in
the `OFL-*.txt` files next to it. The copies of data in `sample-data` (`usgs.gpkg.zip`, `offline_data.gpkg.zip`, `offline_relief.tif`) come from public sources
that allow it: see the source ledger, L32, L41 and L58, and Natural Earth's public domain.

`sample-data/ch07/districts.gpkg.zip` is made from the administrative boundaries of Badan Pusat Statistik (BPS) that OCHA publishes on the
[Humanitarian Data Exchange](https://data.humdata.org/dataset/cod-ab-idn) under [CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/). It was changed: projected,
repaired, simplified and reduced to three columns. Chapter 7 shows the commands.

`sample-data/ch08/indonesia.gpkg.zip` is the same data, with all districts joined into one shape and simplified further, under the same licence. `sample-data/ch08/airports.csv` is
an extract of the public domain list of [OurAirports](https://ourairports.com/data/).

In `sample-data/ch09`, `people.tif` is made from [WorldPop](https://www.worldpop.org/) estimates for 2025 (R2025A v1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), cut out and put on another grid.
`offline_java.tif` is a part of ETOPO 2022 (ledger L58). `offline_semeru.tif` and `offline_swath.tif` are produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH
2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. They were projected and rounded to metres.

In `sample-data/ch10`, `people.tif` is the same file as in `sample-data/ch09` (WorldPop, CC BY 4.0), and `offline_bali.tif` is produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and
© Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. It was projected and rounded.

In `sample-data/ch00`, `west.tif` and `east.tif` are produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and
ESA; all rights reserved. They were cut out, averaged to larger cells and rounded to metres. `districts.gpkg` is a part of `sample-data/ch07/districts.gpkg.zip`, in degrees, under the same licence (CC BY 3.0 IGO).

`sample-data/ch03/bright.csv` is an extract of the HYG catalogue v4.4 and stays under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). `sample-data/ch05/season.csv` is an extract of IBTrACS
(ledger L41).

Also in `sample-data/ch00`: `towns.csv` is an extract of [GeoNames](https://www.geonames.org/) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). `scene.tif` contains modified Copernicus Sentinel data 2021. `rain.nc` is cut
from CHIRPS v3.0 (Climate Hazards Center, UC Santa Barbara, CC BY 4.0) and rounded to millimetres. `sea.h5` is cut from CoralTemp v3.1 (NOAA Coral Reef Watch, free use with credit).

In `sample-data/ch11`, `alas.jpg` is a photograph of a batik of the Nationaal Museum van Wereldculturen (RV-847-100), in the public domain. `indonesia.gpkg.zip` and `airports.csv` are the files of `sample-data/ch08`. `letters.gpkg.zip` is a part of
`sample-data/ch17/letters.gpkg.zip` and stays under the SIL Open Font License 1.1. `offline_borneo.tif` is cut from CHIRPS v3.0 (CC BY 4.0), and `sst.tif` from CoralTemp v3.1 (NOAA Coral Reef Watch). `offline_cover.tif` is © ESA WorldCover project 2021,
contains modified Copernicus Sentinel data (2021) processed by the ESA WorldCover consortium, CC BY 4.0.

In `sample-data/ch13`, `dekads.tif` holds averages of CHIRPS v3.0 (Climate Hazards Center, UC Santa Barbara, CC BY 4.0), see the ledger, L106. The places in `cities.csv` are from Natural Earth (public domain), and
`letters.gpkg.zip` is the file of `sample-data/ch11` under the SIL Open Font License 1.1.

In `sample-data/ch02`, `world.tif` is made from ETOPO1 (Amante and Eakins 2009, NOAA; free use and redistribution, ledger L111), and `land.geojson` from [Natural Earth](https://www.naturalearthdata.com/) (public domain).

New in `sample-data/ch00`: `scan.jpg` is a piece of a map of the U. S. Army Map Service, in the public domain, from [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Map_of_Lake_Toba.jpg) (ledger L117). `before.tif` contains modified Copernicus
Sentinel data 2018. `sea360.tif` is made from CoralTemp v3.1 (NOAA Coral Reef Watch, free use with credit). `samples.csv` has heights from `toba.tif` of the chapter, so the notice on Copernicus WorldDEM-30 above is also valid for it.
The small broken files were made for the chapter.

In `sample-data/ch12`, `offline_relief.tif` is a part of ETOPO 2022 (ledger L58, L123). `offline_bali.tif` is produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. `towns.csv` and `summits.csv` are extracts of [GeoNames](https://www.geonames.org/) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).

In `sample-data/ch14`, `toba_map.jpg` is a map of the U. S. Army Map Service, in the public domain, joined by the user Geoethno, from [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Map_of_Lake_Toba.jpg) (ledger L117). `crossings.csv` was measured in it. `today.tif`, `years.tif`, `offline_days.tif` and `offline_strip.tif` contain modified Copernicus Sentinel data 2018 to 2026 (ledger L95). `offline_relief.tif` is produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. `offline_visits.csv` is an answer of Earth Search by Element 84.

In `sample-data/ch15`, `people.tif` is a part of [WorldPop](https://www.worldpop.org/) 2025, R2025A ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), ledger L79); cells without people were changed from "no data" to 0. `offline_ground.tif` is a part of [DeltaDTM](https://doi.org/10.4121/21997565) v1.1 by M. Pronk and others (CC BY 4.0, ledger L142), in other cells. `spots.csv` was read from it. `offline_roofs.tif`, and the base of DeltaDTM, are produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. `villages.gpkg` is an extract of the boundaries of BPS on [HDX](https://data.humdata.org/dataset/cod-ab-idn) ([CC BY-IGO](https://creativecommons.org/licenses/by/3.0/igo/), ledger L66), simplified. `shelters.csv` is Table 2 of Muhammad and others, 2017, [doi:10.5194/nhess-17-2245-2017](https://doi.org/10.5194/nhess-17-2245-2017) ([CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)), with shorter names.

In `sample-data/ch16`, `relief.tif` is made from ETOPO 2022 (NOAA, CC0 1.0, ledger L58), in larger cells. `quakes.csv` and `offline_november.geojson` are from the [earthquake catalogue of the U.S. Geological Survey](https://earthquake.usgs.gov/fdsnws/event/1/) (public domain). `offline_volcanoes.csv` is an extract of Volcanoes of the World v. 5.4.0 by the Global Volcanism Program, distributed by the Smithsonian Institution, compiled by E. Venzke, [doi:10.5479/si.GVP.VOTW5-2026.5.4](https://doi.org/10.5479/si.GVP.VOTW5-2026.5.4) (ledger L161). `offline_wall.tif` is produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. `minutes.tif`, `villages.gpkg` and `shelters.csv` are results and copies of Chapter 15, with the sources of `sample-data/ch15`. `assets/ch16-web.jpg` shows a street map © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL.
