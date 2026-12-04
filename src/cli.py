"""Public calibration, analysis and validation commands."""

import argparse
import json
from pathlib import Path
import shutil

from src import __version__
from src.analysis import format_summary
from src.calibration import (
    generate_calibration,
    load_calibration,
    root_files,
    validate_dataset,
)
from src.config import DATA_DIR
from src.validation import validate_results
from src.workflow import run_analysis


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="Cosmic muon lifetime analysis")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    calibrate = commands.add_parser("calibrate", help="Generate dataset-bound floors")
    calibrate.add_argument("--data-dir", type=Path, required=True)
    calibrate.add_argument("--output", type=Path, required=True)
    analyze = commands.add_parser("analyze", help="Run calibrated or legacy selection")
    analyze.add_argument("--data-dir", type=Path, default=DATA_DIR)
    analyze.add_argument(
        "--selection", choices=["calibrated", "legacy"], default="calibrated"
    )
    analyze.add_argument("--calibration", type=Path)
    analyze.add_argument("--output-dir", type=Path, required=True)
    validate = commands.add_parser("validate", help="Per-run stability and residuals")
    validate.add_argument("--candidates", type=Path, required=True)
    validate.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "calibrate":
        if args.output.exists():
            parser.error("Calibration output already exists; choose a new path")
        profile = generate_calibration(root_files(args.data_dir))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(profile, indent=2), encoding="utf-8")
        print(f"Calibrated {len(profile['thresholds_v'])} files")
    elif args.command == "analyze":
        if args.output_dir.exists():
            parser.error("Analysis output already exists; choose a new directory")
        paths = root_files(args.data_dir)
        profile = None
        if args.selection == "calibrated":
            if args.calibration is None:
                parser.error("Calibrated selection requires --calibration")
            profile = load_calibration(args.calibration)
            validate_dataset(profile, paths)
        elif args.calibration is not None:
            parser.error("--calibration cannot be used with legacy selection")
        # Validated exclusions must be explicit, not silent missing calibrations.
        excluded = profile["excluded_files"] if profile else {}
        usable = [p for p in paths if p.name not in excluded]
        thresholds = profile["thresholds_v"] if profile else None
        result = run_analysis(usable, thresholds, output_dir=args.output_dir)
        metadata = {
            "software_version": __version__,
            "selection": args.selection,
            "fit_window_us": [0.8, 6.0],
            "summary": result.overall_summary,
            "files_assessed": len(paths),
            "calibration_exclusions": excluded,
            "skipped": result.skipped_files,
            "interpretation": "Conditional candidate lifetime; statistical error only",
        }
        (args.output_dir / "run_metadata.json").write_text(
            json.dumps(metadata, indent=2), encoding="utf-8"
        )
        if profile:
            shutil.copyfile(args.calibration, args.output_dir / "calibration.json")
        print(format_summary(result.overall_summary))
    else:
        print(format_summary(validate_results(args.candidates, args.output_dir)))


if __name__ == "__main__":
    main()
