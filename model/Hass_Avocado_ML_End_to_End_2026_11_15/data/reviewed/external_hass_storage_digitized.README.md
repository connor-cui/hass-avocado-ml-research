# Independent 'Hass' cold-storage ethylene data (external test set)

Collected 2026-11-23 for the declared external test (`results/ml_benchmark/EXTERNAL_TEST_DECLARATION.md`).
Search notes and rejected sources: `research_notes/Research-ready Hass cold storage/external_data_sources.md`.
**No value here was used to train, tune or select any model.**

| Study | Object | How obtained | Check |
|---|---|---|---|
| Meir S. et al. 1997, Postharvest Biol. Technol. 12:51–60, doi 10.1016/S0925-5214(97)00040-9 | Table 2, unwrapped (air) arms and unstored control: peak C2H4 (µL/kg/h) and time to peak (d) at 20 °C | Transcribed from the table | Re-read against the table image on 2026-11-23; all values match |
| Blakey R.J. 2011, PhD thesis, Univ. KwaZulu-Natal, Ch. 5 (hdl 10413/7893) | Table 13, pooled treatments, 28 d at 1 °C vs 5.5 °C, then 21 °C | Transcribed from the table | The thesis's units are inconsistent, so only the within-study 5.5 °C / 1 °C ratio is used |
| Zauberman G. & Fuchs Y. 1973, J. Amer. Soc. Hort. Sci. 98:477–480 | Fig. 1, air control (dash-dot): 6 °C for 15 d, then 20 °C (transfer on day 15 per the text) | Digitised; axis 0/50/100/150 at pixels 1625/1150/675/208 | Overlay check: all 5 points on the curve |
| Maré L. et al. 2002, SAAGA Yearbook 25:35–44 | Fig. 5, regular-air arm (filled circles): 5.5 °C for 18 d, then 20 °C | Digitised; 0 and 80 µL/kg/h at crop pixels 557 and 43 | Overlay within about 1.5 µL/kg/h |
| Ruiz-Aracil M.C. et al. 2024, Foods 13:2485, doi 10.3390/foods13162485 (CC BY) | Fig. 2B control: 5 °C for 0–35 d, each followed by 5 d at 20 °C | Digitised; right axis 0 at pixel 240, 4.19 px per µL/kg/h | Overlay: all 6 points on the markers |

Tolerance for digitised values is about ±3 µL/kg/h; peak days are read to ±0.5 d.
Exclusions decided before testing: modified-atmosphere, 1-MCP, GABA, CO2-shock and heat-treated arms (no model has those inputs).
