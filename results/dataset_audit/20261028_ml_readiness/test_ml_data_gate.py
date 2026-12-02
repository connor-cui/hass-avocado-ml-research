"""Real-file checks plus explicitly fictional synthetic-lineage fixtures."""
from pathlib import Path
import copy,json,unittest
import numpy as np
from ml_data_gate import load_real,validate_table,validate_synthetic,calibration_fingerprint
P=Path(__file__).parent

class MLReadinessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.real,cls.prov=load_real(P)
        cls.folds=json.loads((P/'publication_folds.json').read_text())

    def fixture(self):
        # Test-only records; never exported as experimental/synthetic research data.
        parent=self.prov.observation_id.iloc[0]
        fold=next(f for f in self.folds if parent in f['train_ids'])
        data=self.real.iloc[[0]].copy()
        manifest=dict(generator_sha256='UNIT_TEST_APPROVED_HASH',data_origin='synthetic',partition='train',target_unit='µL/kg/h',time_unit='days',calibration_parent_ids=[parent],calibration_fingerprint=calibration_fingerprint(self.real,self.prov,[parent]),rows=[{'synthetic_id':'UNIT_TEST_ROW','trajectory_id':'UNIT_TEST_CURVE'}])
        return data,manifest,fold

    def check(self,data,manifest,fold,approved=('UNIT_TEST_APPROVED_HASH',)):
        return validate_synthetic(data,manifest,self.real,self.prov,fold,approved)

    def test_all_real_rows_load_and_hass_stays_separate(self):
        h,p=load_real(P,'hass_reference')
        self.assertEqual(len(self.real),27);self.assertEqual(len(h),12)
        self.assertTrue(self.prov.species.eq('tomato').all())
        self.assertTrue(p.species.eq('avocado').all())

    def test_valid_fixture_and_current_unapproved_generators(self):
        d,m,f=self.fixture();self.assertTrue(self.check(d,m,f))
        with self.assertRaisesRegex(ValueError,'Generator'):
            self.check(d,m,f,approved=())

    def test_missing_infinite_negative_and_boolean_data_rejected(self):
        for col,v in [('time_days',np.nan),('temperature_C',np.inf),('ethylene_uL_kg_h',-1),('time_days',True),('cultivar','')]:
            d,m,f=self.fixture();d[col]=v
            with self.subTest(column=col,value=v),self.assertRaises(ValueError):self.check(d,m,f)

    def test_target_and_predictor_schema_is_exact(self):
        d,m,f=self.fixture();d=d.drop(columns='ethylene_uL_kg_h')
        with self.assertRaisesRegex(ValueError,'schema'):self.check(d,m,f)

    def test_units_and_synthetic_test_partition_rejected(self):
        for key,value in [('target_unit','ppm'),('time_unit','hours'),('partition','test'),('data_origin','author_reported_real')]:
            d,m,f=self.fixture();m[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):self.check(d,m,f)

    def test_held_out_parent_rejected_even_with_matching_hash(self):
        d,m,f=self.fixture();m['calibration_parent_ids']=[f['test_ids'][0]]
        m['calibration_fingerprint']=calibration_fingerprint(self.real,self.prov,m['calibration_parent_ids'])
        with self.assertRaisesRegex(ValueError,'held-out'):self.check(d,m,f)

    def test_old_calibration_values_cannot_pass_new_real_fingerprint(self):
        d,m,f=self.fixture();m['calibration_fingerprint']='legacy-calibration-version'
        with self.assertRaisesRegex(ValueError,'calibration inputs differ'):self.check(d,m,f)

    def test_duplicate_parent_ids_and_duplicate_synthetic_rows_rejected(self):
        d,m,f=self.fixture();m['calibration_parent_ids']*=2
        with self.assertRaisesRegex(ValueError,'unique'):self.check(d,m,f)
        d,m,f=self.fixture();import pandas as pd
        d=pd.concat([d,d],ignore_index=True);m['rows']*=2
        with self.assertRaisesRegex(ValueError,'Duplicate'):self.check(d,m,f)

    def test_missing_row_lineage_rejected(self):
        d,m,f=self.fixture();m['rows']=[]
        with self.assertRaisesRegex(ValueError,'Each synthetic row'):self.check(d,m,f)

    def test_new_temperature_and_unreviewed_time_extrapolation_rejected(self):
        for col,value in [('temperature_C',30),('time_days',999),('cultivar','UNKNOWN_OTHER')]:
            d,m,f=self.fixture();d[col]=value
            with self.subTest(col=col),self.assertRaises(ValueError):self.check(d,m,f)

    def test_publication_folds_partition_every_real_row(self):
        ids=set(self.prov.observation_id)
        for f in self.folds:
            self.assertEqual(set(f['train_ids'])|set(f['test_ids']),ids)
            self.assertFalse(set(f['train_ids'])&set(f['test_ids']))
            groups=self.prov.set_index('observation_id').publication_group
            self.assertFalse(set(groups.loc[f['train_ids']])&set(groups.loc[f['test_ids']]))

if __name__=='__main__':unittest.main(verbosity=2)
