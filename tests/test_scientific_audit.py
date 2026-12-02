"""Independent scientific checks and regressions for Task 3 repairs.

Fixtures are mathematical/color examples, never new tomato measurements.
"""
import ast
from dataclasses import replace
import json
import math
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import subprocess

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import cv2
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp, quad
from model import ethylene_model_core as core
try:
    from synthetic_data import gaussian_observation_noise as noise
except ImportError:
    noise = None  # Standalone API retired; current generator is the self-contained notebook.
from synthetic_data import gwanpua2018_ode_parameter_sampling as sampling
from synthetic_data import synthetic_data_io as io


def detector_functions():
    doc = json.loads((ROOT / 'image_detection/Image_Detection_Final.ipynb').read_text(encoding='utf-8'))
    source = '\n'.join(''.join(c['source']) for c in doc['cells'] if c['cell_type'] == 'code')
    tree = ast.parse(source)
    scope = {'np': np, 'cv2': cv2}
    exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef)], type_ignores=[]),
                 'detector scientific tests', 'exec'), scope)
    return scope


def noise_fixture(value=10., sigma=2.):
    data = pd.DataFrame([['001', 0., np.nan, value, 25., sigma, '001', None]], columns=io.COLUMNS)
    meta = pd.DataFrame([dict(source_record_id='fixture', study_id='unit-test', group_id='fixture',
        leakage_group='fixture', cultivar='unknown', genotype='unknown', treatment='fixture',
        time_origin='unknown', temperature_role='fruit_storage', partition='train',
        source_status='measured', image_match_level='none', error_kind='SD')])
    return data, meta


def authoritative_definitions():
    doc=json.loads((ROOT/'model/baseline/Synthetic_Data_Tomato.ipynb').read_text(encoding='utf-8'))
    source='\n'.join(''.join(c['source']) for c in doc['cells'] if c['cell_type']=='code'
                     and 'model-definition' in c.get('metadata',{}).get('tags',[]))
    scope={};exec(compile(source,'authoritative public-interface tests','exec'),scope)
    return scope


def historical_equation_fixture(name):
    """Load definitions/initial constants only, never legacy fits or exports."""
    path=ROOT/'model/validation/review'/name;tree=ast.parse(path.read_text(encoding='utf-8'))
    selected=[]
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(n,ast.Name) and n.id=='fit'
                                               for target in node.targets for n in ast.walk(target)):
            break
        if isinstance(node,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.Assign)):
            selected.append(node)
    scope={'__name__':'historical_unit_fixture'}
    exec(compile(ast.Module(body=selected,type_ignores=[]),'historical definitions only','exec'),scope)
    return scope


class IndependentEquationTests(unittest.TestCase):
    def test_integrated_ethylene_balance_and_climacteric_logit_identity(self):
        # Independent integral constraints from Eqs. 1-2 over an entire fitted
        # trajectory catch sign/scaling errors that isolated derivatives miss.
        from scipy.integrate import simpson
        times=np.linspace(0,9,4001)
        states,_=core.simulate(core.FITTED_PARAMETERS,times,rtol=1e-10,atol=1e-12)
        c,f=states[:2];kd,kc,_=core.effective_rates(core.FITTED_PARAMETERS)
        balance=c[-1]-c[0]-core.FITTED_PARAMETERS[0]*(f[-1]-f[0])+kd*simpson(c-core.C2H4out,x=times)
        self.assertLess(abs(balance),1e-8)
        change=math.log(f[-1]/(1-f[-1]))-math.log(f[0]/(1-f[0]))
        self.assertAlmostEqual(change,kc*simpson(c/(core.Km_clim+c),x=times),places=7)

    def test_archived_four_state_reduction_matches_five_state_equations(self):
        historical=historical_equation_fixture('synthetic_tomato.py')
        p=core.FITTED_PARAMETERS.copy();effective=core.effective_rates(p)
        reduced=np.r_[p[0],effective,p[-1]]
        times=np.array([0.,1.,3.,5.,7.,9.])
        states,outputs=historical['simulate'](historical['pack'](reduced),times,rtol=1e-10,atol=1e-12)
        canonical,emission=core.simulate(p,times,rtol=1e-10,atol=1e-12)
        np.testing.assert_allclose(states[[0,1,3]],canonical[[0,1,4]],rtol=5e-7,atol=5e-7)
        np.testing.assert_allclose(100*states[2],canonical[2],rtol=5e-7,atol=5e-7)
        np.testing.assert_allclose(outputs[:,0],emission,rtol=5e-7,atol=5e-7)

    def test_original_supplied_five_state_derivative_matches_current_equations(self):
        historical=historical_equation_fixture('original_supplied_code.py')
        y=np.array([.003,.24,12.,88.,45.]);p=core.FITTED_PARAMETERS
        expected=core.fruit_model(0.,y,p[0],*core.effective_rates(p))
        actual=historical['fruit_model'](0.,y,core.T,0.,*p[:4])
        np.testing.assert_allclose(actual,expected,rtol=2e-15,atol=1e-15)
    def test_metrics_reject_broadcasting_empty_and_missing_arrays(self):
        scope=authoritative_definitions()
        for observed,predicted in [([1.,2.],[[1.],[2.]]),([],[]),([1.,np.nan],[1.,2.]),([1.],[1.,2.])]:
            with self.subTest(observed=observed),self.assertRaises(ValueError):
                scope['error_metrics'](observed,predicted)
        self.assertEqual(scope['error_metrics']([1.,3.],[2.,2.]),dict(RMSE=1.,MAE=1.))

    def test_fit_and_residuals_reject_misaligned_observations_before_optimization(self):
        scope=authoritative_definitions();q=scope['pack_parameters'](scope['AVOCADO_START'])
        for times,eth,hue in [([0.,3.],[1.],[65.38]),([0.,np.nan],[0.,1.],[65.38,50.]),
                              ([3.,0.],[1.,0.],[50.,65.38]),([0.,3.],[0.,-1.],[65.38,50.])]:
            with self.subTest(times=times),self.assertRaises(ValueError):
                scope['residuals'](q,times,eth,hue)
            with self.assertRaises(ValueError):scope['fit_data'](times,eth,hue)

    def test_closed_form_eight_state_constant_ethylene_limit(self):
        # Independent analytic solution, with production set to zero ONLY in
        # this mathematical fixture. This does not change production bounds.
        ref=sampling._reference_definitions(); times=np.linspace(0,4,25)
        C,f0,Es0,Ps0,F0,Eh0,Ph0,H0=.003,.24,.5,99.5,64.3,1.4,98.6,109.4
        initial=[C,f0,Es0,Ps0,F0,Eh0,Ph0,H0]
        for T in [278.15,293.15]:
            rates=[k*math.exp(-ea/8.314*(1/T-1/283.)) for k,ea in
                   zip([1.36,.35,.09,.1],[19000.,59000.,136000.,275000.])]
            _,kc,ks,kh=rates
            growth=kc*C/(.016+C); a_s=ks*C/(.0019+C); a_h=kh*C/(.00047+C)
            Ps=Ps0*np.exp(-a_s*times); Ph=Ph0*np.exp(-a_h*times)
            integral_s=(Es0+Ps0)*times+Ps0*np.expm1(-a_s*times)/a_s
            integral_h=(Eh0+Ph0)*times+Ph0*np.expm1(-a_h*times)/a_h
            expected=np.array([np.full_like(times,C),1/(1+(1-f0)/f0*np.exp(-growth*times)),
                Es0+Ps0-Ps,Ps,5+(F0-5)*np.exp(-.0045*integral_s),
                Eh0+Ph0-Ph,Ph,29.5+(H0-29.5)*np.exp(-.0021*integral_h)])
            actual=solve_ivp(ref['fruit_model'],(0,4),initial,t_eval=times,
                args=(T,C,0.,1.36,.35,.09,.1),method='DOP853',rtol=1e-11,atol=1e-13)
            self.assertTrue(actual.success)
            np.testing.assert_allclose(actual.y,expected,rtol=2e-9,atol=2e-9)

    def test_closed_form_five_state_no_production_limit(self):
        times=np.linspace(0,4,17);C0,f0,E0,P0,H0=.003,.24,1.4,98.6,65.38
        kd,kc,ke=2.,.35,.1
        C=C0*np.exp(-kd*times)
        f=1/(1+(1-f0)/f0*np.exp(-kc/kd*np.log((.016+C0)/(.016+C))))
        def precursor(t):
            return P0*math.exp(-ke/kd*math.log((.00047+C0)/(.00047+C0*math.exp(-kd*t))))
        precursor_values=np.array([precursor(t) for t in times])
        H=np.array([H0*math.exp(-.0021*quad(lambda s:E0+P0-precursor(s),0,t,
                                          epsabs=1e-11,epsrel=1e-11)[0]) for t in times])
        expected=np.vstack([C,f,E0+P0-precursor_values,precursor_values,H])
        actual=solve_ivp(core.fruit_model,(0,4),[C0,f0,E0,P0,H0],t_eval=times,
                         args=(0.,kd,kc,ke),method='DOP853',rtol=1e-11,atol=1e-13)
        self.assertTrue(actual.success)
        np.testing.assert_allclose(actual.y,expected,rtol=3e-9,atol=3e-9)

    def test_degradation_terms_and_fixed_quality_endpoints(self):
        ref=sampling._reference_definitions()
        ref['kEsoft_deg']=.02;ref['kEHue_deg']=.03  # controlled equation test only
        y=[.003,.24,10.,90.,5.,12.,88.,29.5]
        derivative=ref['fruit_model'](0,y,293.15,0.,.49,1.36,.35,.09,.1)
        self.assertAlmostEqual(derivative[2]+derivative[3],-.02*10.)
        self.assertAlmostEqual(derivative[5]+derivative[6],-.03*12.)
        self.assertEqual(derivative[4],0.);self.assertEqual(derivative[7],0.)

    def test_five_state_derivative_from_paper_equations(self):
        # Eqs. 1,2,8,9,10,11; scalar math, not another call to the implementation.
        y = [.003, .32, 12., 88., 41.]
        p = [.4, 1.2, .3, .07, .32]
        kd, kc, ke = [p[j] * math.exp(-ea/8.314*(1/298.15-1/283.))
                      for j, ea in zip([1, 2, 3], [19000., 59000., 275000.])]
        C, f, E, precursor, hue = y
        df = kc*C/(.016+C)*f*(1-f)
        activation = ke*precursor*C/(.00047+C)
        expected = [.4*df-kd*C, df, activation, -activation, -.0021*E*hue]
        np.testing.assert_allclose(core.fruit_model(0., y, p[0], kd, kc, ke), expected, rtol=2e-15)

    def test_eight_state_derivative_and_temperature_from_paper(self):
        ref = sampling._reference_definitions()
        y = [.003, .32, 10., 90., 45., 12., 88., 70.]
        p = [.49, 1.36, .35, .09, .10]
        for T in [278.15, 283., 293.15, 298.15]:
            rates = [p[j]*math.exp(-ea/8.314*(1/T-1/283.))
                     for j, ea in zip([1, 2, 3, 4], [19000., 59000., 136000., 275000.])]
            kd, kc, ks, kh = rates; C, f, Es, Ps, F, Eh, Ph, H = y
            df = kc*C/(.016+C)*f*(1-f)
            a_s = ks*Ps*C/(.0019+C); a_h = kh*Ph*C/(.00047+C)
            expected = [.49*df+kd*(.001-C), df, a_s, -a_s, -.0045*Es*(F-5.),
                        a_h, -a_h, -.0021*Eh*(H-29.5)]
            with self.subTest(temperature=T):
                np.testing.assert_allclose(ref['fruit_model'](0., y, T, .001, *p), expected, rtol=3e-15)

    def test_efflux_is_not_internal_concentration_or_net_storage_exchange(self):
        ref = sampling._reference_definitions(); C, kd = .003, 2.
        expected = 2.*.003*1e9/(86400.*956.)
        self.assertAlmostEqual(ref['ethylene_efflux'](C, kd), expected, places=14)
        self.assertNotAlmostEqual(expected, C)
        self.assertAlmostEqual(ref['initial_C2H4_from_efflux'](expected, kd), C, places=15)
        # Storage external ethylene belongs in Eq.2; Eq.4 uses a near-empty measurement jar.
        y = [C, .32, .5, 99.5, 64.3, 1.4, 98.6, 109.4]
        a = np.asarray(ref['fruit_model'](0., y, 293.15, 0., .49, 1.36, .35, .09, .1))
        b = np.asarray(ref['fruit_model'](0., y, 293.15, .001, .49, 1.36, .35, .09, .1))
        self.assertGreater(b[0], a[0]); np.testing.assert_array_equal(a[1:], b[1:])

    def test_ideal_gas_conversion_independent_of_storage_temperature(self):
        for T, P in [(273.15, 101325.), (298.15, 90000.)]:
            # 1 nmol -> 1e-9 mol; m3 -> 1e9 microliters; seconds -> hours.
            expected = 1e-9*8.314462618*T/P*1e9*3600
            self.assertAlmostEqual(float(io.convert_emission(1., 'nmol/kg/s',
                gas_temperature_k=T, gas_pressure_pa=P)), expected, places=12)

    def test_incomplete_successful_solver_is_rejected(self):
        fake = SimpleNamespace(success=True, message='truncated test fixture', t=np.array([0.]),
            y=np.array([[1e-6], [.2], [1.4], [98.6], [65.38]]))
        with patch.object(core, 'solve_ivp', return_value=fake), self.assertRaises(RuntimeError):
            core.simulate(core.FITTED_PARAMETERS, [0., 3.])


class ImageMathematicsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.functions = detector_functions()

    def test_red_wrap_and_unequal_pixel_weight(self):
        mean = self.functions['circular_hue_mean']
        self.assertLess(abs(float(self.functions['hue_error'](2*mean([179, 1]), 0.))), 1e-10)
        # A tiny negative angle can round to exactly 360 after modulo.
        self.assertTrue(0 <= mean([5,175]) < 180)
        self.assertLess(abs(float(self.functions['hue_error'](2*mean([5,175]), 0.))), 1e-10)
        expected = np.angle(2*np.exp(1j*np.deg2rad(20))+np.exp(1j*np.deg2rad(80)), deg=True)%360
        self.assertAlmostEqual(2*mean([10, 10, 40]), expected, places=12)

    def test_empty_nonfinite_and_undefined_hue_rejected(self):
        for hues in [[], [np.nan], [np.inf], [-1], [180], [0, 90], [0, 45, 90, 135]]:
            with self.subTest(hues=hues), self.assertRaises(ValueError):
                self.functions['circular_hue_mean'](hues)

    def test_known_fruit_mask_background_and_glare(self):
        # Controlled color fixture, NOT an experimental fruit photograph.
        image = np.full((160, 120, 3), 128, dtype=np.uint8)
        cv2.ellipse(image, (60, 80), (38, 64), 0, 0, 360, (0, 0, 220), -1)
        image[75:85, 55:65] = 255
        measured = self.functions['measure_hue'](image, return_masks=True)
        self.assertLess(abs(float(self.functions['hue_error'](measured['hue'], 0.))), 1e-10)
        self.assertFalse(measured['valid_mask'][80, 60])  # white glare
        self.assertFalse(measured['fruit_mask'][0, 0])  # gray background
        self.assertTrue(measured['valid_mask'][90, 70])
        self.assertEqual(measured['valid_pixels'], int(measured['valid_mask'].sum()))

    def test_bad_image_dtype_and_settings_have_clear_errors(self):
        measure = self.functions['measure_hue']
        for image in [None, np.zeros((0, 2, 3), np.uint8), np.ones((20, 20, 3), np.float32), np.zeros((20, 20), np.uint8)]:
            with self.subTest(image_type=type(image)), self.assertRaises(ValueError): measure(image)
        image = np.full((100, 100, 3), (20, 80, 140), np.uint8)
        for kw in [dict(square_divisor=0), dict(square_divisor=np.nan), dict(glare_pct=101), dict(down_shift=np.inf)]:
            with self.subTest(settings=kw), self.assertRaises(ValueError): measure(image, **kw)

    def test_refreshed_detector_outputs_match_original_algorithm_on_real_inputs(self):
        from itertools import product
        audit=json.loads((ROOT/'results/model/code_audit/audit_state.json').read_text(encoding='utf-8'))
        before=json.loads(next(r['source_before'] for r in audit['inventory']
                               if r['path']=='image_detection/Image_Detection_Final.ipynb'))
        source='\n'.join(''.join(c['source']) for c in before['cells'] if c['cell_type']=='code')
        tree=ast.parse(source);old={'np':np,'cv2':cv2}
        exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),
                     'pre-audit detector equations','exec'),old)
        settings=json.loads((ROOT/'results/image_detection/detector_parameters.json').read_text())
        manifest=pd.read_csv(ROOT/'results/image_detection/image_manifest.csv')
        references={0:65.38,3:51.56,5:33.72,7:23.38,9:14.12}
        origins=json.loads((ROOT/'data/metadata/external_sources.json').read_text())['images']
        originals={int(day):cv2.imread(info['path']) for day,info in origins.items()}
        copies=[(int(row.source_day),cv2.imread(row.path)) for row in manifest.itertuples()]
        for day,image in originals.items():
            actual=self.functions['measure_hue'](image,**settings['parameters'])
            expected=old['measure_hue'](image,**settings['parameters'])
            self.assertEqual(actual,expected)
        scores=[]
        for divisor,shift,glare in product([3.5,5.],[.05,.1],[94,96]):
            kw=dict(square_divisor=divisor,down_shift=shift,glare_pct=glare)
            clean=[old['hue_error'](old['measure_hue'](originals[d],**kw)['hue'],references[d])
                   for d in settings['train_days']]
            noisy=[old['hue_error'](old['measure_hue'](image,**kw)['hue'],references[d]) for d,image in copies]
            scores.append(math.sqrt(.5*np.mean(np.square(clean))+.5*np.mean(np.square(noisy))))
        saved=pd.read_csv(ROOT/'results/image_detection/tuning_scores.csv')
        np.testing.assert_allclose(scores,saved.training_score,rtol=1e-14,atol=1e-14)
        best=int(np.argmin(scores));self.assertEqual(best,3)
        table=pd.read_csv(ROOT/'results/image_detection/original_image_results.csv')
        expected_hues=[old['measure_hue'](originals[int(d)],**settings['parameters'])['hue'] for d in table.day]
        np.testing.assert_allclose(expected_hues,table.tuned_hue,rtol=1e-14,atol=1e-14)
        drift=[]
        for day,image in copies:
            value=old['measure_hue'](image,**settings['parameters'])['hue']
            original=old['measure_hue'](originals[day],**settings['parameters'])['hue']
            drift.append(float(old['hue_error'](value,original)))
        np.testing.assert_allclose(drift,manifest.hue_drift_from_original,rtol=1e-12,atol=1e-12)


class StatisticalAndIOTests(unittest.TestCase):
    def test_validation_retains_failed_training_and_prediction_with_complete_columns(self):
        doc=json.loads((ROOT/'model/validation/Chat_Tomato_Validation.ipynb').read_text(encoding='utf-8'))
        source=next(''.join(c['source']) for c in doc['cells'] if c['cell_type']=='code' and 'def evaluate_fold' in ''.join(c['source']))
        nodes=[n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)]
        scope={'np':np,'pd':pd,'t_obs':core.t_obs,'ethylene_obs':core.ethylene_obs,
               'hue_obs':core.hue_obs,'RANDOM_SEED':2026,'fit_cache':{},'PARAMETER_NAMES':core.PARAMETER_NAMES,
               'model':{'unpack_parameters':core.unpack_parameters,'lower':core.lower,'upper':core.upper},
               'fit_data':lambda *args,**kw:(_ for _ in ()).throw(RuntimeError('deliberate failed fit'))}
        exec(compile(ast.Module(body=nodes,type_ignores=[]),'validation failure tests','exec'),scope)
        scope['save_checkpoint']=lambda:None
        record=scope['evaluate_fold']([0,1,2],3,'forward')
        self.assertEqual(record['status'],'failed');self.assertIn('deliberate failed fit',record['failure_reason'])
        self.assertIn('weak_identifiability',record);self.assertIn('at_bound',record)
        fit=SimpleNamespace(x=core.pack_parameters(core.FITTED_PARAMETERS),cost=.1)
        scope['fit_cache']={};scope['fit_data']=lambda *args,**kw:(fit,pd.DataFrame(),pd.DataFrame())
        scope['simulate']=lambda *args,**kw:(_ for _ in ()).throw(RuntimeError('deliberate prediction failure'))
        record=scope['evaluate_fold']([0,1,2],3,'forward')
        self.assertEqual(record['status'],'failed');self.assertIn('prediction failure',record['failure_reason'])

    def test_recovery_retains_all_failed_attempts_without_aborting_summary(self):
        doc=json.loads((ROOT/'model/validation/Chat_Tomato_Validation.ipynb').read_text(encoding='utf-8'))
        source=next(''.join(c['source']) for c in doc['cells'] if c['cell_type']=='code' and 'for noise_index,noise_level' in ''.join(c['source']))
        states,emission=core.simulate(core.FITTED_PARAMETERS,core.t_obs)
        q_start=core.pack_parameters(core.AVOCADO_START)
        scope={'np':np,'pd':pd,'NOISE_LEVELS':[.05],'N_RECOVERY_REPLICATES':1,'RANDOM_SEED':2026,
            'checkpoint':{'recovery':{}},'recovery_records':[],'evaluation_records':[],
            'truth_observables':np.vstack([emission,states[4]]),'p_fit':core.FITTED_PARAMETERS,
            'model':{'parameter_candidates':lambda seed:np.array([q_start]),'unpack_parameters':core.unpack_parameters},
            'fit_data':lambda *args,**kw:(_ for _ in ()).throw(RuntimeError('deliberate recovery failure')),
            'save_checkpoint':lambda:None,'t_obs':core.t_obs,'PARAMETER_NAMES':core.PARAMETER_NAMES,
            'display':lambda *args:None}
        exec(compile(source,'recovery failure test','exec'),scope)
        self.assertEqual(len(scope['recovery_records']),1)
        record=scope['recovery_records'][0]
        self.assertEqual(record['status'],'failed');self.assertIn('recovery failure',record['failure_reason'])
        self.assertEqual(len(scope['checkpoint']['recovery']),1)

    @unittest.skipIf(noise is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_numpy_normal_receives_sd_not_variance(self):
        data, meta = noise_fixture(); config = noise.NoiseConfig(replicates=20, seed=123)
        result = noise.generate(data, config, metadata=meta)
        expected = 10.+np.random.default_rng(123).normal(0., 2., 20)
        np.testing.assert_array_equal(result.records.raw_draw, expected)
        self.assertTrue(result.records.sigma.eq(2.).all())

    @unittest.skipIf(noise is None, "Retired standalone API; notebook source contract is tested separately.")
    def test_zero_boundary_bias_matches_explicit_policy(self):
        data, meta = noise_fixture(0., 1.)
        config = noise.NoiseConfig(replicates=3000, seed=321, negative_policy='clip')
        clipped = noise.generate(data, config, metadata=meta)
        rejected = noise.generate(data, replace(config, negative_policy='reject'), metadata=meta)
        self.assertAlmostEqual(float(clipped.data[io.EMISSION].mean()), 1/math.sqrt(2*math.pi), delta=.035)
        self.assertAlmostEqual(float(rejected.data[io.EMISSION].mean()), math.sqrt(2/math.pi), delta=.055)
        self.assertAlmostEqual(float(clipped.data[io.EMISSION].eq(0).mean()), .5, delta=.035)

    def test_environment_output_path_rejected(self):
        with self.assertRaises(ValueError): io.inside_project(ROOT/'tmp/tomato_runtime/forbidden.csv')

    def test_complex_rate_is_not_silently_projected_to_real_and_uncertainty_cannot_overflow(self):
        with self.assertRaisesRegex(ValueError,'real'):
            io.convert_emission(np.array([1.+2.j]),'µL/kg/h')
        with self.assertRaisesRegex(ValueError,'overflow'):
            io.uncertainty_sd(1e308,'SE',sample_size=100,se_conversion_justified=True)

    def test_avocado_enzyme_percentage_units_cannot_be_silently_replaced_by_fractions(self):
        from test_synthetic_data import avocado_config
        config=avocado_config(); initial=np.array(config.initial_state)
        initial[[2,3,5,6]] /= 100
        with self.assertRaisesRegex(ValueError,'100 percent'):
            sampling.ModelAdapter(replace(config,initial_state=tuple(initial)))

    def test_synthetic_state_and_parameter_units_are_explicit(self):
        from test_synthetic_data import tomato_config,context
        result=sampling.generate([0,1],tomato_config(trajectories=1),context=context())
        self.assertEqual(result.settings['parameter_units']['fclim_0'],'fraction')
        self.assertEqual(result.settings['state_units']['EHue'],'percent capacity')
        self.assertEqual(result.settings['state_units']['C2H4'],'mol/m³ of fruit')
        self.assertEqual(result.settings['emission_unit'],'µL/kg/h')
        self.assertEqual(result.settings['time_unit'],'day')

    def test_csv_preserves_numeric_looking_identifiers(self):
        import tempfile
        parent=ROOT/'tmp/code_audit_runtime'; parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=parent) as d:
            data, _ = noise_fixture(); path=Path(d)/'fixture.csv'; data.to_csv(path, index=False)
            loaded=io.read_table(path)
            self.assertEqual(loaded.Fruit.iloc[0], '001'); self.assertEqual(loaded.Reference.iloc[0], '001')

    def test_reference_notebook_output_changes_do_not_change_equations(self):
        path=ROOT/'model/baseline/Model_Final.ipynb'; document=json.loads(path.read_text(encoding='utf-8'))
        document['metadata']['unit_test_output_only']='fictional metadata'
        replacement=json.dumps(document).encode(); original=Path.read_bytes
        def read(p): return replacement if p==path else original(p)
        with patch.object(Path, 'read_bytes', read): self.assertIn('fruit_model', sampling._reference_definitions())

    def test_reference_equation_tampering_is_detected(self):
        path=ROOT/'model/baseline/Model_Final.ipynb';doc=json.loads(path.read_text(encoding='utf-8'))
        for cell in doc['cells']:
            if cell['cell_type']=='code':
                cell['source']=''.join(cell['source']).replace('Km_clim + C2H4','Km_clim + 2*C2H4')
        changed=json.dumps(doc).encode();original=Path.read_bytes
        def read(p):return changed if p==path else original(p)
        with patch.object(Path,'read_bytes',read),self.assertRaisesRegex(RuntimeError,'scientific definitions'):
            sampling._reference_definitions()

    def test_tomato_output_refresh_allowed_but_equation_edit_rejected(self):
        path=ROOT/'model/baseline/Synthetic_Data_Tomato.ipynb';original=Path.read_bytes
        doc=json.loads(path.read_text(encoding='utf-8'));doc['metadata']['unit_test_only']='output change'
        from test_synthetic_data import tomato_config
        changed=json.dumps(doc).encode()
        with patch.object(Path,'read_bytes',lambda p:changed if p==path else original(p)):
            sampling.ModelAdapter(tomato_config())
        for cell in doc['cells']:
            if cell['cell_type']=='code':
                cell['source']=''.join(cell['source']).replace('dC2H4 = Vmax_C2H4 * dfclim','dC2H4 = 2 * Vmax_C2H4 * dfclim')
        changed=json.dumps(doc).encode()
        with patch.object(Path,'read_bytes',lambda p:changed if p==path else original(p)),self.assertRaisesRegex(RuntimeError,'scientific definitions'):
            sampling.ModelAdapter(tomato_config())

    def test_archive_entrypoints_are_safe_and_explain_current_path(self):
        import os
        env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1'
        for name in ['synthetic_tomato.py','original_supplied_code.py']:
            path=ROOT/'model/validation/review'/name
            for cwd in [ROOT,path.parent]:
                result=subprocess.run([sys.executable,str(path)],cwd=cwd,env=env,capture_output=True,text=True,timeout=15)
                self.assertEqual(result.returncode,0,result.stderr)
                self.assertIn('Archived historical source',result.stdout)
                self.assertIn('model/baseline/Synthetic_Data_Tomato.ipynb',result.stdout)


class EvaluationPresentationFailureTests(unittest.TestCase):
    def test_all_failed_validation_can_finish_plots_and_summary_without_writes(self):
        import contextlib
        from io import StringIO
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from matplotlib.figure import Figure
        from unittest.mock import Mock
        doc=json.loads((ROOT/'model/validation/Chat_Tomato_Validation.ipynb').read_text(encoding='utf-8'))
        namespace={'__name__':'all_failure_presentation_fixture'}
        def run(index):
            exec(compile(''.join(doc['cells'][index]['source']),f'failure fixture cell {index}','exec'),namespace)
        with contextlib.redirect_stdout(StringIO()),patch.object(Figure,'savefig'),patch.object(plt,'show'):
            run(2);namespace['display']=lambda *args:None
            run(4);run(6)
            namespace['checkpoint']={'fits':{},'recovery':{}}
            namespace['fit_cache']={}
            namespace['save_checkpoint']=lambda:None
            namespace['fit_data']=Mock(side_effect=RuntimeError('deliberate numerical fixture failure'))
            for index in [8,10,12,14,16,18,20,22,24,26,28,32]:run(index)
        self.assertTrue(namespace['anchored'].status.eq('failed').all())
        self.assertTrue(namespace['forward'].status.eq('failed').all())
        self.assertEqual(len(namespace['recovery']),60)
        self.assertTrue(namespace['recovery'].status.eq('failed').all())
        self.assertIn('0/60',namespace['summary_text'])
        self.assertEqual(plt.get_fignums(),[])


class SavedEvaluationNumericsTests(unittest.TestCase):
    """Recalculate saved diagnostics without fitting or treating them as data."""
    def test_current_checkpoint_objectives_and_recovery_metrics(self):
        import pickle
        model=authoritative_definitions()
        cache=pickle.loads((ROOT/'results/model/validation/tomato_evaluation_checkpoint.pkl').read_bytes())
        self.assertEqual(len(cache['fits']),5)
        self.assertEqual(len(cache['recovery']),60)
        for indices,(fit,diagnostics,screening) in cache['fits'].items():
            if fit is None:
                self.assertFalse(diagnostics.converged.any());continue
            idx=list(indices)
            residual=model['residuals'](fit.x,core.t_obs[idx],core.ethylene_obs[idx],core.hue_obs[idx])
            np.testing.assert_allclose(residual,fit.fun,rtol=1e-10,atol=1e-10)
            self.assertAlmostEqual(.5*float(residual@residual),fit.cost,places=10)
        truth=core.FITTED_PARAMETERS
        dense=pd.read_csv(ROOT/'data/synthetic/cherry_tomato_synthetic.csv').query('scenario_id == 0').day.to_numpy()
        ys,em=model['simulate'](truth,core.t_obs);observed=np.vstack([em,ys[4]])
        ys,em=model['simulate'](truth,dense);expected=np.vstack([em,ys[4]])
        for seed,row in cache['recovery'].items():
            self.assertEqual(seed,row['seed'])
            rng=np.random.default_rng(seed)
            noisy=observed*(1+rng.normal(0,row['noise_level'],observed.shape))
            noisy[:,0]=observed[:,0]
            self.assertEqual(int((noisy<0).sum()),row['clipped_observations'])
            noisy=np.maximum(noisy,0)
            if row['status']!='ok':
                self.assertTrue(row['failure_reason']);continue
            p=np.array([row[name] for name in core.PARAMETER_NAMES])
            r=model['residuals'](model['pack_parameters'](p),core.t_obs,noisy[0],noisy[1])
            self.assertAlmostEqual(.5*float(r@r),row['objective'],places=8)
            ys,em=model['simulate'](p,dense);actual=np.vstack([em,ys[4]])
            self.assertAlmostEqual(float(np.sqrt(np.mean(((actual-expected)/expected.max(axis=1)[:,None])**2))),
                                   row['normalized_output_rmse'],places=9)
            for k,name in enumerate(core.PARAMETER_NAMES):
                self.assertAlmostEqual((p[k]-truth[k])/truth[k],row[name+'_relative_error'],places=12)


def write_image_diagnostic():
    """Show actual selected pixels; never generate or alter source photographs."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    settings=json.loads((ROOT/'results/image_detection/detector_parameters.json').read_text())['parameters']
    origins=json.loads((ROOT/'data/metadata/external_sources.json').read_text())['images']
    functions=detector_functions(); fig,axes=plt.subplots(3,5,figsize=(12,9))
    rows=[]
    for column,(day,info) in enumerate(sorted(origins.items(), key=lambda pair:int(pair[0]))):
        image=cv2.imread(info['path'])
        measured=functions['measure_hue'](image, **settings, return_masks=True)
        rgb=cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
        selected=np.full_like(rgb,190); selected[measured['valid_mask']]=rgb[measured['valid_mask']]
        axes[0,column].imshow(rgb); axes[0,column].set_title(f'Day {day}: original')
        axes[1,column].imshow(measured['fruit_mask'],cmap='gray',vmin=0,vmax=1)
        x1,y1,x2,y2=measured['roi']
        axes[1,column].add_patch(Rectangle((x1,y1),x2-x1,y2-y1,fill=False,edgecolor='cyan',linewidth=1.3))
        axes[2,column].imshow(selected)
        axes[2,column].set_title(f"Used {measured['valid_pixels']} pixels\nHue {measured['hue']:.2f}°",fontsize=10)
        for ax in axes[:,column]: ax.axis('off')
        rows.append(dict(day=int(day),hue_degrees=measured['hue'],valid_pixels=measured['valid_pixels'],
                         fruit_mask_pixels=int(measured['fruit_mask'].sum()),roi=str(measured['roi'])))
    fig.text(.5,.025,'Top: unchanged original photos. Middle: white is the detected fruit; cyan is the sampling square.\n'
             'Bottom: only the colored pixels are averaged; gray pixels are excluded. Bright glare and low-color pixels are filtered.\n'
             'These masks were visually checked on five supplied pictures; this does not prove accuracy on new fruit.',
             ha='center',fontsize=10)
    fig.tight_layout(rect=(0,.12,1,1))
    out=ROOT/'results/image_detection'; out.mkdir(parents=True,exist_ok=True)
    fig.savefig(out/'audit_masks.png',dpi=150);plt.close(fig)
    pd.DataFrame(rows).to_csv(out/'audit_mask_summary.csv',index=False)
    print('Wrote actual mask diagnostic and summary inside results/image_detection/.')


if __name__ == '__main__':
    if sys.argv[1:] == ['--write-image-diagnostic']: write_image_diagnostic()
    else: unittest.main(verbosity=2)
