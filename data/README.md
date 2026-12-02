# Data and saved models

| Location | Use |
| --- | --- |
| [Experimental compilation](experimental/Ethylene_Data_Image_Data_Compilation.pdf) | Supplied experimental context |
| [Current curve/scenarios](synthetic/cherry_tomato_synthetic.csv) | Fitted curve and labeled local parameter scenarios |
| [Daily comparison](synthetic/cherry_tomato_daily_synthetic.csv) | Measured/model comparison |
| [Scenario envelope](synthetic/cherry_tomato_synthetic_scenario_envelope.csv) | Designed percentiles, not confidence intervals |
| [Earlier exports](synthetic/review) | Historical schemas and standalone bundles; keep separate from current outputs |
| [Augmented images](images/augmented) | 300 existing altered image copies |
| [AI model provenance](models/u2netp/provenance.json) | Cached weights, source, checksum and license |
| [Artifact catalog](metadata/artifact_catalog.json) | Current/historical schemas and provenance |
| [External sources](metadata/external_sources.json) | Original photo/reference locations and hashes |
| [Workflow registry](metadata/project_workflows.json) | Current notebooks and helper modules |

The two current generators keep 10,000 rows in their own `synthetic_data` variable. They do not load earlier exports. Measured tomato arrays remain embedded in [the authoritative notebook](../model/baseline/Synthetic_Data_Tomato.ipynb).

The three older 5,000-row method CSV/manifest pairs remain directly under `synthetic/` because compatibility tests refer to those exact locations. Their filenames identify the method and seed. They are retained verification fixtures; the current 10,000-row notebook arrays are generated independently.

Original photographs stay in `C:\Users\cslha\OneDrive\Cherry_Tomato_Images`. The augmented-image folder holds altered copies, not replacements. Keep new measurements with their experimental context and preserve generated-data source labels.
