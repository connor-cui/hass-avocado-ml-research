"""Compare standalone notebook results in fresh local Python kernels.

This verification runner uses an empty project-local working directory. Numeric
payloads are QA artifacts in tmp/, never runtime inputs to the method notebooks.
Only --save-default-outputs rewrites notebook outputs; source cells stay intact.
"""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

import nbformat
import numpy as np
from nbclient import NotebookClient
from jupyter_client import KernelManager

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "tmp/verification/synthetic_runtime_comparison"
REPORT = ROOT / "results/verification/current/synthetic_runtime_comparison.json"
CASES = [("gaussian", "AugGuide_GaussianNoise_SyntheticData.ipynb"),
         ("tomato", "Gwanpua2018_HassEthylene_MonteCarlo.ipynb"),
         ("avocado", "Gwanpua2018_HassEthylene_MonteCarlo.ipynb")]


def execute_case(interpreter, mode, filename, index, save_outputs):
    path = ROOT / "synthetic_data" / filename
    notebook = nbformat.read(path, as_version=4)
    sources = [(cell.cell_type, cell.source) for cell in notebook.cells]
    for cell in notebook.cells:
        if cell.cell_type == "code":
            cell.outputs = []
            cell.execution_count = None
            if mode == "avocado":
                assert cell.source.count('MODEL = "tomato"') == 1
                cell.source = cell.source.replace('MODEL = "tomato"', 'MODEL = "avocado"')
    payload = WORK / f"runtime_{index}_{mode}.npz"
    metadata = WORK / f"runtime_{index}_{mode}.json"
    validation = f'''
import sys, json
from importlib.metadata import version
assert synthetic_data.shape == (10000, 3)
assert np.isfinite(synthetic_data).all()
assert np.all(synthetic_data[:, 1] >= 0)
np.testing.assert_array_equal(original_data, [[0,0,65.38],[3,1,51.56],[5,11,33.72],[7,29,23.38],[9,10,14.12]])
payload = dict(synthetic_data=synthetic_data, original_data=original_data)
if {mode!r} != "gaussian":
    assert "KM_HUE" not in globals()
    KM_HUE = None
    checked, _, _ = simulate(center)
    np.testing.assert_allclose(checked, baseline_states)
    del KM_HUE
    payload.update(states=state_array, parameters=sampled_parameters)
np.savez_compressed({str(payload)!r}, **payload)
with open({str(metadata)!r}, "w", encoding="utf-8") as output:
    json.dump(dict(python=sys.version.split()[0], executable=sys.executable,
        packages={{name:version(name) for name in ["numpy","scipy","matplotlib","ipykernel"]}},
        mode={mode!r}, shape=list(synthetic_data.shape)), output, indent=2)
'''
    notebook.cells.append(nbformat.v4.new_code_cell(validation))
    kernel = KernelManager(kernel_name="python3")
    kernel.kernel_spec.argv = [str(interpreter), "-m", "ipykernel_launcher", "-f", "{connection_file}"]
    client = NotebookClient(notebook, km=kernel, timeout=180, resources={"metadata": {"path": str(WORK / "empty_cwd")}})
    try:
        client.execute()
    finally:
        if client.kc is not None:
            client.kc.stop_channels()
        if kernel.has_kernel:
            kernel.shutdown_kernel(now=True)
    notebook.cells.pop()
    if save_outputs and mode != "avocado":
        assert sources == [(cell.cell_type, cell.source) for cell in notebook.cells]
        notebook.metadata["execution_method"] = f"Fresh kernel via verify_synthetic_runtimes.py; {interpreter}"
        nbformat.validate(notebook)
        nbformat.write(notebook, path)
    record = json.loads(metadata.read_text(encoding="utf-8"))
    record["payload"] = str(payload.relative_to(ROOT))
    print(f"PASS: {mode}, Python {record['python']}, 10,000 rows; empty working directory", flush=True)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", action="append", default=[], help="Additional local Python executable to compare with this interpreter.")
    parser.add_argument("--save-default-outputs", action="store_true")
    args = parser.parse_args()
    interpreters = list(dict.fromkeys(Path(p).resolve() for p in [sys.executable, *args.python]))
    if not all(p.is_file() for p in interpreters):
        raise ValueError("Every requested Python executable must already exist; this runner installs nothing.")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    (WORK / "empty_cwd").mkdir(parents=True, exist_ok=True)
    for key, name in [("IPYTHONDIR", "ipython"), ("JUPYTER_RUNTIME_DIR", "jupyter"),
                      ("MPLCONFIGDIR", "matplotlib"), ("JUPYTER_CONFIG_DIR", "jupyter_config"),
                      ("JUPYTER_DATA_DIR", "jupyter_data"), ("TEMP", "notebook_runtime"), ("TMP", "notebook_runtime")]:
        folder = ROOT / "tmp" / name
        folder.mkdir(parents=True, exist_ok=True)
        os.environ[key] = str(folder)
    tempfile.tempdir = os.environ["TEMP"]
    os.environ.pop("PYTHONPATH", None)
    os.environ.update(PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
                      MPLBACKEND="module://matplotlib_inline.backend_inline")
    records = [execute_case(python, mode, filename, index, args.save_default_outputs)
               for index, python in enumerate(interpreters) for mode, filename in CASES]
    comparisons = []
    for mode, _ in CASES:
        subset = [record for record in records if record["mode"] == mode]
        with np.load(ROOT / subset[0]["payload"], allow_pickle=False) as baseline:
            for record in subset[1:]:
                errors = {}
                with np.load(ROOT / record["payload"], allow_pickle=False) as candidate:
                    assert set(candidate.files) == set(baseline.files)
                    for key in baseline.files:
                        np.testing.assert_allclose(candidate[key], baseline[key], rtol=2e-6, atol=2e-7)
                        errors[key] = float(np.max(np.abs(candidate[key] - baseline[key])))
                comparisons.append(dict(mode=mode, baseline_python=subset[0]["python"],
                                        candidate_python=record["python"], maximum_absolute_errors=errors))
    REPORT.write_text(json.dumps(dict(runs=records, comparisons=comparisons,
        tolerance=dict(rtol=2e-6, atol=2e-7), working_directory=str(WORK / "empty_cwd")), indent=2), encoding="utf-8")
    print(f"PASS: local runtime comparisons saved to {REPORT}")


if __name__ == "__main__":
    main()
