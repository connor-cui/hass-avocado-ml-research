"""Validate real tables and future synthetic handoffs before any training.

Provenance declarations must come from an audited generator. These checks catch
inconsistency; they cannot establish the truth of fabricated lineage claims.
"""
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd

FEATURES=['time_days','temperature_C','cultivar','clock_anchor','harvest_stage']
TARGET='ethylene_uL_kg_h'

def load_real(directory,task='wt_tomato'):
    directory=Path(directory)
    if task not in {'wt_tomato','hass_reference'}:
        raise ValueError('Select the WT or Hass task explicitly; do not silently pool species.')
    data=pd.read_csv(directory/f'{task}.csv',keep_default_na=False)
    provenance=pd.read_csv(directory/f'{task}.provenance.csv',keep_default_na=False)
    validate_table(data)
    if len(data)!=len(provenance) or provenance.observation_id.duplicated().any():
        raise ValueError('One unique provenance row is required per observation.')
    if not provenance.eligibility.eq('Primary').all() or not provenance.verification_status.eq('Accepted numerical observation').all():
        raise ValueError('This real-training view accepts only the designated verified primary observations.')
    expected='tomato' if task=='wt_tomato' else 'avocado'
    if not provenance.species.eq(expected).all():
        raise ValueError('Mixed species in a task-specific view.')
    if not provenance.data_origin.isin(['digitized_real','author_reported_real']).all():
        raise ValueError('Synthetic rows cannot masquerade as real observations.')
    if pd.concat([data[['time_days']],provenance[['series_id']]],axis=1).duplicated().any():
        raise ValueError('Repeated series/time observation.')
    return data,provenance

def validate_table(data):
    if list(data.columns)!=FEATURES+[TARGET] or data.empty:
        raise ValueError('Use the exact task schema with predictors and ethylene target in µL/kg/h.')
    if data.isna().any().any() or data.astype(str).eq('').any().any():
        raise ValueError('Every selected feature and target must be present; do not impute scientific facts.')
    for col in ['time_days','temperature_C',TARGET]:
        if data[col].map(lambda x:isinstance(x,(bool,np.bool_))).any():
            raise ValueError('Boolean is not a measurement.')
        values=pd.to_numeric(data[col],errors='raise').to_numpy(dtype=float)
        if not np.isfinite(values).all():
            raise ValueError('All numerical measurements must be finite.')
    if (data.time_days<0).any() or (data[TARGET]<0).any() or (data.temperature_C<=-273.15).any():
        raise ValueError('Invalid time, emission or absolute temperature.')

def calibration_fingerprint(data,provenance,parent_ids):
    if len(parent_ids)!=len(set(parent_ids)):
        raise ValueError('Calibration parent IDs must be unique.')
    index={v:i for i,v in enumerate(provenance.observation_id)}
    if not set(parent_ids)<=set(index):
        raise ValueError('Calibration parent is outside this real task.')
    records=[{'observation_id':i,**data.iloc[index[i]].to_dict()} for i in sorted(parent_ids)]
    return hashlib.sha256(json.dumps(records,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def validate_synthetic(data,manifest,real,provenance,fold,approved_generator_sha256):
    """All synthetic rows are training-only descendants of documented parents.

    Approval set must be populated only after generation/calibration review.
    It is deliberately empty in the current readiness verdict.
    """
    validate_table(data)
    if manifest.get('generator_sha256') not in set(approved_generator_sha256):
        raise ValueError('Generator has not passed calibration and export review for this task.')
    if manifest.get('data_origin')!='synthetic' or manifest.get('partition')!='train':
        raise ValueError('Synthetic descendants are training only and must be labeled synthetic.')
    if manifest.get('target_unit')!='µL/kg/h' or manifest.get('time_unit')!='days':
        raise ValueError('Synthetic units do not match the real task.')
    parent_ids=manifest.get('calibration_parent_ids',[])
    if not parent_ids or not set(parent_ids)<=set(fold['train_ids']) or set(parent_ids)&set(fold['test_ids']):
        raise ValueError('Calibration parents include held-out or unknown observations.')
    expected=calibration_fingerprint(real,provenance,parent_ids)
    if manifest.get('calibration_fingerprint')!=expected:
        raise ValueError('Synthetic calibration inputs differ from the selected real-data version.')
    rows=manifest.get('rows',[])
    if len(rows)!=len(data):
        raise ValueError('Each synthetic row needs its own identity and lineage.')
    if any(not r.get('synthetic_id') or not r.get('trajectory_id') for r in rows):
        raise ValueError('Missing synthetic row or trajectory identifier.')
    if len(set(r['synthetic_id'] for r in rows))!=len(rows):
        raise ValueError('Duplicate synthetic identifiers.')
    by_id=provenance.set_index('observation_id')
    parents=real.iloc[[list(provenance.observation_id).index(x) for x in parent_ids]]
    conditions=['temperature_C','cultivar','clock_anchor','harvest_stage']
    allowed={tuple(row[c] for c in conditions) for _,row in parents.iterrows()}
    if any(tuple(row[c] for c in conditions) not in allowed for _,row in data.iterrows()):
        raise ValueError('Synthetic conditions are outside the approved parent conditions.')
    for _,row in data.iterrows():
        same=np.ones(len(parents),dtype=bool)
        for c in conditions:same &= parents[c].to_numpy()==row[c]
        times=parents.loc[same,'time_days']
        if row.time_days<times.min() or row.time_days>times.max():
            raise ValueError('Synthetic time extends beyond the reviewed parent domain.')
    return True
