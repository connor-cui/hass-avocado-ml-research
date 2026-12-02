"""Targeted current-master, optional-feature and synthetic-lineage regressions."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import ethylene_dataset as dataset

class VerifiedDatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.master,cls.metadata=dataset.load_master()
        cls.real,cls.provenance=dataset.task_view()
        cls.fold=next(f for f in dataset.publication_folds(cls.provenance)
                      if len(set(cls.provenance.loc[cls.provenance.observation_id.isin(f['train_ids']),'study_id']))==3)

    def generated(self):
        return dataset.observation_noise(self.real,self.provenance,self.fold['train_ids'],n=64,seed=7)

    def test_all_observations_and_stable_series_survive(self):
        self.assertEqual(len(self.master),536)
        self.assertEqual(self.metadata.observation_id.nunique(),536)
        self.assertEqual(self.metadata.series_id.nunique(),86)
        self.assertEqual(self.metadata.groupby('series_id').synthetic_dataset_id.nunique().max(),1)
        self.assertEqual(self.metadata[['series_id','synthetic_dataset_id']].drop_duplicates().synthetic_dataset_id.nunique(),86)

    def test_typed_values_and_species_order(self):
        self.assertTrue(pd.api.types.is_numeric_dtype(self.master['Ethylene (µL/kg/h)']))
        ranks=self.metadata.species.map(lambda v:0 if v=='avocado' else 1 if v=='tomato' else 2)
        self.assertTrue(np.all(np.diff(ranks)>=0))
        self.assertEqual(self.metadata.eligibility.value_counts().to_dict(),{'Limited-use':266,'Conditional':122,'Excluded':109,'Primary':39})

    def test_task_features_are_complete_without_invented_cultivar(self):
        self.assertEqual(len(self.real),27)
        self.assertEqual(list(self.real.columns),dataset.FEATURES+[dataset.TARGET])
        self.assertFalse(self.real.isna().any().any())
        self.assertNotIn('cultivar',dataset.FEATURES)
        self.assertTrue(self.provenance.loc[self.provenance.fruit_label.eq('Cherry Tomato'),'cultivar'].isna().all())
        hass,provenance=dataset.task_view('hass_reference')
        self.assertEqual(len(hass),12);self.assertEqual(dataset.publication_folds(provenance),[])

    def test_hue_representations_remain_distinct(self):
        self.assertEqual(self.master['Hue Angle'].notna().sum(),57)
        self.assertEqual(self.master['Instrument hue (deg)'].notna().sum(),19)
        valid=self.metadata.hue_HSV_degrees.notna()
        np.testing.assert_allclose(self.metadata.loc[valid,'hue_HSV_degrees'],2*self.metadata.loc[valid,'hue_opencv_raw'])

    def test_all_65_digitizations_are_labeled_correctly(self):
        rows=self.metadata.loc[self.metadata.recorded_source_url.str.contains('postharvbio.2017.10.002',regex=False)]
        self.assertEqual(len(rows),65)
        self.assertTrue(rows.data_origin.eq('digitized_real').all())

    def test_existing_synthetic_input_contract_accepts_real_views(self):
        for task in ('wt_tomato','hass_reference'):
            real,provenance=dataset.task_view(task)
            contract=dataset.to_synthetic_contract(real,provenance)
            self.assertEqual(contract.shape,(len(real),8))
            self.assertTrue(contract['Ethylene (ppm)'].isna().all())
            self.assertTrue(contract['Std Dev'].isna().all())
            np.testing.assert_array_equal(contract[dataset.TARGET.replace('ethylene_uL_kg_h','Ethylene (µL/kg/h)')],real[dataset.TARGET])

    def test_noise_runs_from_current_values_and_keeps_time_conditions(self):
        synthetic,lineage,manifest=self.generated()
        self.assertEqual(synthetic.shape,(64,5))
        self.assertEqual(len(lineage),64)
        self.assertFalse(set(lineage.parent_observation_id)&set(self.fold['test_ids']))
        parent=self.real.copy();parent.index=self.provenance.observation_id
        np.testing.assert_array_equal(synthetic[dataset.FEATURES],parent.loc[lineage.parent_observation_id,dataset.FEATURES])
        self.assertTrue(dataset.validate_generated(synthetic,lineage,manifest,self.real,self.provenance,self.fold))
        zero=parent.loc[lineage.parent_observation_id,dataset.TARGET].to_numpy()==0
        self.assertTrue(synthetic.loc[zero,dataset.TARGET].eq(0).all())

    def test_noise_is_reproducible_under_master_reordering(self):
        one,meta,manifest=self.generated()
        order=np.arange(len(self.real))[::-1]
        two,other,other_manifest=dataset.observation_noise(self.real.iloc[order].reset_index(drop=True),
            self.provenance.iloc[order].reset_index(drop=True),self.fold['train_ids'],n=64,seed=7)
        pd.testing.assert_frame_equal(one,two);pd.testing.assert_frame_equal(meta,other)
        self.assertEqual(manifest,other_manifest)

    def test_changed_target_or_metadata_invalidates_lineage(self):
        values,lineage,manifest=self.generated()
        changed=self.real.copy();index=self.provenance.index[self.provenance.observation_id.eq(manifest['parent_ids'][0])][0]
        changed.loc[index,dataset.TARGET]+=.5
        with self.assertRaisesRegex(ValueError,'Stale'):dataset.validate_generated(values,lineage,manifest,changed,self.provenance,self.fold)
        meta=self.provenance.copy();meta.loc[index,'experimental_group']='changed treatment'
        with self.assertRaisesRegex(ValueError,'Stale'):dataset.validate_generated(values,lineage,manifest,self.real,meta,self.fold)

    def test_heldout_and_same_publication_leakage_are_rejected(self):
        values,lineage,manifest=self.generated()
        altered=copy.deepcopy(manifest);altered['parent_ids'].append(self.fold['test_ids'][0])
        with self.assertRaises(ValueError):dataset.validate_generated(values,lineage,altered,self.real,self.provenance,self.fold)
        fake=dict(train_ids=self.provenance.observation_id.tolist()[:-1],test_ids=self.provenance.observation_id.tolist()[-1:])
        with self.assertRaisesRegex(ValueError,'publication'):dataset.validate_generated(values,lineage,manifest,self.real,self.provenance,fake)

    def test_corrupt_synthetic_values_schema_or_ids_cannot_pass(self):
        values,lineage,manifest=self.generated()
        edited=values.copy();edited.loc[0,dataset.TARGET]+=1
        with self.assertRaises(ValueError):dataset.validate_generated(edited,lineage,manifest,self.real,self.provenance,self.fold)
        edited=lineage.copy();edited.loc[0,'synthetic_id']='wrong'
        with self.assertRaises(ValueError):dataset.validate_generated(values,edited,manifest,self.real,self.provenance,self.fold)
        with self.assertRaises(ValueError):dataset.validate_task(self.real.assign(temperature_C=np.nan),self.provenance)
        with self.assertRaises(ValueError):dataset.validate_task(self.real.assign(time_days=True),self.provenance)
        with self.assertRaises(ValueError):dataset.observation_noise(self.real,self.provenance,[],n=2)

    def test_master_ids_can_be_reordered_but_not_replaced(self):
        manifest=json.loads(dataset.MANIFEST.read_text())
        original=json.loads((ROOT/manifest['snapshot']['path']).read_text(encoding='utf8'))
        with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as directory:
            folder=Path(directory);snapshot=folder/'snapshot.json';config=folder/'manifest.json'
            original['values'][1:]=original['values'][1:][::-1]
            snapshot.write_text(json.dumps(original),encoding='utf8')
            manifest['snapshot']=dict(path=str(snapshot),sha256=hashlib.sha256(snapshot.read_bytes()).hexdigest())
            config.write_text(json.dumps(manifest),encoding='utf8')
            table,metadata=dataset.load_master(config)
            self.assertEqual(table.iloc[0]['Observation ID'],self.master.iloc[-1]['Observation ID'])
            self.assertEqual(metadata.iloc[0].observation_id,self.metadata.iloc[-1].observation_id)
            original['values'][1][10]='ECLN-unknown'
            snapshot.write_text(json.dumps(original),encoding='utf8')
            manifest['snapshot']['sha256']=hashlib.sha256(snapshot.read_bytes()).hexdigest()
            config.write_text(json.dumps(manifest),encoding='utf8')
            with self.assertRaises(ValueError):dataset.load_master(config)

    def test_source_ledger_hash_is_enforced(self):
        manifest=json.loads(dataset.MANIFEST.read_text())
        with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as directory:
            folder=Path(directory);changed=folder/'changed_ledger.json';config=folder/'manifest.json'
            changed.write_text('[]',encoding='utf8')
            manifest['source_ledger']['path']=str(changed)
            config.write_text(json.dumps(manifest),encoding='utf8')
            with self.assertRaisesRegex(ValueError,'source_ledger changed'):dataset.load_master(config)

    def test_edited_or_misaligned_real_rows_are_not_reviewed_inputs(self):
        changed=self.real.copy();changed.loc[0,dataset.TARGET]+=.1
        with self.assertRaisesRegex(ValueError,'reviewed provenance'):
            dataset.observation_noise(changed,self.provenance,self.fold['train_ids'],n=5)
        with self.assertRaisesRegex(ValueError,'row alignment'):
            dataset.validate_task(self.real.iloc[::-1].reset_index(drop=True),self.provenance)

if __name__=='__main__':unittest.main(verbosity=2)
