"""Load the unified verified master and derive explicit, leakage-safe task views.

The local snapshot is a pinned cache of Integrated Data, not a second master.
Time and temperature retain each publication's clock and nominal conditions.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'data/metadata/verified_ethylene_dataset.json'
FEATURES=['time_days','temperature_C','clock_anchor','harvest_stage']
TARGET='ethylene_uL_kg_h'
TASKS={'wt_tomato':'tomato','hass_reference':'avocado'}


def _json(path):return json.loads(Path(path).read_text(encoding='utf8'))
def _sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_master(manifest_path=MANIFEST):
    """Refuse an unreviewed snapshot rather than attaching old IDs by position."""
    manifest=_json(manifest_path)
    for key in ('snapshot','row_metadata','series_registry','source_ledger'):
        item=manifest[key]
        if _sha(ROOT/item['path'])!=item['sha256']:
            raise ValueError(f'{key} changed since review; reconcile before loading.')
    snapshot=_json(ROOT/manifest['snapshot']['path'])
    cells=snapshot['values'];headers=cells[0]
    table=pd.DataFrame([r+[None]*(len(headers)-len(r)) for r in cells[1:]],columns=headers)
    metadata=pd.DataFrame(_json(ROOT/manifest['row_metadata']['path']))
    if len(table)!=manifest['observations'] or table['Observation ID'].duplicated().any() or metadata.observation_id.duplicated().any():
        raise ValueError('Missing or duplicate master observations.')
    if set(table['Observation ID'])!=set(metadata.observation_id):
        raise ValueError('Master/provenance identifiers do not match.')
    expected=metadata.set_index('observation_id').loc[table['Observation ID']]
    for column in ['Time (days)','Ethylene (µL/kg/h)','Temp (°C)','Std Dev','Hue Angle','Instrument hue (deg)']:
        values=pd.to_numeric(table[column],errors='raise').astype(float)
        if np.isinf(values).any():raise ValueError('Infinite master measurement.')
        table[column]=values
    for column,key in [('Ethylene (µL/kg/h)','ethylene_uL_kg_h'),('Time (days)','time_days'),('Temp (°C)','temperature_C')]:
        if not np.allclose(table[column],expected[key].astype(float),rtol=0,atol=0,equal_nan=True):
            raise ValueError('Numerical master/provenance mismatch.')
    table.index=table['Observation ID']
    metadata=metadata.set_index('observation_id').loc[table.index].rename_axis('observation_id').reset_index()
    return table.reset_index(drop=True),metadata


def task_view(task='wt_tomato',manifest_path=MANIFEST):
    """Compact real-data view; cultivar and provenance remain optional metadata."""
    if task not in TASKS:raise ValueError('Select wt_tomato or hass_reference explicitly.')
    _,metadata=load_master(manifest_path)
    eligible=(metadata.eligibility.eq('Primary') & metadata.species.eq(TASKS[task]) &
              metadata.verification_status.eq('Accepted numerical observation'))
    provenance=metadata.loc[eligible].copy().reset_index(drop=True)
    data=provenance[FEATURES+[TARGET]].copy()
    validate_task(data,provenance)
    return data,provenance


def validate_task(data,provenance):
    if list(data.columns)!=FEATURES+[TARGET] or data.empty or len(data)!=len(provenance):
        raise ValueError('Task requires its declared predictors, target and aligned provenance.')
    if data.isna().any().any() or data.astype(str).apply(lambda s:s.str.strip().eq('')).any().any():
        raise ValueError('Required scientific features are missing.')
    for column in ('time_days','temperature_C',TARGET):
        values=data[column]
        if values.map(lambda v:isinstance(v,(bool,np.bool_))).any() or np.iscomplexobj(values.to_numpy()):
            raise ValueError('Boolean or complex values are not measurements.')
        if not np.isfinite(pd.to_numeric(values,errors='raise')).all():
            raise ValueError('Nonfinite task values.')
    if data.time_days.lt(0).any() or data[TARGET].lt(0).any() or data.temperature_C.le(-273.15).any():
        raise ValueError('Invalid physical time, emission or temperature.')
    for column in ('clock_anchor','harvest_stage'):
        if data[column].str.contains('unknown|not reported|unspecified',case=False,regex=True).any():
            raise ValueError('An unknown descriptor is not a genuinely available predictor.')
    for column in FEATURES+[TARGET]:
        if not np.array_equal(data[column].to_numpy(),provenance[column].to_numpy()):
            raise ValueError('Real task values differ from reviewed provenance or row alignment.')
    if provenance.observation_id.duplicated().any():raise ValueError('Duplicate observation ID.')
    if provenance[['series_id','time_days']].duplicated().any():raise ValueError('Repeated series/time observation.')
    if provenance.species.nunique()!=1:raise ValueError('Do not silently pool the two species tasks.')
    if not provenance.data_origin.isin(['digitized_real','author_reported_real']).all():
        raise ValueError('Synthetic data cannot masquerade as measured observations.')


def publication_folds(provenance):
    """All series from one publication remain together; one source has no LOPO test."""
    groups=sorted(provenance.study_id.unique())
    if len(groups)<2:return []
    return [dict(held_out_publication=group,
        train_ids=provenance.loc[provenance.study_id.ne(group),'observation_id'].tolist(),
        test_ids=provenance.loc[provenance.study_id.eq(group),'observation_id'].tolist()) for group in groups]


def to_synthetic_contract(data,provenance):
    """Existing eight-column project input, with missing optional fields retained."""
    validate_task(data,provenance)
    from synthetic_data.synthetic_data_io import COLUMNS,validate_data
    result=pd.DataFrame({
        'Fruit':provenance.fruit_label,'Time (days)':data.time_days,
        'Ethylene (ppm)':np.nan,'Ethylene (µL/kg/h)':data[TARGET],
        'Temp (°C)':data.temperature_C,'Std Dev':provenance.reported_sd,
        'Reference':provenance.primary_publication_url,'Image':None})
    return validate_data(result[COLUMNS])


def fingerprint(data,provenance,parent_ids):
    if not parent_ids or len(parent_ids)!=len(set(parent_ids)):raise ValueError('Unique real parent IDs required.')
    table=data.copy();table['observation_id']=provenance.observation_id.to_numpy()
    table=table.set_index('observation_id')
    if not set(parent_ids)<=set(table.index):raise ValueError('Unknown calibration parent.')
    values=table.loc[sorted(parent_ids)].reset_index().to_dict('records')
    contexts=provenance.set_index('observation_id')
    columns=['series_id','synthetic_dataset_id','study_id','species','cultivar','experimental_group','original_time_origin']
    for value in values:
        value['context']={key:contexts.loc[value['observation_id'],key] for key in columns}
    return hashlib.sha256(json.dumps(values,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def observation_noise(data,provenance,train_ids,*,n=10000,noise_sd=.05,seed=20261029):
    """Training-only multiplicative Gaussian emission scenarios, using current parents.

    Times, temperatures and categories are copied. Five percent is a robustness
    setting, not an estimated experimental SD. Zero parents remain zero. The
    output is an observation-noise experiment, not new independent biology or a
    new mechanistic calibration.
    """
    validate_task(data,provenance)
    if isinstance(n,(bool,np.bool_)) or not isinstance(n,(int,np.integer)) or n<1:
        raise ValueError('n must be a positive integer.')
    if isinstance(noise_sd,(bool,np.bool_)) or not isinstance(noise_sd,(int,float)) or not np.isfinite(noise_sd) or not 0<noise_sd<=.25:
        raise ValueError('Use an explicit relative SD in (0,.25].')
    if isinstance(seed,(bool,np.bool_)) or not isinstance(seed,(int,np.integer)) or seed<0:
        raise ValueError('seed must be a nonnegative integer.')
    parent_fingerprint=fingerprint(data,provenance,train_ids)
    parent_indices=provenance.reset_index().set_index('observation_id').loc[sorted(train_ids),'index'].to_numpy()
    rng=np.random.default_rng(seed)
    sampled=np.resize(parent_indices,n);rng.shuffle(sampled)
    synthetic_data=data.iloc[sampled].reset_index(drop=True).copy()
    raw=synthetic_data[TARGET].to_numpy()*(1+rng.normal(0,noise_sd,n))
    synthetic_data[TARGET]=np.maximum(raw,0)
    lineage=provenance.iloc[sampled][['observation_id','series_id','synthetic_dataset_id','study_id']].reset_index(drop=True)
    lineage=lineage.rename(columns={'observation_id':'parent_observation_id'})
    generation=hashlib.sha256(json.dumps(dict(parents=parent_fingerprint,n=int(n),sd=noise_sd,seed=int(seed)),sort_keys=True).encode()).hexdigest()
    lineage['synthetic_id']=[f'SYN-{generation[:16]}-{i:06d}' for i in range(n)]
    lineage['partition']='train';lineage['data_origin']='synthetic_observation_noise'
    manifest=dict(method='multiplicative Gaussian emission-only observation noise',generator_sha256=_sha(__file__),
        parent_fingerprint=parent_fingerprint,parent_ids=sorted(train_ids),rows=int(n),relative_noise_sd=noise_sd,
        seed=int(seed),generation_id=generation,time_unit='days',target_unit='µL/kg/h',
        partition='train',negative_emissions_clipped=int((raw<0).sum()),
        zero_parent_policy='Zero emission stays zero; no unmeasured error floor is invented.',
        independent_biological_observations_added=0)
    return synthetic_data,lineage,manifest


def validate_generated(synthetic_data,lineage,manifest,real,provenance,fold):
    """Reproduce the declared draws; reject stale parents or held-out descendants."""
    if manifest.get('generator_sha256')!=_sha(__file__):raise ValueError('Generator changed since generation.')
    parents=manifest.get('parent_ids',[])
    known=set(provenance.observation_id)
    train,test=set(fold['train_ids']),set(fold['test_ids'])
    if train & test or not train | test<=known:
        raise ValueError('Unknown or overlapping validation IDs.')
    by_id=provenance.set_index('observation_id')
    if set(by_id.loc[list(train),'study_id']) & set(by_id.loc[list(test),'study_id']):
        raise ValueError('A publication crosses training and validation.')
    if not set(parents)<=set(fold['train_ids']) or set(parents)&set(fold['test_ids']):
        raise ValueError('Held-out or unknown parent lineage.')
    if manifest.get('partition')!='train' or manifest.get('target_unit')!='µL/kg/h' or manifest.get('time_unit')!='days':
        raise ValueError('Wrong partition or units.')
    if manifest.get('parent_fingerprint')!=fingerprint(real,provenance,parents):
        raise ValueError('Stale parent values or conditions.')
    expected,expected_lineage,expected_manifest=observation_noise(real,provenance,parents,
        n=manifest['rows'],noise_sd=manifest['relative_noise_sd'],seed=manifest['seed'])
    if manifest!=expected_manifest or not synthetic_data.equals(expected) or not lineage.equals(expected_lineage):
        raise ValueError('Generated values, identity or lineage differ from the declared run.')
    return True
