"""Replace code cells in the WT_synthetic_data_simplified notebooks. Markdown cells are never touched."""
import json
from pathlib import Path

SCRATCH = Path(__file__).parent
CELLS = SCRATCH / "new_cells"
TARGET = Path(r"D:\Connor's_Drive\Codex_Editing\WT_synthetic_data_simplified")
ORIGINAL = Path(r"D:\Connor's_Drive\Codex_Editing\WT_synthetic_data")

FIND_ROOT_OLD = '''ROOT = next(parameters for parameters in (Path.cwd(), *Path.cwd().parents)
            if (parameters / "data/metadata/verified_ethylene_dataset.json").is_file())'''
FIND_ROOT_NEW = '''def find_project_root():
    # Walk up from the current folder until we find the project's data folder.
    for folder in [Path.cwd(), *Path.cwd().parents]:
        if (folder / "data/metadata/verified_ethylene_dataset.json").is_file():
            return folder
    raise FileNotFoundError("Could not find the project folder.")


ROOT = find_project_root()'''

CHOLESKY_OLD = '''    # The Cholesky factor tells us how to mix the separate draws so they follow the first round’s pattern.
    # Multiply the factor by its transpose, with rows and columns swapped, to check that it gives the chosen covariance.
    cholesky_factor = np.linalg.cholesky(proposal_covariance)
    np.testing.assert_allclose(cholesky_factor @ cholesky_factor.T, proposal_covariance, rtol=1e-12, atol=1e-15)
    # Mix the independent draws, then shift their center to the proposal mean.
    independent_draws = rng.standard_normal((N_SECOND, parameter_count))
    correlated_draws = independent_draws @ cholesky_factor.T
    second_log_ratios = proposal_mean + correlated_draws'''
CHOLESKY_NEW = '''    # Second round: draw log ratios that vary together the way the accepted pilot draws did.
    # NumPy's multivariate normal sampler takes the mean and covariance directly.
    second_log_ratios = rng.multivariate_normal(proposal_mean, proposal_covariance, size=N_SECOND,
                                                method="cholesky")'''

EXPORT_OLD = '''export_folder = ROOT / "WT_synthetic_data" / "exports" / "mechanistic"
export_folder.mkdir(parents=True, exist_ok=True)

# Check the new files before replacing the previous export.
# Give staged files the same inherited access as the rest of the export folder.
# The temporary folder cleans itself up if writing or checking a file fails.
with TemporaryDirectory(dir=export_folder, prefix=".export-") as temporary_folder:
    staging = Path(temporary_folder)
    run_info["files"] = {}
    for filename, table in tables.items():
        path = staging / filename
        # Write a few hundred rows at a time to keep the editor's memory use down.
        table.to_csv(path, index=False, chunksize=500)
        # Read numbers back at full precision. Treat missing text and empty text as blank fields.
        # Keep label columns as text so pandas does not guess they are numbers when reading the file
        # back.
        text_columns = table.select_dtypes(exclude=["number", "bool"]).columns
        text_types = {column: "string" for column in text_columns}
        saved = pd.read_csv(path, float_precision="round_trip", dtype=text_types,
                            keep_default_na=False, na_values=[""])
        # The table on disk has no Python row numbers. Use fresh row numbers on both sides for the
        # comparison.
        expected = table.reset_index(drop=True)
        for column in text_columns:
            expected[column] = expected[column].astype("string").replace("", pd.NA)
        pd.testing.assert_frame_equal(saved, expected, check_dtype=False, check_exact=True)
        run_info["files"][filename] = {"rows": len(table), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

    # Write the run record after all the tables pass. Move that record into place last.
    settings_path = staging / "run_info.json"
    settings_path.write_text(json.dumps(run_info, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    for filename in tables:
        (staging / filename).replace(export_folder / filename)
    settings_path.replace(export_folder / "run_info.json")
'''
EXPORT_NEW = '''export_folder = ROOT / "WT_synthetic_data_simplified" / "exports" / "mechanistic"
export_folder.mkdir(parents=True, exist_ok=True)

# Save each table, then read it back and check that the rows, columns and numbers survived exactly.
run_info["files"] = {}
for filename, table in tables.items():
    path = export_folder / filename
    table.to_csv(path, index=False)
    saved = pd.read_csv(path, float_precision="round_trip")
    assert len(saved) == len(table) and list(saved.columns) == list(table.columns), filename
    number_columns = table.select_dtypes("number").columns
    np.testing.assert_array_equal(saved[number_columns].to_numpy(float), table[number_columns].to_numpy(float))
    run_info["files"][filename] = {"rows": len(table), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

# Write the run record last, after every table has passed its check.
(export_folder / "run_info.json").write_text(json.dumps(run_info, indent=2, ensure_ascii=False, allow_nan=False),
                                             encoding="utf-8")
'''

PLAN = {
    "Gaussian_Noise_WT.ipynb": {1: "noise_1.py", 3: "noise_3.py", 5: "noise_5.py", 10: "noise_10.py"},
    "Gaussian_Process_WT.ipynb": {1: "gp_1.py", 2: "gp_2.py", 3: "gp_3.py", 5: "gp_5.py"},
    "Mechanistic_Monte_Carlo_WT.ipynb": {
        1: [("from tempfile import TemporaryDirectory\n", ""), (FIND_ROOT_OLD, FIND_ROOT_NEW)],
        3: [(CHOLESKY_OLD, CHOLESKY_NEW)],
        10: [(EXPORT_OLD, EXPORT_NEW)],
    },
}


def to_source_lines(text):
    text = text.rstrip("\n")
    return [line + "\n" for line in text.split("\n")[:-1]] + [text.split("\n")[-1]]


for name, changes in PLAN.items():
    path = TARGET / name
    notebook = json.loads(path.read_text(encoding="utf-8"))
    for index, change in changes.items():
        cell = notebook["cells"][index]
        assert cell["cell_type"] == "code", (name, index)
        if isinstance(change, str):
            new_text = (CELLS / change).read_text(encoding="utf-8")
        else:
            new_text = "".join(cell["source"])
            for old, new in change:
                assert new_text.count(old) == 1, (name, index, old[:60])
                new_text = new_text.replace(old, new)
        cell["source"] = to_source_lines(new_text)
    path.write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    # Confirm the text boxes (markdown cells) are byte-for-byte the same as the original notebook.
    original = json.loads((ORIGINAL / name).read_text(encoding="utf-8"))
    new = json.loads(path.read_text(encoding="utf-8"))
    assert len(original["cells"]) == len(new["cells"])
    for old_cell, new_cell in zip(original["cells"], new["cells"]):
        assert old_cell["cell_type"] == new_cell["cell_type"]
        if old_cell["cell_type"] == "markdown":
            assert old_cell == new_cell
    print("updated", name, "- markdown cells unchanged")
