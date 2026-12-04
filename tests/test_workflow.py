import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

import pandas as pd

from src import workflow
from src.calibration import generate_calibration
from src.cli import main
from tests.fixtures import write_root


class WorkflowTests(unittest.TestCase):
    def test_legacy_and_calibrated_commands_and_validation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "data"
            data.mkdir()
            source = data / "synthetic.root"
            write_root(source)
            profile = root / "calibration.json"
            with contextlib.redirect_stdout(io.StringIO()):
                main(["calibrate", "--data-dir", str(data), "--output", str(profile)])
            old_directory = workflow.RESULTS_DIR
            for selection in ("legacy", "calibrated"):
                output = root / selection
                args = [
                    "analyze",
                    "--selection",
                    selection,
                    "--data-dir",
                    str(data),
                    "--output-dir",
                    str(output),
                ]
                if selection == "calibrated":
                    args += ["--calibration", str(profile)]
                with contextlib.redirect_stdout(io.StringIO()):
                    main(args)
                accepted = pd.read_csv(output / "accepted_candidates.csv")
                self.assertEqual(len(accepted), 6)
                self.assertEqual(workflow.RESULTS_DIR, old_directory)
                meta = json.loads((output / "run_metadata.json").read_text())
                self.assertEqual(meta["selection"], selection)
                with contextlib.redirect_stdout(io.StringIO()):
                    main(
                        [
                            "validate",
                            "--candidates",
                            str(output / "accepted_candidates.csv"),
                            "--output-dir",
                            str(root / (selection + "_validation")),
                        ]
                    )
            # Refuse reuse of an existing result directory.
            with (
                contextlib.redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit),
            ):
                main(args)

    def test_missing_profile_and_fingerprint_fail_before_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "data"
            data.mkdir()
            source = data / "synthetic.root"
            write_root(source)
            output = root / "out"
            args = ["analyze", "--data-dir", str(data), "--output-dir", str(output)]
            with (
                contextlib.redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit),
            ):
                main(args)
            self.assertFalse(output.exists())
            profile = root / "calibration.json"
            profile.write_text(json.dumps(generate_calibration([source])))
            with source.open("ab") as stream:
                stream.write(b"modified")
            with self.assertRaisesRegex(ValueError, "fingerprint"):
                main(args + ["--calibration", str(profile)])
            self.assertFalse(output.exists())
