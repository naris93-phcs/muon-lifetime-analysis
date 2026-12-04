import unittest

import numpy as np

from src.analysis import (
    _truncated_exponential_nll,
    estimate_truncated_exponential_lifetime,
    select_fit_range,
)


class LikelihoodTests(unittest.TestCase):
    def test_lower_and_upper_cut_likelihood_recovers_known_slopes(self):
        for tau in (0.5, 1.7, 2.197, 4):
            for lo, hi in ((0.8, 6), (1.5, 6), (0.8, 9)):
                u = (np.arange(100000) + 0.5) / 100000
                x = lo - tau * np.log1p(-u * (-np.expm1(-(hi - lo) / tau)))
                fitted, error = estimate_truncated_exponential_lifetime(x, lo, hi)
                with self.subTest(tau=tau, lower=lo, upper=hi):
                    self.assertAlmostEqual(fitted, tau, delta=0.001)
                    self.assertGreater(error, 0)

    def test_normalization_and_fit_filter(self):
        x = np.array([0.8, 2, 6])
        expected = 3 * np.log(2) + sum(x - 0.8) / 2
        expected += 3 * np.log(1 - np.exp(-5.2 / 2))
        self.assertAlmostEqual(_truncated_exponential_nll(2, x, 0.8, 6), expected)
        np.testing.assert_array_equal(
            select_fit_range(np.r_[x, np.nan, 0.1, 7], 0.8, 6), x
        )

    def test_empty_fit_is_reported(self):
        tau, error = estimate_truncated_exponential_lifetime(np.array([]), 0.8, 6)
        self.assertTrue(np.isnan(tau) and np.isnan(error))
