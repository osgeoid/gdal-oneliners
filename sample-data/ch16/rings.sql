select
  -- 31 for the newest earthquake, and one less for each day before it
  31 - (last - time) / 86400000.0 fresh,
  -- a ring: the edge of a circle, made 0.024 degrees wide, and wider for the strong ones
  st_buffer(st_exteriorring(st_buffer(geometry, value * size, 16)), 0.012 + 0.004 * (mag - 4)) geom
from
  (select mag, time, geometry, max(time) over () last, 0.22 * pow(1.75, mag - 4) size from quakes),
  json_each(json_array(0.2, 0.4, 0.6, 0.8, 1, 1.2, 1.4, 1.6))
-- magnitude 4 has two rings, and each magnitude more has about two more
where value <= 0.4 + (mag - 4) * 0.45
order by time, value
