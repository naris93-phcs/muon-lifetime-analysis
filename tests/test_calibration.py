import copy
import json
from pathlib import Path
import tempfile
import unittest

from src.calibration import (
    generate_calibration,
    load_calibration,
    validate_dataset,
)
from src.io import iter_root_events
from tests.fixtures import write_root


class CalibrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.path = self.root / "synthetic.root"
        write_root(self.path)
        self.profile = generate_calibration([self.path])
        self.json = self.root / "profile.json"
        self.json.write_text(json.dumps(self.profile))

    def tearDown(self):
        self.temp.cleanup()

    def test_generation_is_dataset_bound_and_uses_controls(self):
        p = load_calibration(self.json)
        self.assertEqual(p["quantile"], 0.95)
        self.assertEqual(p["control_window_us"], [0.4, 0.8])
        self.assertEqual(p["files"][self.path.name]["control_peak_count"], 6)
        self.assertGreater(p["thresholds_v"][self.path.name], 0.02)
        self.assertLess(p["thresholds_v"][self.path.name], 0.04)
        validate_dataset(p, [self.path])

    def test_changed_content_with_same_name_is_rejected(self):
        p = load_calibration(self.json)
        with self.path.open("ab") as stream:
            stream.write(b"changed")
        with self.assertRaisesRegex(ValueError, "fingerprint"):
            validate_dataset(p, [self.path])

    def test_missing_or_extra_files_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "file set"):
            validate_dataset(self.profile, [])

    def test_invalid_floors_and_old_schemas_are_rejected(self):
        for value in (True, 0, -1, "0.02", float("nan"), float("inf")):
            p = copy.deepcopy(self.profile)
            p["thresholds_v"][self.path.name] = value
            p["files"][self.path.name]["threshold_v"] = value
            self.json.write_text(json.dumps(p))
            with self.subTest(value=value), self.assertRaises(ValueError):
                load_calibration(self.json)
        self.json.write_text('{"schema_version": 1}')
        with self.assertRaisesRegex(ValueError, "schema 2"):
            load_calibration(self.json)

    def test_changed_detector_settings_are_rejected(self):
        p = copy.deepcopy(self.profile)
        p["detector_settings"]["DELAYED_HEIGHT_SIGMA"] = 1
        self.json.write_text(json.dumps(p))
        with self.assertRaisesRegex(ValueError, "settings"):
            load_calibration(self.json)

    def test_loader_rejects_mismatched_channels(self):
        write_root(self.path, mismatch=True)
        with self.assertRaisesRegex(ValueError, "length mismatch"):
            list(iter_root_events(self.path))

    def test_malformed_fingerprint_records_raise_value_error(self):
        for record in (None, {}, {"sha256": None}):
            p = copy.deepcopy(self.profile)
            p["files"][self.path.name] = record
            self.json.write_text(json.dumps(p))
            with self.subTest(record=record), self.assertRaises(ValueError):
                load_calibration(self.json)
