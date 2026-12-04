"""Compatibility entry point for portable result validation."""
import sys

from src.cli import main

if __name__ == "__main__":
    args = sys.argv[1:] or [
        "--candidates", "results/root_analysis/accepted_candidates.csv",
        "--output-dir", "results/root_analysis/validation",
    ]
    main(["validate", *args])
