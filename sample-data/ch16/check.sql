select format, count(*) villages,
  max(1000 * hausdorffdistance(a.geom, b.geom)) moved_mm,
  sum(st_npoints(b.geom)) - sum(st_npoints(a.geom)) points_more,
  sum(a.remark is not b.remark) remarks_changed
from home a join (
  select 'fgb' format, name, remark, geom from fgb union all
  select 'geojson', name, remark, geom from geojson union all
  select 'kml', name, remark, geom from kml union all
  select 'shp', name, remark, geom from shp) b on a.name = b.name
group by format
