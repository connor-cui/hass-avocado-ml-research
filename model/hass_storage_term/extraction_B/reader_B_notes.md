# Reader B notes

Tools: the PDFs were read with pdfplumber/pypdfium2 in a scratch venv under D:/hass_research_tmp/extract_B/
(the .venv_dl named in the brief has no PDF library, and I did not change it). Page images and scratch files are
also kept there.

## Dixon2008 (Dixon et al., NZAGA Annual Research Report Vol 8: 111-122)

- Source: Table 1, "Ripening time of late season 'Hass' avocado fruit stored for 14 or 28 days at low temperatures
  after harvest in February and April." I read it from a 4x render of page 3, because text.txt scrambles this table.
  All 44 cells are clear (2 harvests x 2 orchards x (1 non-stored + 5 temperatures x 2 durations)).
- Endpoint definition: the paper gives no numeric criterion. The only statement is that fruit, "once eating ripe were
  assessed for internal disorders according to the Avocado Industry Council Fruit Assessment Manual". Ripening was
  at 19.5 +/- 1 C, 65 +/- 5% RH. Storage was 1-5 C +/- 0.5 C, 85 +/- 5% RH, in cabinets (normal air, so air_yes_no = yes).
- value_days: the table says "Ripening time (days)". The methods describe storage "before removal to 19.5 C ... for
  ripening", so I read ripening time as days at 19.5 C after removal. The paper does not say this in so many words.
  Non-stored controls were "ripened at 19.5 C, immediately after harvest", so for them days from ripening start =
  days from harvest.
- Lot labels: orchardA/orchardB as in the paper ("Orchard A", "Orchard B"). Feb = harvest 9/2/2007 (methods say
  8-9/2/2007). Apr = 27/4/2007 (methods say 26-27/4/2007).
- Non-stored values sit in the 14-day columns of Table 1 under A and B. There is one non-stored control per orchard
  per harvest, so I wrote one row per lot (it is not repeated for 28 d).
- Tukey letters (a, b, ac ...) are dropped from value_days and kept verbatim in the note. I did not use the "Average" row.
- rh_pct is blank for Dixon, because that column is meant for the UVG runs. The RH values are in the note text.
- Censoring: means only, all reported, so none are censored.

## VazquezLopez2022 (Agrociencia 56(4), MAP)

- Arms: REF-8 (8 C refrigeration in air) is the only normal-air cold arm. MAP-8 (8 C in passive-MAP AG Fresh bags) is
  recorded with air_yes_no = no. The never-stored row is the paper's own control: "Fruits with zero days of storage
  plus two, four, and six days of post-storage ripening are the control for RT" (stated in the pH section; the same
  design is used for firmness). I excluded RT-21 storage arms (8 and 16 d at 21 C, then PSR at 21 C), because that
  is not cold storage.
- Post-storage ripening (PSR) data exist: 0, 2, 4 and 6 d at 21 C in air after 8, 16, 24 and 32 d storage.
- Endpoint: the paper states no ripe criterion as a firmness value, so I used the task default of mean firmness
  first <= 15 N, linearly interpolated between sampling days. Firmness units: N, the "maximum compression force"
  with an 11 mm spherical tip, 5 mm deformation at 50 mm/min (Chatillon DFE 100). The figure LSD is 12 N.
- Figure 1 reading: the figure is vector graphics, so I took bar tops and marker centres from the PDF drawing
  coordinates. The axis was calibrated from the plot frame (0 N at the bottom, 100 N at the top). This still counts
  as a figure reading, so each row is labelled "figure 1, read by eye". Checks against numbers stated in the text all
  agree to about 0.1 N or 0.1%: initial firmness 96.6 / 86.5 / 93.7 N; retention at day 16 of 32.6% (REF) and 87.2%
  (MAP); retention at day 32 of 9.5% (REF) and 78.2% (MAP); MAP-21PSR 60.3% at day 34; REF-21PSR 8.4% at day 34.
- Day-0 point of each PSR series: the storage-curve marker at that storage day (end of storage = start of PSR).
  For never-stored fruit, the day-0 value is the RT-21 initial firmness.
- Judgement calls:
  - REF 24 d: firmness at removal is just above 15 N, so the interpolated value is a small fraction of a day. It is
    very sensitive to the threshold and to the reading. Not censored.
  - REF 32 d: firmness was already below 15 N at removal, so censored = yes, value_days = 0, "ripe at removal".
  - Never-stored: the fruit fall from about 97 N to about 5 N between PSR 0 and 2 d. The interpolated crossing is
    therefore poorly constrained (any time between 0 and 2 d fits the data).
  - Each PSR sampling day is a separate destructive sample of fruit (18 fruit per time). The curves are not
    monotone in every case (e.g. small rises at later PSR days). I used the first crossing.
- RH during storage and PSR is not reported, so rh_pct is blank.

## RodriguezAlarcon2021 (UVG thesis)

- The two folders contain byte-identical PDFs (same SHA-256), so they count as one source. The thesis is
  153 PDF pages; printed page number = PDF page - 11.
- Design (sec. 6.2-6.3, Cuadro 1): a 3^3 full factorial of 27 runs. Factors: temperature 4 / 10 / 22 C (codes -1 / 0 / 2),
  RH 75 / 85 / 95 % (codes -1 / 0 / 1), drop height 0.25 / 0.50 / 1.00 m (codes -1 / 0 / 2). There were 28 fruit per
  run, held at constant conditions from harvest day. Every other day, 2 fruit per run were tested destructively for
  "aproximadamente 26 dias o hasta que los aguacates ya no contaban con las caracteristicas aceptables de exportacion".
  There is no separate storage-then-ripening step, so storage_days = 0 and ripening_T_C = run temperature.
- Endpoint definition (sec. 7.4, p. 61): "se establecio como limite maximo de calidad el valor 3 de la cartilla de color
  externo (Figura 10), ya que a partir de ese valor el aguacate no cuenta con las caracteristicas de calidad deseadas
  en la exportacion." Other rejection criteria are also stated: firmness "menor a 13 Kg" (sec. 7.1) and weight loss
  "mayor al 10%". The general rule was testing "hasta que el fruto perdiera minimo una de las caracteristicas de
  calidad evaluadas". The glossary defines vida util as the period in which the fruit keeps a predetermined level
  of quality.
- How value_days was set (judgement call): the thesis computes its own vida util only for the nine 95% RH runs, from
  linear colour-vs-day trend lines (Figs 44-52). No vida util is computed for the 75% and 85% runs. To use one rule
  for all 27 runs, value_days = the first sampling day on which the mean external colour of the 2 sampled fruit
  is >= 3, taken from annex Cuadro 14 and not interpolated. Each note also gives:
  (a) the previous sampling day, so the true crossing lies in (previous, value];
  (b) the first day any single fruit reached colour 3;
  (c) the first day any rejection criterion was met (mean colour >= 3, mean firmness < 13 kg, or mean weight loss > 10%);
  (d) for 95% RH runs, the thesis's own vida util = (3 - intercept) / slope from the trend-line equation printed in
      Figs 44-52. I checked these against the log10(vida util) points in Figs 26-28 and they agree, which confirms that
      this is how the thesis got its values.
  Where (d) differs from the annex day, the thesis's figure points do not match its own annex table. Example:
  Fig 50 (4 C, 1.00 m, 95%) puts colour 3 at day 20, but the annex reaches 3/3 at day 14. Figs 44/45 and 50/51 are
  exact duplicates of each other (same points and equation for 4 C and 10 C). If the thesis's own number is preferred
  for the 95% rows, use the value in the note.
- Censoring: no run is censored. Every run reached mean colour >= 3 by its last observation. The 4 C / 75% /
  0.25 m run only reached it on day 26, the last sampling day.
- Data anomaly: in Cuadro 14, the day-26 rows for all 22 C runs are exact copies of the matching 10 C day-26 rows
  (same colour and firmness values). Cuadro 13 has NA weight data for those rows, and the 22 C runs otherwise end by
  day 10-22. I treated the 22 C day-26 rows as transcription errors and ignored them. This changes none of the
  endpoint days.
- Annex values like ">13" in the firmness column mean the reading was above the penetrometer's 13 kg capacity
  (sec. 7.1). For the composite criterion I counted ">13" as just above 13 and "<x" as just below x.
- Harvest date (lot_id): runs were done in four groups (6 runs on 8 Aug, 6 on 5 Sep, 6 on 3 Oct, 9 on 31 Oct; year not
  given in the text I read). The run-to-date assignment is not stated, so lot_id = all. However, the day-0 annex
  values (CO2 and dry matter for replicates 1 and 2) form exactly four identical signatures of sizes 6/6/6/9. By
  count, the 9-run group (CO2 1937/1948 ppm, DM 21/24%) must be the 31 Oct harvest: runs 10 C x 75% x all three drops;
  10 C x 85% x 0.25 and 0.50 m; 10 C x 95% x 0.50 m; 22 C x 75% x 0.50 m; 22 C x 95% x 0.50 and 1.00 m. The three
  6-run groups cannot be matched to dates. I put each run's signature in its note.
- The first 6 runs had dry matter below 21% (sec. 7). Which runs those were cannot be determined beyond the batch
  signatures above.
- Checking the extraction: the annex text layer was parsed (756 rows each for Cuadro 13 and 14). I compared one page
  (PDF p. 138) visually against the rendered image and it matched.
