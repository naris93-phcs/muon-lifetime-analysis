# Reproducing the v4.0.0 workflows

The nominal result is locked at 2.105558 ± 0.093866 µs, statistical only, over 0.8–6 µs. The original baseline is 1.034107 ± 0.013942 µs. The exact experimental data are private; a synthetic test pass is not experimental validation.

## Compatible private data

Prepare a directory containing only the intended ROOT files. The latest `t1` cycle needs equal-length numeric `time`, `channel1`, and `channel2` arrays per event, in seconds and volts. Verify wiring, polarity, trigger and early-control behavior independently. The code's detector defaults are documented in [the README](../README.md) and `src/config.py`.

## Installation and tests

```bash
python -m venv .venv
# Activate the virtual environment for your shell.
python -m pip install -e ".[dev]"
python -m unittest discover -s tests -v
python -m flake8 src tests main.py validate_runs.py diagnostics tools
```

## Generate and inspect calibration

```bash
python -m src calibrate --data-dir /path/to/private/root --output calibration.local.json
```

Generation uses all qualifying early-control peaks at 0.4–0.8 µs, the 95th percentile, and the unchanged detector requirements. It records counts for invalid records and explicit exclusions when no calibration can be inferred. It never uses the fitted or reference lifetime. Review the background-enriched control assumption before interpreting a new dataset. Output profiles must be new files.

## Analyze with explicit calibration

```bash
python -m src analyze --data-dir /path/to/private/root --calibration calibration.local.json --output-dir results/calibrated
python -m src validate --candidates results/calibrated/accepted_candidates.csv --output-dir results/calibrated/validation
```

The entire file set, SHA-256 fingerprints and detector settings are checked before reconstruction or output creation. The calibrated mode never falls back to the legacy mode for a missing profile/run. A profile exclusion is recorded explicitly; all other profile files are reconstructed with their bound floors. Existing result directories are refused.

## Reproduce the original ROOT selection

```bash
python -m src analyze --selection legacy --data-dir /path/to/private/root --output-dir results/legacy
python -m src validate --candidates results/legacy/accepted_candidates.csv --output-dir results/legacy/validation
```

For compatibility, `python main.py --data-dir ... --output-dir ...` selects legacy analysis. No global or bundled calibration is applied automatically. `python validate_runs.py --candidates ... --output-dir ...` wraps the maintained validation command.

## Reproduce the accepted experimental numbers

With the original 19 files, substitute their private directory and use `--calibration calibrations/experimental_2023_2024.json`. The reviewed profile's 18 numerical floors are preserved exactly. The zero-CH1/malformed run is explicitly excluded. Freshly generated calibration on those same files reproduces all control counts exactly and all 18 floors to floating-point precision. Historical CSV round-tripping accounts for a maximum 8.4e-17 V difference from direct in-memory generation. The reviewed public profile retains every original numerical floor exactly; it is used for the locked production comparison.

Expected nominal results:

| Mode | Accepted | Fit events | τ µs (statistical only) |
|---|---:|---:|---:|
| Legacy | 6962 | 6611 | 1.034107 ± 0.013942 |
| Calibrated | 1419 | 1310 | 2.105558 ± 0.093866 |

`summary.txt`, `run_metadata.json`, per-file summaries and candidate tables document a run. A candidate-table count is not total detector efficiency: valid-trigger events with no qualifying delayed peak return no candidate row. Private outputs must remain outside proposed Git staging.

## Interpretation and archival evidence

The nominal likelihood handles both time cuts. The 9 µs fit is a sensitivity check. Curated aggregate figures and tables are under `docs/results/`; the full original investigations, source snapshots, numerical results, raw inputs and Git bundle remain in a verified private archive outside the repository. See [the scientific report](scientific-report.md) for split-sample differences, efficiency near threshold, residual background and selection-related uncertainties. No universal efficiency correction or calibrated total systematic error is asserted.
