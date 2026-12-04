"""Backward-compatible legacy entry point; calibrated workflow: python -m src."""
import sys

from src.cli import main

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--output-dir" not in args:
        args += ["--output-dir", "results/root_analysis"]
    main(["analyze", "--selection", "legacy", *args])
