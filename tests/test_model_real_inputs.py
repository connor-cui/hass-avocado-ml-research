"""Prevent silent loss of imaginary components at the public model boundary."""
from pathlib import Path
import json
import sys
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
import io

import numpy as np
import scipy

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from model import ethylene_model_core as core


def notebook_model():
    notebook=json.loads((ROOT/'model/baseline/Synthetic_Data_Tomato.ipynb').read_text(encoding='utf-8'))
    source='\n'.join(''.join(c['source']) for c in notebook['cells'] if c['cell_type']=='code'
                     and 'model-definition' in c.get('metadata',{}).get('tags',[]))
    namespace={};exec(compile(source,'current tomato definitions','exec'),namespace)
    return namespace


class RealModelInputTests(unittest.TestCase):
    def test_evaluation_rejects_a_kernel_with_different_numerical_packages(self):
        notebook=json.loads((ROOT/'model/validation/Chat_Tomato_Validation.ipynb').read_text(encoding='utf-8'))
        loading_source=next(''.join(c['source']) for c in notebook['cells']
                            if c['cell_type']=='code')
        # A version mismatch must stop loading before any old checkpoint can
        # be reused or mixed with fits from the active environment.
        with patch.object(scipy,'__version__','audit-mismatched-version'),redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(RuntimeError,'version|kernel|environment'):
                exec(compile(loading_source,'evaluation runtime identity fixture','exec'),{})

    def test_complex_inputs_are_rejected_before_the_solver(self):
        for scope in [core.__dict__,notebook_model()]:
            p=core.FITTED_PARAMETERS.copy()
            for parameters,times in [(p.astype(complex)+1.j,[0.,3.]),
                                     (p,np.array([0.,3.+1.j]))]:
                with self.subTest(parameters=parameters,times=times),patch.dict(
                    scope,solve_ivp=lambda *a,**k:self.fail('Complex input reached the solver')
                ),self.assertRaisesRegex(ValueError,'real'):
                    scope['simulate'](parameters,times)

    def test_booleans_dates_and_durations_are_not_numeric_days(self):
        for scope in [core.__dict__,notebook_model()]:
            for times in [np.array([False,True]),np.array([0,3],dtype='timedelta64[h]'),
                          np.array(['1970-01-01','1970-01-04'],dtype='datetime64[D]')]:
                with self.subTest(dtype=times.dtype),patch.dict(
                    scope,solve_ivp=lambda *a,**k:self.fail('Unconverted date/duration reached the solver')
                ),self.assertRaisesRegex(ValueError,'days'):
                    scope['simulate'](core.FITTED_PARAMETERS,times)

    def test_valid_real_inputs_still_match_the_frozen_calibration(self):
        model=notebook_model();times=np.array([0.,3.,5.,7.,9.])
        # Compare with the saved pre-repair implementation as well as the two
        # current interfaces, so matching copies cannot conceal an output change.
        before_path=ROOT/'results/model/project_audit_20261021/before/model/ethylene_model_core.py'
        original={};exec(compile(before_path.read_text(encoding='utf-8'),'pre-repair model','exec'),original)
        for multipliers in [np.ones(5),[.95,1.05,1.02,.99,1.01],[1.05,.95,.98,1.01,.99]]:
            parameters=core.FITTED_PARAMETERS*np.asarray(multipliers)
            expected_states,expected_emission=original['simulate'](parameters,times)
            for simulate in [core.simulate,model['simulate']]:
                states,emission=simulate(parameters,times)
                np.testing.assert_array_equal(states,expected_states)
                np.testing.assert_array_equal(emission,expected_emission)
        np.testing.assert_array_equal(model['ethylene_obs'],[0.,1.,11.,29.,10.])
        np.testing.assert_array_equal(model['hue_obs'],[65.38,51.56,33.72,23.38,14.12])

    def test_fitting_does_not_strip_time_units_before_simulation(self):
        model=notebook_model()
        for times in [np.array([0,3],dtype='timedelta64[h]'),
                      np.array(['1970-01-01','1970-01-04'],dtype='datetime64[D]')]:
            with self.subTest(dtype=times.dtype),patch.dict(
                model,least_squares=lambda *a,**k:self.fail('Unconverted times reached fitting')
            ),self.assertRaisesRegex(ValueError,'days'):
                model['fit_data'](times,core.ethylene_obs[:2],core.hue_obs[:2])


if __name__=='__main__':unittest.main(verbosity=2)
