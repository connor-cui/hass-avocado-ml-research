# Extraction task for the sealed sources (value-free; given to each blind reader)

You extract numbers from three avocado papers. You do not see any model, prediction or other reader. Write one CSV
with exactly these columns:

`source_id, lot_id, endpoint_family, storage_T_C, storage_days, ripening_T_C, value_days, censored, air_yes_no, rh_pct, drop_m, note`

General rules
- One row per reported condition mean (per lot if lots are reported separately, otherwise `lot_id` = `all`).
- `value_days` = days after the fruit were moved to the ripening temperature until the endpoint. For fruit never
  stored, days from the start of ripening. Never days from harvest, unless the paper shows they are the same thing
  (then say so in `note`).
- `storage_days` = 0 and `storage_T_C` blank for fruit never stored. `air_yes_no` = yes for normal-air cold storage,
  no for modified/controlled atmosphere or coated/treated fruit, blank when unstored.
- `censored` = yes if the endpoint was not reached by the last observation (then put the last observed day in
  `value_days`), or if fruit were already at the endpoint at removal (`value_days` = 0, note "ripe at removal").
- If a value is read from a figure, write "figure N, read by eye" in `note`. Copy table values exactly.
- Quote the endpoint definition in `note` the first time it appears.

Source-specific rules
1. `Dixon2008` (folder D:/hass_ripening_db_sources/Dixon2008_lowtemplimits/): `endpoint_family` = eating_ripe (the
   paper's eating-ripe criterion). `lot_id` = orchard x harvest (e.g. `orchardA_Feb`), using the paper's labels.
   Include every storage temperature x duration and the non-stored control.
2. `VazquezLopez2022` (folder D:/hass_ripening_db_sources/VazquezLopez2022_Agrociencia_MAP/): include only arms
   stored in normal air at a cold temperature, plus fruit never stored, and only if the paper follows fruit at a
   ripening temperature after storage. `value_days` = days at the ripening temperature until mean firmness first
   reaches 15 N, or the paper's own ripe criterion if it states one (say which), linearly interpolated between
   sampling days. `endpoint_family` = eating_ripe. Give firmness units in `note`. If the paper only measures fruit at
   removal from storage and never ripens them afterwards, write one row with `note` = "no post-storage ripening data"
   and leave the numbers blank. Also record MAP arms with `air_yes_no` = no.
3. `RodriguezAlarcon2021` (folders D:/hass_ripening_db_sources/UVG_53587d79_prediccion/ and UVG_Guatemala_Hass/,
   Spanish): constant storage/ripening at 4, 10 and 22 C crossed with RH and drop height. One row per run:
   `storage_days` = 0, `ripening_T_C` = the run's temperature, `rh_pct` and `drop_m` filled. `value_days` = days to the
   thesis's export-acceptability (vida util / limite de aceptabilidad) limit; `endpoint_family` = shelf_life. `lot_id`
   = harvest date of that run if stated, otherwise `all`. Not reached within the observation window = censored.

Do not delete any file. Save only your own CSV and a short notes file to the folder you are given.
