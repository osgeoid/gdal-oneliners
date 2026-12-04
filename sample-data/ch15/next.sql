insert into shelter (id, name, places, x, y)
with
  -- people who are still too far from every building in the table (707 m = 15 minutes of walking)
  alone as materialized (
    select * from far f where not exists (
      select 1 from shelter s where (s.x-f.x)*(s.x-f.x)+(s.y-f.y)*(s.y-f.y) < 707*707)),
  -- for each of their places: how many of them would reach a building that stands here?
  here as (
    select a.x, a.y, sum(b.people) people
    from alone a join alone b on (a.x-b.x)*(a.x-b.x)+(a.y-b.y)*(a.y-b.y) < 707*707
    group by a.fid)
select (select max(id)+1 from shelter), 'new', cast(people as integer), x, y
from here order by people desc limit 1
