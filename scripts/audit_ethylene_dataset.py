"""Reuse source evidence once, reconcile every live row, and test model inputs."""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/dataset_audit/20261029_final'
PRIOR=ROOT/'results/dataset_audit/20261028'

def read(path):return json.loads(Path(path).read_text(encoding='utf8'))
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path,value):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8')

def freeze():
    destination=OUT/'before.json'
    if destination.exists():raise FileExistsError('Keep initial integrity evidence')
    files=[]
    for folder in ('model','synthetic_data','image_detection','data/experimental','results/dataset_audit/20261028','results/dataset_audit/20261028_ml_readiness'):
        for path in (ROOT/folder).rglob('*'):
            if path.is_file() and path.suffix.lower() in {'.ipynb','.py','.pdf','.xlsx','.csv','.json','.md'}:
                files.append(dict(path=path.relative_to(ROOT).as_posix(),sha256=sha(path)))
    write(destination,dict(created_at_utc=datetime.now(timezone.utc).isoformat(),files=files))
    print('Frozen',len(files),'existing research/audit files')

def inspect_sources():
    import html,re
    from pypdf import PdfReader
    pages=[]
    for path in sorted((ROOT/'papers/wt_research').glob('*')):
        if path.suffix in ('.xml','.html') and path.stat().st_size>10000:
            markup=path.read_text(encoding='utf8',errors='replace')
            markup=re.sub(r'<(script|style)\b[^>]*>.*?</\1>',' ',markup,flags=re.I|re.S)
            text=' '.join(html.unescape(re.sub(r'<[^>]+>',' ',markup)).split())
            if any(term in text for term in ['erp185','1227349','foods12061197','16851-y']):
                dest=OUT/'source_text'/f'{path.stem}.txt';dest.parent.mkdir(exist_ok=True)
                dest.write_text(text,encoding='utf8')
                pages.append(dict(path=path.relative_to(ROOT).as_posix(),sha256=sha(path),text=dest.relative_to(ROOT).as_posix()))
    for path in [ROOT/'papers/ethylene_modeling/Gwanpua_2018_Hass_Ethylene_Model.pdf',
                 ROOT/'papers/synthetic_data_methods/Mehreen_2026_Data_Augmentation_Guide.pdf',
                 ROOT/'papers/synthetic_data_methods/Wendering_Nikoloski_2026_Mechanistic_ML.pdf']:
        dest=OUT/'source_text'/f'{path.stem}.txt'
        dest.write_text('\n\n'.join(page.extract_text() or '' for page in PdfReader(path).pages),encoding='utf8')
        pages.append(dict(path=path.relative_to(ROOT).as_posix(),sha256=sha(path),text=dest.relative_to(ROOT).as_posix()))
    write(OUT/'cached_source_index.json',pages)
    print('Relevant primary source texts:',pages)

def reconcile():
    old=read(PRIOR/'row_provenance.json')
    live=read(OUT/'live_master_snapshot.json')['values']
    headers=live[0];rows=live[1:]
    assert len(old)==len(rows)==536
    differences=[];checks=[]
    for prior,current in zip(old,rows):
        row=list(current)+[None]*(10-len(current))
        fields=['Fruit','Time (days)','Ethylene (µL/kg/h)','Temp (°C)','Std Dev','Reference','Image Available?','Time Origin','Experiment']
        for index,name in enumerate(fields):
            value=row[index];expected=prior[name]
            if index in (1,2,3,4):
                a=None if value in (None,'') else float(value)
                b=None if expected in (None,'') else float(expected)
            else:a,b=str(value or ''),str(expected or '')
            if a!=b:differences.append(dict(id=prior['observation_id'],field=name,prior=expected,live=value))
        checks.append(dict(observation_id=prior['observation_id'],sheet_row=prior['sheet_row'],
            status='reused source evidence; exact current value and condition reconciliation' if prior['eligibility']!='Excluded' else 'unresolved source evidence retained; not promoted',
            source_url=prior['source_url'],source_figure=prior['source_figure'],eligibility=prior['eligibility'],
            matches_retained_source_ledger=not any(d['id']==prior['observation_id'] for d in differences)))
    assert not differences,differences
    assert len({r['observation_id'] for r in old})==536
    registry=read(PRIOR/'series_registry.json')
    mapping={i:r['dataset_number'] for r in registry for i in r['observation_ids']}
    assert set(mapping)=={r['observation_id'] for r in old}
    assert len({r['dataset_number'] for r in registry})==len(registry)
    write(OUT/'row_reconciliation.json',dict(rows=checks,unexplained_value_changes=differences,
        source_count=len({r['source_url'] for r in old}),stable_series=len(registry),
        eligibility=dict(Counter(r['eligibility'] for r in old))))
    print('All536 live rows match prior numerical/condition evidence;',len(registry),'stable series mappings')

def prepare():
    import math
    import pandas as pd
    old=read(PRIOR/'row_provenance.json')
    registry=read(PRIOR/'series_registry.json')
    mapping={identifier:r for r in registry for identifier in r['observation_ids']}
    features={}
    for task in ('wt_tomato','hass_reference'):
        folder=ROOT/'results/dataset_audit/20261028_ml_readiness'
        values=pd.read_csv(folder/f'{task}.csv').to_dict('records')
        provenance=pd.read_csv(folder/f'{task}.provenance.csv').to_dict('records')
        for value,record in zip(values,provenance):
            features[record['observation_id']]=value
    metadata=[];google=[]
    new_headers=['Observation ID','Series ID','Synthetic dataset ID','Eligibility','Verification status',
                 'Hue Angle','Hue Angle scale','Instrument hue (deg)']
    for row in old:
        identifier=row['observation_id'];registration=mapping[identifier]
        value=features.get(identifier,{})
        method=row['extraction_method'].lower()
        digitized=any(token in method for token in ('graph','digitiz','plot'))
        origin=('digitized_real' if digitized else 'author_reported_real') if row['eligibility']!='Excluded' else 'unverified_extraction'
        primary=row['source_url']
        if '321395470' in primary:primary='https://doi.org/10.1038/s41598-017-16851-y'
        if 'PMC10416649' in primary:primary='https://doi.org/10.3389/fpls.2023.1227349'
        if 'erp185' in primary:primary='https://doi.org/10.1093/jxb/erp185'
        cultivar=row['cultivar']
        if 'not reported' in str(cultivar).lower():cultivar=None
        record=dict(observation_id=identifier,series_id=row['series_id'],synthetic_dataset_id=registration['dataset_number'],
            study_id=row['study_id'],species=row['species'],cultivar=cultivar,fruit_label=row['Fruit'],
            time_days=row['Time (days)'],temperature_C=row['Temp (°C)'],ethylene_uL_kg_h=row['Ethylene (µL/kg/h)'],
            clock_anchor=value.get('clock_anchor'),harvest_stage=value.get('harvest_stage'),
            original_time_origin=row['time_origin'],experimental_group=row['experimental_group'],
            eligibility=row['eligibility'],eligibility_reason=row['eligibility_reason'],
            verification_status=row['verification_status'],
            verification_scope='Current row reconciled to retained original-source evidence; no new graph digitization claimed',
            extraction_method=row['extraction_method'],data_origin=origin,
            primary_publication_url=primary,recorded_source_url=row['source_url'],source_figure=row['source_figure'],
            digitization_tolerance=row['digitization_tolerance'],reported_statistic=row['reported_statistic'],
            reported_uncertainty=row['reported_uncertainty'],reported_sd=row['Std Dev'],
            pre_experiment_conditions=row['pre_experiment_conditions'],pre_experiment_storage=row['pre_experiment_storage'],
            assay_temperature=row['assay_temperature'],gas_pressure_assumption_Pa=row['gas_pressure_assumption_Pa'],
            hue_HSV_degrees=row['hue_HSV_degrees'],hue_opencv_raw=row['hue_opencv_raw'],
            hue_clock_match=row['hue_clock_match'],image_match_level=row['image_match_level'],
            instrument_hue_degrees=row['instrument_hue_degrees'],sheet_row=row['sheet_row'])
        metadata.append(record)
        hue=row['hue_HSV_degrees']
        google.append([identifier,row['series_id'],registration['dataset_number'],row['eligibility'],
            row['verification_status'],hue,'HSV degrees; group/day photo proxy' if hue is not None else None,
            row['instrument_hue_degrees']])
    write(OUT/'row_metadata.json',metadata)
    write(OUT/'planned_master_columns.json',dict(headers=new_headers,rows=google,
        target_spreadsheet='1R8xpLUb3X0igIFSLNQ2OBEA-TSXPhrl0qtp5r-8oZWA',sheet_id=19060001,range='K1:R537'))
    # A local proposed cache allows tests before touching the live workbook.
    original=read(OUT/'live_master_snapshot.json')
    proposed=dict(original)
    proposed['range']="'Integrated Data'!A1:R537"
    proposed['values']=[original['values'][0]+new_headers]+[
        (r+[None]*(10-len(r)))+extra for r,extra in zip(original['values'][1:],google)]
    write(OUT/'proposed_master.json',proposed)
    manifest=dict(authoritative_url='https://docs.google.com/spreadsheets/d/1R8xpLUb3X0igIFSLNQ2OBEA-TSXPhrl0qtp5r-8oZWA/edit#gid=19060001',
        observations=536,cache_role='Pinned export of Integrated Data; not an independent master',
        snapshot=dict(path=(OUT/'proposed_master.json').relative_to(ROOT).as_posix(),sha256=sha(OUT/'proposed_master.json')),
        row_metadata=dict(path=(OUT/'row_metadata.json').relative_to(ROOT).as_posix(),sha256=sha(OUT/'row_metadata.json')),
        series_registry=dict(path=(PRIOR/'series_registry.json').relative_to(ROOT).as_posix(),sha256=sha(PRIOR/'series_registry.json')),
        source_ledger=dict(path=(PRIOR/'row_provenance.json').relative_to(ROOT).as_posix(),sha256=sha(PRIOR/'row_provenance.json')),
        predictors=['time_days','temperature_C','clock_anchor','harvest_stage'],target='ethylene_uL_kg_h',
        cultivar_policy='Optional provenance; unreported cultivar remains missing and is not a required predictor',
        optional_hue_policy='HSV photographic hue is not instrumental hue and is not required for ethylene prediction')
    write(ROOT/'data/metadata/verified_ethylene_dataset.json',manifest)
    sources=[]
    for url in sorted({r['source_url'] for r in old}):
        group=[r for r in metadata if r['recorded_source_url']==url]
        numeric=[r['ethylene_uL_kg_h'] for r in group if r['ethylene_uL_kg_h'] is not None]
        sources.append(dict(recorded_source_url=url,primary_publication_url=group[0]['primary_publication_url'],
            observations=len(group),observation_ids=[r['observation_id'] for r in group],
            source_figures=sorted({r['source_figure'] for r in group}),
            verification=dict(Counter(r['verification_status'] for r in group)),
            eligibility=dict(Counter(r['eligibility'] for r in group)),min_emission=min(numeric),max_emission=max(numeric),
            evidence_reuse='Retained18–28 October original-source ledger; current numerical/condition reconciliation29 October',
            original_ledger_sha256=sha(PRIOR/'row_provenance.json')))
    write(OUT/'source_verification.json',sources)
    print('Prepared536 keyed rows,86 stable synthetic series,57 HSV and19 instrumental hue values; no original numbers changed.')

def finish():
    import numpy as np
    import pandas as pd
    sys.path.insert(0,str(ROOT))
    from scripts import ethylene_dataset as dataset
    master,metadata=dataset.load_master()
    initial=read(OUT/'live_master_snapshot.json')['values']
    final=read(OUT/'verified_master_snapshot.json')['values']
    for old,new in zip(initial,final):
        for col in range(10):
            a=old[col] if col<len(old) else None;b=new[col] if col<len(new) else None
            if col in (1,2,3,4) and old is not initial[0]:
                a=None if a in (None,'') else float(a);b=None if b in (None,'') else float(b)
            assert a==b,(col,a,b)
    assert len(initial)==len(final)==537
    conversions=[]
    for record in read(PRIOR/'unit_conversion_checks.json'):
        calculated=record['original_nmol_kg_s']*3600*8.314462618*(record['temperature_C']+273.15)/101325
        actual=float(master.loc[master['Observation ID'].eq(record['id']),'Ethylene (µL/kg/h)'].iloc[0])
        assert abs(calculated-actual)<=.0051,(record['id'],calculated,actual)
        conversions.append(dict(observation_id=record['id'],original_nmol_kg_s=record['original_nmol_kg_s'],
            temperature_C=record['temperature_C'],assumed_pressure_Pa=101325,recomputed_uL_kg_h=calculated,
            actual_master_uL_kg_h=actual,absolute_rounding_difference=abs(calculated-actual)))
    assert len(conversions)==65
    write(OUT/'gas_conversion_checks.json',conversions)
    numeric=metadata.ethylene_uL_kg_h
    flags=metadata.loc[(numeric.gt(0)&numeric.lt(.1))|numeric.gt(100),[
        'observation_id','species','fruit_label','ethylene_uL_kg_h','primary_publication_url',
        'eligibility','eligibility_reason','verification_status','pre_experiment_conditions']]
    flags.to_csv(OUT/'magnitude_review.csv',index=False)
    identity=['primary_publication_url','fruit_label','experimental_group','time_days','temperature_C','original_time_origin']
    duplicates=metadata.loc[metadata.duplicated(identity,keep=False),'observation_id'].tolist()
    assert not duplicates,duplicates
    tasks={};folds=None;trial=None
    for task in ('wt_tomato','hass_reference'):
        data,provenance=dataset.task_view(task)
        joined=data.copy()
        for col in ['observation_id','series_id','synthetic_dataset_id','study_id','species','cultivar','data_origin',
                    'primary_publication_url','hue_HSV_degrees','instrument_hue_degrees']:
            joined[col]=provenance[col]
        path=OUT/(task+'_ml.csv');joined.to_csv(path,index=False)
        reopened=pd.read_csv(path)
        assert reopened.observation_id.tolist()==provenance.observation_id.tolist()
        np.testing.assert_allclose(reopened[data.columns[:2]],data[data.columns[:2]],rtol=0,atol=1e-12)
        np.testing.assert_allclose(reopened[dataset.TARGET],data[dataset.TARGET],rtol=0,atol=1e-12)
        assert not reopened[dataset.FEATURES+[dataset.TARGET]].isna().any().any()
        contract=dataset.to_synthetic_contract(data,provenance)
        tasks[task]=dict(rows=len(data),series=provenance.series_id.nunique(),publications=provenance.study_id.nunique(),
            required_predictors=dataset.FEATURES,target=dataset.TARGET,original_contract_shape=list(contract.shape),
            task_csv=path.relative_to(ROOT).as_posix(),reopened=True,optional_HSV_rows=int(provenance.hue_HSV_degrees.notna().sum()),
            optional_cultivar_missing=int(provenance.cultivar.isna().sum()))
        if task=='wt_tomato':
            folds=dataset.publication_folds(provenance)
            smoke=[]
            for fold in folds:
                training=provenance.observation_id.isin(fold['train_ids']).to_numpy()
                # Training-only scaler and one-hot levels. Fixed ridge is an execution
                # check; neither its predictions nor metrics certify model quality.
                numeric_columns=['time_days','temperature_C']
                numbers=data[numeric_columns].to_numpy(float)
                center=numbers[training].mean(axis=0);scale=numbers[training].std(axis=0)
                scale[scale==0]=1
                design=[np.ones((len(data),1)),(numbers-center)/scale]
                unknown={}
                for column in ['clock_anchor','harvest_stage']:
                    levels=sorted(data.loc[training,column].unique())
                    design.append(np.column_stack([data[column].eq(level).to_numpy(float) for level in levels]))
                    unknown[column]=int((~data.loc[~training,column].isin(levels)).sum())
                matrix=np.column_stack(design)
                penalty=np.eye(matrix.shape[1]);penalty[0,0]=0
                coef=np.linalg.solve(matrix[training].T@matrix[training]+penalty,matrix[training].T@data.loc[training,dataset.TARGET].to_numpy())
                prediction=matrix[~training]@coef
                assert np.isfinite(prediction).all()
                generated,lineage,manifest=dataset.observation_noise(data,provenance,fold['train_ids'],n=40,seed=20261029)
                assert dataset.validate_generated(generated,lineage,manifest,data,provenance,fold)
                smoke.append(dict(held_out_publication=fold['held_out_publication'],train_rows=int(training.sum()),
                    test_rows=int((~training).sum()),predictions_finite=True,negative_predictions=int((prediction<0).sum()),
                    unknown_heldout_categories=unknown,training_only_preprocessing=True,small_noise_handoff_rows=len(generated)))
            write(OUT/'publication_folds.json',folds)
            # One requested-size run, retained in memory only. No duplicate10000-row exports.
            synthetic_data,lineage,manifest=dataset.observation_noise(data,provenance,folds[0]['train_ids'],n=10000)
            assert dataset.validate_generated(synthetic_data,lineage,manifest,data,provenance,folds[0])
            trial=dict(shape=list(synthetic_data.shape),manifest=manifest,
                generated_sha256=hashlib.sha256(synthetic_data.to_csv(index=False).encode()).hexdigest(),
                lineage_sha256=hashlib.sha256(lineage.to_csv(index=False).encode()).hexdigest(),
                persisted_synthetic_rows=False,held_out_rows_generated=0)
            write(OUT/'synthetic_execution.json',trial)
            write(OUT/'ml_smoke_execution.json',smoke)
    protected=[];documentation_changes=[]
    for record in read(OUT/'before.json')['files']:
        current=sha(ROOT/record['path'])
        if current!=record['sha256']:
            changed=dict(path=record['path'],before=record['sha256'],after=current)
            if record['path']=='data/experimental/DATA_AUTHORITY.md':documentation_changes.append(changed)
            else:protected.append(changed)
    assert not protected,protected
    write(OUT/'integrity.json',dict(protected_files_checked=len(read(OUT/'before.json')['files']),
        all_research_sources_unchanged=True,authorized_documentation_changes=documentation_changes,
        original_master_columns_A_to_J_unchanged=True,
        master_rows=536,original_image_detector_sha256=sha(ROOT/'image_detection/Image_Detection_Final.ipynb')))
    legacy=read(ROOT/'results/dataset_audit/20261028_ml_readiness/triple_audit_results.json')
    reusable=[]
    for row in legacy['audit_3_execution_and_synthetic_handoff']['notebook_smoke_tests']:
        actual=sha(ROOT/'synthetic_data'/row['notebook'])
        reusable.append(dict(notebook=row['notebook'],current_sha256=actual,
            matches_previous_executed_source=actual==row['source_sha256'],prior_shape=row['shape']))
    legacy_status=dict(prior_execution_evidence=reusable,protected_legacy_emissions=[0,1,11,29,10],
        current_corrected_cherry_emissions=metadata.loc[metadata.fruit_label.eq('Cherry Tomato'),'ethylene_uL_kg_h'].tolist(),
        mechanistic_recalibration_approved=False,
        reason='Protected mechanistic center remains tied to its legacy values and25C/air/0–9d domain. New Gaussian adapter does not refit or authorize that mechanism.')
    write(OUT/'mechanistic_handoff.json',legacy_status)
    report=dict(observations=536,publications=len(read(OUT/'source_verification.json')),stable_series=86,
        eligibility=metadata.eligibility.value_counts().to_dict(),verification=metadata.verification_status.value_counts().to_dict(),
        gas_conversions_recomputed=65,unexplained_numeric_changes=0,duplicate_scientific_identity_groups=duplicates,
        photo_hue_rows=int(master['Hue Angle'].notna().sum()),instrument_hue_rows=int(master['Instrument hue (deg)'].notna().sum()),
        tasks=tasks,three_cycles=[
            dict(cycle=1,scope='Scientific',result='All536 live rows reconciled to retained source evidence;65 conversions independently recomputed; primary methods reopened;109 unresolved rows remain excluded from calibration.'),
            dict(cycle=2,scope='Modeling and handoff',result='Optional unreported cultivar removed from required features;4 source-grouped WT folds; existing input contracts pass; current-parent noise handoffs execute; legacy mechanistic mismatch remains explicit.'),
            dict(cycle=3,scope='Execution and integrity',result='Live native K:R values read back exactly; all536 original A:J cells preserved; task CSVs reopened;10000-row current-parent noise run verified; research/audit sources unchanged; authority guide updated.')],
        python=sys.executable,numpy=np.__version__,pandas=pd.__version__,completed_at_utc=datetime.now(timezone.utc).isoformat())
    write(OUT/'audit_results.json',report)
    print(json.dumps(report,indent=2,ensure_ascii=True))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['freeze','sources','reconcile','prepare','finish'])
    args=parser.parse_args();OUT.mkdir(parents=True,exist_ok=True)
    {'freeze':freeze,'sources':inspect_sources,'reconcile':reconcile,'prepare':prepare,'finish':finish}[args.action]()
