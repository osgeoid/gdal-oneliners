@echo off
rem go to the folder of this file
cd /d "%~dp0"
rem make a new picture; the old one stays until the new one is complete
gdal raster convert today.gdalg.json new.jpg --overwrite --quiet
if errorlevel 1 (
  echo %date% %time% FAILED, the old picture stays >> morning.log
  exit /b 1
)
move /y new.jpg today.jpg >nul
echo %date% %time% new picture >> morning.log
