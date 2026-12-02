"""Fail-closed external-data intake preflight; this does not score or certify a dataset."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

PREVIOUSLY_VIEWED = {'Gwanpua2018', 'Eaks1983', 'MenaChacon2025'}
REQUIRED = ('observation_id', 'study_id', 'harvest_id', 'group_id', 'cultivar',
            'source_url', 'clock_anchor', 'assay_method', 'unit', 'source_kind',
            'time_day', 'storage_temperature_C', 'assay_temperature_C', 'target')

def preflight(rows, manifest):
    issues = []
    if not rows:
        issues.append('No measured observations supplied.')
    for flag in ('protocol_frozen_before_target_access', 'assay_compatibility_reviewed',
                 'independent_harvest_verified', 'no_target_based_exclusions'):
        if manifest.get(flag) is not True:
            issues.append('Unverified requirement: ' + flag)
    if manifest.get('normalization') not in ('training_only', 'none'):
        issues.append('External target-derived normalization is forbidden.')
    if manifest.get('task') != 'protocol':
        issues.append('This intake supports protocol prediction only; replay needs a separate forcing contract.')
    if not manifest.get('frozen_training_hash') or not manifest.get('frozen_model_hash'):
        issues.append('Frozen model/training hashes are required.')
    for key in ('training_observation_ids', 'training_group_ids', 'training_harvest_ids', 'training_study_ids'):
        values = manifest.get(key)
        if not isinstance(values, list) or not values or any(not isinstance(v, str) or not v for v in values):
            issues.append('Nonempty training lineage list is required: ' + key)
    seen = set()
    training_ids = set(manifest.get('training_observation_ids', []))
    training_groups = set(manifest.get('training_group_ids', []))
    training_harvests = set(manifest.get('training_harvest_ids', []))
    training_studies = set(manifest.get('training_study_ids', []))
    for i, row in enumerate(rows, 2):
        prefix = f'CSV row {i}: '
        if any(row.get(k) in (None, '') for k in REQUIRED):
            issues.append(prefix + 'Required provenance/assay fields are missing.')
            continue
        key = row['observation_id']
        if key in seen or key in training_ids:
            issues.append(prefix + 'Duplicate or training observation ID.')
        seen.add(key)
        if row['group_id'] in training_groups or row['harvest_id'] in training_harvests:
            issues.append(prefix + 'Training group/harvest overlap.')
        if row['study_id'] in PREVIOUSLY_VIEWED or row['study_id'] in training_studies:
            issues.append(prefix + 'Previously viewed source; only exploratory transfer is possible.')
        if row['source_kind'] not in ('measured_raw', 'double_traced_measured'):
            issues.append(prefix + 'Synthetic or unverified trace cannot be an external target.')
        if row['cultivar'].strip().lower() != 'hass':
            issues.append(prefix + 'Cultivar is not Hass.')
        if row['unit'] not in ('nmol/kg/s', 'uL/kg/h'):
            issues.append(prefix + 'Unsupported flux unit; concentration is not emission rate.')
        for key in ('time_day', 'storage_temperature_C', 'assay_temperature_C', 'target'):
            try:
                value = float(row[key])
                valid = math.isfinite(value) and (value >= 0 if key in ('time_day', 'target') else value > -273.15)
            except (TypeError, ValueError):
                valid = False
            if not valid:
                issues.append(prefix + 'Invalid ' + key)
    return {'eligible_for_adapter_review': not issues, 'rows': len(rows), 'issues': issues,
            'external_score_produced': False,
            'limit': 'Passing checks relies on supplied attestations; verify source and freeze evidence independently before scoring.'}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rows', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    with args.rows.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    result = preflight(rows, json.loads(args.manifest.read_text(encoding='utf-8')))
    result['input_sha256'] = hashlib.sha256(args.rows.read_bytes()).hexdigest()
    result['manifest_sha256'] = hashlib.sha256(args.manifest.read_bytes()).hexdigest()
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['eligible_for_adapter_review'] else 2)

if __name__ == '__main__':
    main()
