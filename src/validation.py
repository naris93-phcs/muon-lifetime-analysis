"""Portable descriptive checks; no automatic tuning or truth-based run rejection."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.analysis import calculate_summary
from src.config import FIT_MAX_US, FIT_RANGE_T_MIN_VALUES_US, T_MIN_US


def validate_results(input_csv: Path, output_dir: Path) -> dict:
    data = pd.read_csv(input_csv)
    if not {"source_file", "decay_time_us"}.issubset(data.columns):
        raise ValueError("Candidates require source_file and decay_time_us")
    times = pd.to_numeric(data.decay_time_us, errors="raise").to_numpy(float)
    if not np.isfinite(times).all():
        raise ValueError("Candidate times must be finite")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=False)
    rows = []
    for name, group in data.groupby("source_file"):
        for lower in FIT_RANGE_T_MIN_VALUES_US:
            row = calculate_summary(group.decay_time_us.to_numpy(), lower, FIT_MAX_US)
            rows.append({"file": name, **row})
    pd.DataFrame(rows).to_csv(output_dir / "per_file_stability.csv", index=False)
    summary = calculate_summary(times, T_MIN_US, FIT_MAX_US)
    selected = times[(times >= T_MIN_US) & (times <= FIT_MAX_US)]
    if not len(selected):
        raise ValueError("No candidates in the nominal fit interval")
    edges = np.linspace(T_MIN_US, FIT_MAX_US, 40)
    observed, _ = np.histogram(selected, edges)
    tau = summary["tau_mle_us"]
    cdf = -np.expm1(-(edges - T_MIN_US) / tau)
    cdf /= -np.expm1(-(FIT_MAX_US - T_MIN_US) / tau)
    expected = len(selected) * np.diff(cdf)
    pd.DataFrame(
        {
            "left_us": edges[:-1],
            "right_us": edges[1:],
            "observed": observed,
            "expected": expected,
        }
    ).to_csv(output_dir / "residuals.csv", index=False)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].stairs(observed, edges, label="Candidates")
    axes[0].stairs(expected, edges, label="Finite-window exponential")
    axes[0].legend()
    axes[0].set_ylabel("Events")
    axes[1].scatter(
        (edges[:-1] + edges[1:]) / 2, (observed - expected) / np.sqrt(expected), s=12
    )
    axes[1].axhline(0, color="gray")
    axes[1].set_ylabel("(observed - expected) / sqrt(expected)")
    for axis in axes:
        axis.set_xlabel("Scope time (µs)")
    fig.tight_layout()
    fig.savefig(output_dir / "fit_residuals.png", dpi=180)
    plt.close(fig)
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    return summary
