"""Compile and optionally execute the unchanged authoritative notebook.

Runs plain Python cells without a Jupyter server and never rewrites the notebook.
The model itself regenerates its normal CSVs and four PNGs in existing locations.
"""
import argparse
import hashlib
import os
from pathlib import Path
import py_compile
import tempfile

import nbformat

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'model/baseline/Synthetic_Data_Tomato.ipynb'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--syntax-only', action='store_true', help='Compile notebook code without calibration.')
    args = parser.parse_args()
    os.chdir(ROOT)
    notebook = nbformat.read(MODEL, as_version=4)
    nbformat.validate(notebook)
    cells = [c.source for c in notebook.cells if c.cell_type == 'code']
    # py_compile cannot parse .ipynb JSON. Compile a temporary extract, then remove it.
    (ROOT / 'tmp').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='syntax_', dir=ROOT / 'tmp') as directory:
        source = Path(directory) / 'notebook_cells.py'
        source.write_text('\n\n'.join(cells), encoding='utf-8')
        py_compile.compile(str(source), doraise=True)
    print(f'Syntax passed: {MODEL.name} ({len(cells)} code cells).', flush=True)
    if args.syntax_only:
        return

    import matplotlib
    matplotlib.use('Agg')
    import numpy as np
    import pandas as pd

    # Smoke checks do not modify model/source notebooks, including saved outputs.
    hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in (p for folder in ['model/baseline','model/validation','image_detection','synthetic_data'] for p in (ROOT/folder).glob('*.ipynb'))}
    for directory in [ROOT / 'results/model', ROOT / 'results/model/current']:
        directory.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=directory):
            pass
    namespace = {'__name__': '__main__', '__file__': str(MODEL)}
    for i, source in enumerate(cells, 1):
        print(f'Running model cell {i}/{len(cells)}...', flush=True)
        exec(compile(source, f'{MODEL.name}:cell{i}', 'exec'), namespace)

    np.testing.assert_array_equal(namespace['t_obs'], [0, 3, 5, 7, 9])
    np.testing.assert_array_equal(namespace['ethylene_obs'], [0, 1, 11, 29, 10])
    np.testing.assert_array_equal(namespace['hue_obs'], [65.38, 51.56, 33.72, 23.38, 14.12])
    parameters = namespace['p_fit']
    assert np.isfinite(parameters).all() and (parameters[:4] > 0).all()
    assert 0 < parameters[4] < 1 and namespace['fit'].success
    # simulate raises on solver failure and on violated physical checks.
    states, emission = namespace['simulate'](parameters, namespace['t_dense'])
    assert np.isfinite(states).all() and np.isfinite(emission).all()
    assert states.min() >= -1e-7 and states[1].max() <= 1 + 1e-7
    np.testing.assert_allclose(states[2] + states[3], 100, atol=1e-5)
    daily = pd.read_csv(ROOT / 'data/synthetic/cherry_tomato_daily_synthetic.csv')
    real = daily.loc[daily.source.eq('MEASURED')]
    np.testing.assert_array_equal(real.ethylene_ul_kg_h, namespace['ethylene_obs'])
    np.testing.assert_array_equal(real.hue, namespace['hue_obs'])
    assert daily.loc[~daily.source.eq('MEASURED'), 'source'].eq('MODEL_GENERATED_INTERPOLATION').all()
    generated = pd.read_csv(ROOT / 'data/synthetic/cherry_tomato_synthetic.csv')
    assert set(generated.source) == {'FITTED_MODEL', 'LOCAL_PARAMETER_SCENARIO'}
    assert generated.scenario_id.nunique() == namespace['N_SCENARIOS'] + 1
    assert np.isfinite(generated[['day', 'ethylene_ul_kg_h', 'hue']]).all().all()
    for filename in ['01_ethylene_ripening.png', '02_colour_ripening.png',
                     '03_local_parameter_scenarios.png', '04_parameter_sensitivity.png']:
        assert (ROOT / 'results/model' / filename).stat().st_size > 0
    assert all(hashlib.sha256(p.read_bytes()).hexdigest() == digest for p, digest in hashes.items())
    print('PASS: model completed, measured values unchanged, solver/physical checks passed,')
    print('synthetic rows labeled, four figures written, all source notebooks unchanged.')
    print('This smoke check verifies execution and invariants, not predictive accuracy.')


if __name__ == '__main__':
    main()
