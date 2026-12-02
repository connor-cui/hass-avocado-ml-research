"""Check model copies, hidden-target invariance, physical-unit scores and protected files."""
import csv
import hashlib
import json
from pathlib import Path
import sys

PHASE = Path(__file__).resolve().parent
ROOT = PHASE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from Hass_Avocado_Models import EXPERIMENT, catalog, load_model
from external_contract import preflight

def main():
    sys.path.insert(0, str(EXPERIMENT / 'src'))
    from common import load_data, TARGET
    import numpy as np
    primary = load_data()[0]
    with (EXPERIMENT / 'results/verified/predictions.csv').open(newline='', encoding='utf-8') as f:
        saved = list(csv.DictReader(f))
    named = [r for r in catalog() if r['named_copy']]
    worst = 0.
    for entry in named:
        model = load_model(entry['name'])
        rows = [r for r in primary if r['barrel'] == entry['held_out_barrel']]
        original = model.predict(rows)[0]
        hidden = [{k: v for k, v in r.items() if k != TARGET} for r in rows]
        perturbed = [{**r, TARGET: 1e12 + i} for i, r in enumerate(rows)]
        np.testing.assert_array_equal(original, model.predict(hidden)[0])
        np.testing.assert_array_equal(original, model.predict(perturbed)[0])
        reference = {r['observation_id']: float(r['predicted']) for r in saved
                     if r['task'] == entry['task'] and r['model'] == entry['label']
                     and r['fold'] == entry['held_out_barrel'] and r['role'] == 'test'}
        expected = np.array([reference[r['observation_id']] for r in rows])
        gap = float(np.max(np.abs(original - expected)))
        worst = max(worst, gap)
        np.testing.assert_allclose(original, expected, rtol=1e-10, atol=1e-12)
    # Independently rebuild equal-barrel physical-unit errors for every named model family.
    metrics = []
    for task, label in sorted({(r['task'], r['label']) for r in named}):
        rows = [r for r in saved if r['task'] == task and r['model'] == label and r['role'] == 'test']
        groups = sorted({r['barrel'] for r in rows})
        error = np.mean([np.mean([abs(float(r['observed']) - float(r['predicted']))
                                 for r in rows if r['barrel'] == b]) for b in groups])
        metrics.append({'task': task, 'model': label, 'macro_mae_nmol_kg_s': float(error),
                        'real_points': len(rows), 'barrels': len(groups)})
    # Fixture-only tests exercise rejection boundaries; they are not research data.
    fixture = {k: 'fixture' for k in ('observation_id', 'study_id', 'harvest_id', 'group_id',
                                   'source_url', 'clock_anchor', 'assay_method')}
    fixture.update(cultivar='Hass', source_kind='measured_raw', unit='nmol/kg/s',
                   time_day=1, storage_temperature_C=20, assay_temperature_C=20, target=0.1)
    manifest = {k: True for k in ('protocol_frozen_before_target_access', 'assay_compatibility_reviewed',
                                  'independent_harvest_verified', 'no_target_based_exclusions')}
    manifest.update(normalization='training_only', task='protocol', frozen_training_hash='fixture', frozen_model_hash='fixture',
                    training_observation_ids=['train_obs'], training_group_ids=['train_group'],
                    training_harvest_ids=['train_harvest'], training_study_ids=['train_study'])
    assert preflight([fixture], manifest)['eligible_for_adapter_review']
    rejection_tests = [([fixture], {**manifest, 'normalization': 'external_peak'}),
                       ([fixture], {**manifest, 'training_harvest_ids': ['fixture']}),
                       ([{**fixture, 'study_id': 'Eaks1983'}], manifest),
                       ([{**fixture, 'source_kind': 'synthetic'}], manifest),
                       ([fixture, fixture], manifest),
                       ([{**fixture, 'assay_temperature_C': ''}], manifest),
                       ([fixture], {**manifest, 'training_harvest_ids': []})]
    for rows, record in rejection_tests:
        assert not preflight(rows, record)['eligible_for_adapter_review']
    before = json.loads((PHASE / 'original_file_hashes.json').read_text(encoding='utf-8'))
    changed = [p for p, sha in before.items() if hashlib.sha256(Path(p).read_bytes()).hexdigest() != sha]
    assert not changed, changed
    result = {'passed': True, 'named_models_reopened': len(named), 'max_saved_prediction_difference': worst,
              'hidden_target_and_deleted_target_invariance': True, 'external_contract_rejection_cases': len(rejection_tests),
              'original_files_checked': len(before), 'original_files_changed': changed,
              'normalization_comparison': metrics, 'new_external_validation_completed': False}
    with (PHASE / 'discovery_verification_final.json').open('x', encoding='utf-8') as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
