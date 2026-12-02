"""Keep the sampler from stripping time units before the model sees them."""
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from synthetic_data.gwanpua2018_ode_parameter_sampling import ModelAdapter


class SamplingTimeUnitsTests(unittest.TestCase):
    def test_dates_durations_and_booleans_are_rejected_in_both_modes(self):
        for mode in ['tomato_five_state', 'avocado_eight_state']:
            adapter = object.__new__(ModelAdapter)
            adapter.config = SimpleNamespace(model=mode)
            for times in [np.array([0, 3], dtype='timedelta64[h]'),
                          np.array(['1970-01-01', '1970-01-04'], dtype='datetime64[D]'),
                          np.array([False, True])]:
                with self.subTest(model=mode, dtype=times.dtype), self.assertRaisesRegex(ValueError, 'days'):
                    adapter.validate_times(times)

    def test_explicit_numeric_days_keep_their_values(self):
        for mode in ['tomato_five_state', 'avocado_eight_state']:
            adapter = object.__new__(ModelAdapter)
            adapter.config = SimpleNamespace(model=mode)
            hours = np.array([0, 3], dtype='timedelta64[h]')
            days = hours / np.timedelta64(1, 'D')
            np.testing.assert_array_equal(adapter.validate_times(days), [0., .125])
            np.testing.assert_array_equal(adapter.validate_times([0, 3, 9]), [0., 3., 9.])


if __name__ == '__main__':
    unittest.main(verbosity=2)
