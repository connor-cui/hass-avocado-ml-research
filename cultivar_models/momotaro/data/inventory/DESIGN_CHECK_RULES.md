# Rules for Phase 1 design-check subagents (Momotaro arm)

Read first: `SEARCH_AGENT_RULES.md` (same folder): its information rules bind you too. Cultivar group:
`../../docs/momotaro_cultivar_group.md` (rule R1 needs Takii as breeder, so record any stated seed source).

## Reading
- Read open web pages and open PDFs with your fetch tool (reading only). Do not save PDFs or figures to disk with
  curl or similar, do not bypass logins, paywalls or bot checks; record "paywalled" or "inaccessible".
- Read Materials and Methods, figure and table captions, and axis labels only. Do not describe what the plotted
  data look like.

## Report per record (design facts only; "unclear" if not stated)
cultivar_as_given; seed_source (company, if stated); institutions (all affiliations) and corresponding author;
detached_postharvest (yes/no); treatment arms (names); untreated_air_control (yes/no/unclear); for EACH untreated
air-control ethylene series: temperature_C, start_stage (harvest stage at time 0), n_ethylene_timepoints (a count of
plotted or tabulated sampling times on one storage-time axis), span_days, interval, ethylene_type (rate / cumulative /
both), units, weight_basis (fresh/dry/per fruit), n_fruit_per_point, error_bar_type (SD/SE/none/unclear),
enclosure (static jar/flow-through/other, and sealing time), figure_or_table_id; colour_metric; RH; same fruit or
experiment as another paper (and which); access; licence (Crossref license field or the publisher page).

## Never
values, axis ranges, curve shapes, peak days, trends, comparisons between arms, statistics, conclusions, abstract
sentences, or words like rose, peaked, increased, delayed, suppressed, "no climacteric" about any series.

## Output
UTF-8 CSV `design_<X>.csv` in this folder, one row per untreated air-control series (or one row per record with
no such series), columns:
rec_ids, paper, doi_or_url, cultivar_as_given, seed_source, institutions, corresponding_author, detached_postharvest,
treatment_arms, untreated_air_control, series_label, temperature_C, start_stage, n_ethylene_timepoints, span_days,
interval, ethylene_type, units, weight_basis, n_fruit_per_point, error_bar_type, enclosure, figure_or_table_id,
colour_metric, rh, same_experiment_as, access, licence, what_you_read, notes_design_only
Append rows after each paper so partial work survives. Stop after about 60 tool calls.
