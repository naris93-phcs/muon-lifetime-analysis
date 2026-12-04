import unittest
from pathlib import Path

import numpy as np

from src.detector import (
    analyze_event,
    evaluate_channel1_veto,
    find_delayed_channel2_peaks,
)
from src.io import WaveformEvent
from src.pipeline import analyze_events
from tests.fixtures import waveform


class DetectorTests(unittest.TestCase):
    def test_original_and_zero_floor_are_identical(self):
        t, a, b = waveform()
        original = analyze_event("test.root", 0, t, a, b)
        self.assertTrue(original[0]["accepted"])
        self.assertAlmostEqual(original[0]["decay_time_us"], 2, delta=0.005)
        self.assertEqual(original, analyze_event("test.root", 0, t, a, b, 0))

    def test_nonfinite_inputs_in_all_channels(self):
        for channel in range(3):
            for value in (np.nan, np.inf, -np.inf):
                arrays = [v.copy() for v in waveform()]
                arrays[channel][100] = value
                with self.subTest(channel=channel, value=value):
                    result = analyze_event("test", 0, *arrays)[0]
                    self.assertFalse(result["accepted"])
                    self.assertEqual(result["rejection_reason"], "nonfinite_samples")

    def test_length_and_sample_count_validation(self):
        t, a, b = waveform()
        self.assertEqual(
            analyze_event("x", 0, t, a, b[:-1])[0]["rejection_reason"],
            "mismatched_array_lengths",
        )
        self.assertEqual(
            analyze_event("x", 0, t[:2], a[:2], b[:2])[0]["rejection_reason"],
            "insufficient_samples",
        )

    def test_cut_precedes_ranking_and_can_continue_search(self):
        t, a, b = waveform()
        u = t * 1e6
        rng = np.random.default_rng(108)
        y = (
            -0.02 * ((u > 0.9) & (u < 1.1))
            + 0.04 * np.exp(-0.5 * ((u - 1) / 0.006) ** 2)
            + 0.03 * np.exp(-0.5 * ((u - 3) / 0.008) ** 2)
        )
        b = (
            rng.normal(0, 0.0001, len(t))
            - y
            - 0.2 * np.exp(-0.5 * ((u - 0.04) / 0.006) ** 2)
        )
        event = WaveformEvent(Path("test.root"), 0, t, a, b)
        old = analyze_events([event])[0]
        new = analyze_events([event], {"test.root": 0.025})[0]
        self.assertAlmostEqual(old["decay_time_us"], 1, delta=0.005)
        self.assertAlmostEqual(new["decay_time_us"], 3, delta=0.005)
        self.assertTrue(new["accepted"])
        self.assertEqual(new["minimum_delayed_amplitude_v"], 0.025)

    def test_missing_calibration_does_not_fall_back(self):
        t, a, b = waveform()
        event = WaveformEvent(Path("test.root"), 0, t, a, b)
        with self.assertRaisesRegex(ValueError, "No amplitude calibration"):
            analyze_events([event], {})

    def test_veto_requires_sigma_and_ratio(self):
        time = np.linspace(0, 4, 4001)
        y = np.zeros_like(time)
        y[np.argmin(abs(time - 2))] = 0.03
        self.assertTrue(evaluate_channel1_veto(time, y, 0.001, 2, 0.1)["vetoed"])
        self.assertFalse(evaluate_channel1_veto(time, y, 0.01, 2, 0.1)["vetoed"])
        self.assertFalse(evaluate_channel1_veto(time, y, 0.001, 2, 1.0)["vetoed"])

    def test_invalid_floors_are_rejected(self):
        t, a, b = waveform()
        for value in (-1, np.nan, np.inf):
            with self.subTest(value=value), self.assertRaises(ValueError):
                find_delayed_channel2_peaks(t * 1e6, -b, 0.001, value)

    def test_no_delayed_pulse_and_veto_order_are_preserved(self):
        t, a, b = waveform()
        u = t * 1e6
        b += 0.08 * np.exp(-0.5 * ((u - 2) / 0.008) ** 2)
        self.assertEqual(analyze_event("test", 0, t, a, b), [])
        t, a, b = waveform()
        a -= 0.1 * np.exp(-0.5 * ((u - 2) / 0.008) ** 2)
        b -= 0.03 * np.exp(-0.5 * ((u - 3) / 0.008) ** 2)
        result = analyze_event("test", 0, t, a, b)
        self.assertEqual(len(result), 1)
        self.assertFalse(result[0]["accepted"])
        self.assertEqual(result[0]["rejection_reason"], "simultaneous_channel1_pulse")
