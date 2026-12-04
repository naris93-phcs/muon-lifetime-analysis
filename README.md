# Cosmic Muon Lifetime Analysis

<p align="center">
  <a href="https://github.com/naris93-phcs/muon-lifetime-analysis/releases"><img src="https://img.shields.io/badge/Version-v4.0.0-6f42c1?style=for-the-badge" alt="v4.0.0"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10 or later">
  <img src="https://img.shields.io/badge/Data-ROOT-00A7E1?style=for-the-badge" alt="ROOT">
  <img src="https://img.shields.io/badge/Analysis-Uproot-orange?style=for-the-badge" alt="Uproot">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-success?style=for-the-badge" alt="MIT"></a>
</p>

<p align="center"><img src="images/muon_lifetime_analysis_banner.svg" alt="Cosmic muon lifetime analysis workflow" width="100%"></p>

A modular Python workflow for reconstructing delayed-pulse candidates in scintillator ROOT waveforms, calibrating detector-related early-pulse rejection, and estimating a finite-window exponential lifetime.

**Nominal calibrated candidate lifetime: τ = 2.106 ± 0.094 μs (statistical uncertainty only), fitted over 0.8–6 μs.** The original selection gives 1.034107 ± 0.013942 μs. Detector background, acceptance and residual-background uncertainty remain; this is not an unbiased precision lifetime measurement.

This documentation describes v4.0.0. Experimental raw data are not distributed in this release. Historical raw oscilloscope CSV blobs remain in Git history; removing their current-tree copies does not remove those blobs. The included calibration applies only to its exact, fingerprinted dataset.

## Contents

- [Scientific motivation and setup](#scientific-motivation-and-setup)
- [Reconstruction and calibration](#reconstruction-and-calibration)
- [Lifetime estimation](#lifetime-estimation)
- [Results and limitations](#results-and-limitations)
- [Installation](#installation)
- [Data availability and ROOT schema](#data-availability-and-root-schema)
- [Calibrated workflow](#calibrated-workflow)
- [Legacy workflow](#legacy-workflow)
- [Testing and validation](#testing-and-validation)
- [Repository structure](#repository-structure)

## Scientific motivation and setup

Cosmic-ray muons can stop in scintillating material and subsequently decay. A delayed electron or positron can produce a second light pulse. The free positive-muon lifetime is approximately 2.197 μs, but a detector candidate spectrum also depends on stopping material, negative-muon capture, trigger/acquisition selection, electronics response and reconstruction efficiency.

<p align="center"><img src="images/experimental_setup_diagram.svg" alt="Scintillator, PMT and coincidence acquisition schematic" width="92%"></p>

The repository's ROOT workflow treats both channels as negative-going signals: prompt activity in both validates an event; a delayed CH2 peak is searched for, with CH1 used for a coincidence veto. Some prompt waveforms are logic-like or saturated. The schematic does not replace run-specific wiring, gain or trigger documentation, and the CSV-era channel assignments must not be assumed to apply to ROOT data.

## Reconstruction and calibration

```text
ROOT arrays → baseline and noise → prompt validation → delayed CH2 peaks
            → optional run-specific amplitude floor → prominence ranking
            → CH1 veto → accepted candidate times → likelihood and validation
```

The production detector uses a pretrigger median and MAD noise estimate before −0.10 μs. Prompt excursions in both channels must exceed 20 noise sigmas in −0.10–0.20 μs. The delayed search covers 0.8–9 μs, requiring height and prominence of six noise sigmas, at least 40 ns peak separation and 2 ns half-prominence width. The strongest surviving prominence is selected. CH1 vetoes it only when its excursion within ±40 ns exceeds both eight noise sigmas and 20% of the CH2 amplitude. Times are scope timestamps, without event-specific prompt subtraction.

Independent qualitative experimental information supports small detector-related early pulses, especially around 0.5–1.0 μs. It does not specify a threshold or mechanism. The maintained calibration command therefore measures each run's qualifying CH2 control peaks at **0.4 ≤ t < 0.8 μs**, using the same baseline/trigger and pulse requirements and a 0.3 μs control-search start. The amplitude floor is their **95th percentile**. No fitted lifetime or reference lifetime enters this calculation.

Calibrated peaks must satisfy `height >= max(6 × noise, run amplitude floor)` before ranking. The other detector and fit settings are unchanged. Rejected peaks do not stop the search; however, in this dataset the calibrated selection principally removes small-pulse events rather than recovering additional later decays.

Controls are background-enriched, not pure noise. A 95th-percentile floor is an operational rejection criterion, not a 95% purity claim. Each profile records the control method, detector settings, thresholds, record counts, file sizes and SHA-256 fingerprints. Missing/changed files, renamed files, incompatible settings, invalid thresholds and unbound older profiles fail before calibrated analysis creates outputs. Exclusions are explicit in run metadata.

## Lifetime estimation

The unbinned likelihood is normalized to both fit limits, `a = 0.8 μs` and `b = 6 μs`:

```math
f(t | τ,a,b) = exp[-(t-a)/τ] / {τ [1-exp(-(b-a)/τ)]}.
```

The estimator minimizes `N log τ + sum(t-a)/τ + N log[1-exp(-(b-a)/τ)]`. Statistical errors use local likelihood curvature. The code does not estimate lifetime by the uncorrected sample mean. The 9 μs upper-window result is a sensitivity check, not the nominal measurement.

## Results and limitations

| Quantity | Legacy baseline | Calibrated |
|---|---:|---:|
| Accepted candidates in search window | 6,962 | 1,419 |
| Candidates fitted over 0.8–6 μs | 6,611 | 1,310 |
| Lifetime, μs | 1.034107 ± 0.013942 | **2.105558 ± 0.093866** |

All 19 local files were assessed. Eighteen support the analysis; the remaining file has zero CH1 throughout and an initial channel-length mismatch. Its data were not repaired or invented.

![Original and calibrated distributions and residuals](docs/results/figures/calibrated_before_after_residuals.png)

The calibrated sample passes the conditional refitted exponential goodness-of-fit check (KS bootstrap p≈0.59) and run-slope consistency check (approximate p≈0.72). Control quantiles, area cuts, split-sample calibration, lower/upper fit windows and pulse injections were examined.

![Calibrated injection recovery and fit-window stability](docs/results/figures/calibrated_efficiency_stability.png)

Recovery in 685 representative valid-trigger waveforms is about 99.85% across tested delays for measured templates at 1.5 or twice the floor. Near-threshold recovery has some time dependence. The unknown physical amplitude spectrum prevents a universal efficiency correction. Residual-background fits remain weakly constrained. The statistical error excludes selection/acceptance uncertainty; systematic sensitivity studies are not a calibrated total error budget.

Not all rejected candidates are noise, and not all retained candidates are genuine decays. Negative-muon capture, channel interpretation, prompt timing offsets, saturation and acquisition preselection remain relevant. Goodness of fit does not prove sample purity. See the [accepted scientific report](docs/scientific-report.md), [all-run summary](docs/results/tables/run_before_after.csv), [historical investigation](docs/history/20261030-investigation.md), and [reproduction guide](docs/reproduction.md).

## Installation

Python ≥3.10 is declared compatible. Installation and synthetic tests were verified on Python 3.14.6 only; Python 3.10 and 3.12 interpreters were unavailable locally and remain unverified. `requirements-lock.txt` records the tested Python 3.14 environment, not a cross-version lock.

```bash
git clone https://github.com/naris93-phcs/muon-lifetime-analysis.git
cd muon-lifetime-analysis
python -m venv .venv
```

Activate with `.venv\Scripts\Activate.ps1` in PowerShell, or `source .venv/bin/activate` on Linux/macOS, then:

```bash
python -m pip install -e ".[dev]"
python -m src --version
```

`muon-lifetime` is also installed as a console entry point. For the exact checked environment, use `python -m pip install -r requirements-lock.txt` before installing the project; the lock is Python/platform specific, while `pyproject.toml` provides compatible dependency ranges.

## Data availability and ROOT schema

Raw ROOT/CSV waveforms, event-level candidate tables and exploratory private outputs are not shipped. Supply your own private directory with `--data-dir`.

Each ROOT file must contain the latest `t1` tree cycle with numeric arrays:

| Branch | Meaning | Units |
|---|---|---|
| `time` | Strictly increasing sample times relative to scope zero | seconds |
| `channel1` | CH1 waveform | volts |
| `channel2` | CH2 waveform | volts |

Arrays must have matching lengths per event. Non-finite samples are rejected, and usable pretrigger samples must exist. Baseline noise must be measurable. Generation counts invalid records; the legacy-compatible production loader skips a file if it encounters malformed array lengths. The waveform schema alone does not establish compatible detector wiring or trigger behavior. See [data guidance](data/README.md).

## Calibrated workflow

Generate a new calibration for your compatible detector dataset:

```bash
python -m src calibrate --data-dir /path/to/private/root --output calibration.local.json
python -m src analyze --data-dir /path/to/private/root --calibration calibration.local.json --output-dir results/calibrated
python -m src validate --candidates results/calibrated/accepted_candidates.csv --output-dir results/calibrated/validation
```

Paths are examples to replace with your actual private directory; the commands and arguments are implemented. Output files/directories must not already exist. Calibration must be independently assessed for each detector/dataset; generation does not establish that the early region is a pure background sample.

The [reviewed experimental profile](calibrations/experimental_2023_2024.json) preserves the accepted thresholds and is bound to the exact 19 original files. It will refuse other data, even files renamed to match. Do not edit fingerprints to bypass compatibility checks.

## Legacy workflow

```bash
python -m src analyze --selection legacy --data-dir /path/to/private/root --output-dir results/legacy
```

`python main.py --data-dir /path/to/private/root --output-dir results/legacy` remains a compatibility entry point for the original ROOT selection. `validate_runs.py` and the old calibrated-run entry point remain thin wrappers; the maintained workflow is `python -m src`.

## Testing and validation

```bash
python -m unittest discover -s tests -v
python -m flake8 src tests main.py validate_runs.py diagnostics tools
git diff --check
```

Tests create small, explicitly synthetic ROOT fixtures in temporary directories. They require no experimental data. They cover finite/length checks, trigger and veto behavior, original/calibrated selection, continued search, calibration fingerprints and invalid profiles, finite-window likelihood, output isolation and CLI compatibility.

The `validate` command produces per-run fit-range tables and residuals without reference-based automatic run rejection. Historical bootstrap goodness-of-fit, injection and systematic results are curated under `docs/results/`; the simple validation command does not claim to recalibrate a systematic uncertainty.

## Repository structure

```text
calibrations/               reviewed dataset-bound example profile
src/                       detector, IO, calibration, likelihood, workflow, CLI
tests/                    synthetic regression suite (no experimental data)
diagnostics/               compatibility entry point
docs/                     science, reproduction, release preparation
  results/figures/          curated derived figures
  results/tables/           lightweight aggregate numerical evidence
images/                    existing banner and setup visual identity
data/README.md             private-data schema guidance
main.py, validate_runs.py   legacy-compatible wrappers
pyproject.toml              installable package and console entry point
requirements-lock.txt      checked environment pins
```

## Citation and license

Use [CITATION.cff](CITATION.cff) when citing the software. Code is distributed under the [MIT license](LICENSE); that software license does not grant rights to the private experimental dataset. See the [v4.0.0 release notes](docs/release/v4.0.0.md) for changes and release limitations.
