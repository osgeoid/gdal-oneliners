#!/bin/sh
# go to the folder of this file
cd "$(dirname "$0")" || exit 1
# make a new picture; the old one stays until the new one is complete
if gdal raster convert today.gdalg.json new.jpg --overwrite --quiet
then
  mv new.jpg today.jpg
  echo "$(date) new picture" >> morning.log
else
  echo "$(date) FAILED, the old picture stays" >> morning.log
  exit 1
fi
