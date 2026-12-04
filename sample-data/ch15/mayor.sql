with
  -- how many people of each village are how far from safety, for my three ideas of "safe"
  way as (
    select cast(band_6 as integer) village, j.key safe, cast(j.value as integer) m, sum(band_1) n
    from cell, json_each(json_array(band_3, band_4, band_5)) j
    where band_1 > 0 and band_2 > -9000 and band_6 > 0 group by 1, 2, 3),
  -- the people who do not make it, for each village in each of the 27 worlds
  world as (
    select village, 9*safe + 3*s.key + t.key world, sum(case when m*1.4 > s.value*60*t.value then n else 0 end) n
    from way, json_each(json_array(0.9, 1.1, 1.5)) s, json_each(json_array(5, 15, 25)) t group by 1, 2),
  -- the place of the village in the list of its world
  list as (
    select *, rank() over (partition by world order by n desc) place from world)
select v.name, v.district,
  cast(min(n) as integer) lowest,
  cast(max(case when world = 13 then n end) as integer) middle,
  cast(max(n) as integer) highest,
  sum(place <= 10 and n > 0) in_top_10,
  v.geom
from list join village v on v.fid = list.village
group by v.fid order by in_top_10 desc, middle desc
