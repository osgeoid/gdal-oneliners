select n, buildmbr(week, row, week + 0.86, row + 0.86) geom
from (
  select n,
    -- the column: weeks since the Monday before the first day of the strip
    cast((julianday(day) - julianday(first, 'weekday 0', '-6 days')) / 7 as integer) week,
    -- the row: Monday is 0 and Sunday is 6; each year is 8.5 rows lower
    -((strftime('%w', day) + 6) % 7) - 8.5 * year row
  from (
    -- all days of three years, also those without a file
    with recursive calendar(day) as (
      select '2023-12-01' union all select date(day, '+1 day') from calendar where day < '2026-11-30')
    select calendar.day day, count(back.day) n,
      strftime('%Y', calendar.day, '+1 month') - 2024 year,
      (strftime('%Y', calendar.day, '+1 month') - 1) || '-12-01' first
    from calendar left join back on back.day = calendar.day group by calendar.day))
