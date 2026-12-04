# v4.0.0 release readiness

Local preparation is complete and ready for owner review. Nothing is staged, committed, merged, pushed, tagged or published. The scientific result, configuration, likelihood and reviewed amplitude floors are unchanged.

## Validation

| Check | Result |
|---|---|
| Synthetic tests without private data | 20 passed on Python 3.14.6 |
| Lint and Git whitespace | Passed |
| Editable installation | Passed |
| Built wheel and isolated import | Passed; no raw/private data in wheel |
| Calibration generation | 18 floors reproduce to ≤8.4e-17 V; all counts/fingerprints exact |
| Applied reviewed floors | Exactly unchanged |
| Legacy experimental rerun | All candidate, detector-result and summary tables exactly match |
| Calibrated experimental rerun | All candidate, detector-result and summary tables exactly match |
| Portable validation commands | Passed for both experimental selections |
| README links | Local links/anchors audited; seven external URLs returned HTTP 200 |
| Illustrations | SVGs rendered and visually inspected; curated PNG metadata checked |
| Public-file audit | No private/generated artifacts, machine paths or credential patterns in proposed files |

See [machine-readable validation](validation.json) and [the public-file audit](public-file-audit.json). Tests use synthetic ROOT fixtures generated in temporary directories, not experimental data. Only Python 3.14.6 was executed locally; the declared broader Python/dependency range has not been exhaustively matrix-tested.

## Scientific invariance

| Analysis | Accepted before / after | Fit events before / after | Lifetime before / after, µs |
|---|---:|---:|---:|
| Legacy ROOT | 6962 / 6962 | 6611 / 6611 | 1.034107 ± 0.013942 / unchanged |
| Calibrated | 1419 / 1419 | 1310 / 1310 | 2.105558 ± 0.093866 / unchanged |

The nominal fit remains 0.8–6 µs. The 9 µs result is sensitivity only. The reviewed floors remain the 95th percentiles of 0.4–0.8 µs controls. Machine-precision generation differences come from removing historical CSV round-tripping, not threshold tuning; the frozen reviewed values are used for reproduction.

The original limitations remain: statistical-only errors; no unbiased precision measurement claim; background-enriched controls are not pure noise; retained candidates are not all established decays; near-threshold time acceptance and residual background are not fully calibrated. See [the scientific report](../scientific-report.md).

## Final public tree

```text
calibrations/experimental_2023_2024.json
src/{analysis,calibration,cli,config,detector,io,pipeline,reporting,validation,workflow}.py
src/{__init__,__main__}.py
tests/{fixtures,test_analysis,test_calibration,test_detector,test_workflow}.py
diagnostics/detector_studies/run_amplitude_selection.py
tools/release_audit.py
docs/scientific-report.md
docs/history/20261030-investigation.md
docs/reproduction.md
docs/results/{figures,tables}/
docs/release/{readiness,commands,PR_DESCRIPTION,v4.0.0}.md
docs/release/{validation,external-links,file-changes,public-file-audit}.json
docs/release/staging-paths.txt
images/{muon_lifetime_analysis_banner,experimental_setup_diagram}.svg
data/README.md
main.py, validate_runs.py
README.md, CHANGELOG.md, CITATION.cff, LICENSE
pyproject.toml, requirements.txt, requirements-lock.txt
.gitignore, .gitattributes, .flake8
```

The local virtual environment and ignored private archive locator are not proposed for staging. The wheel contains only the installed package and distribution metadata.

## Added, modified and archived material

- Added maintained calibration/CLI/validation modules, permanent synthetic tests, package metadata, reviewed dataset-bound profile, curated scientific evidence, portable wrappers and release documentation/audit tooling.
- Modified the detector only to expose the existing control-search/all-candidate behavior needed by calibration; production defaults and amplitude floor remain unchanged. Output redirection is isolated and restored after a workflow run.
- Replaced obsolete scientific claims in the old raster banner/setup figure with SVGs in the same blue/cyan/purple visual identity. The originals are archived.
- Relocated raw ROOT/CSV inputs, both complete investigation trees, temporary audits, old generated results, obsolete diagnostics, duplicate backup modules and posters/assets into a verified archive outside the repository. No scientific evidence was permanently deleted.
- Completed the previously empty MIT license text consistently with existing license metadata, using the author attribution from CITATION.cff; the owner should confirm that attribution before publication.

[The complete file-change catalog](file-changes.json) lists paths. Original snapshots, reports, profiles, provenance, numerical outputs, manifests and a verified complete Git bundle are preserved outside the repository. The archive's local location is recorded only in the ignored `.private/release-local.json`, not in public code or documentation.

## Exact reproduction commands

The maintained, portable commands are in [the reproduction guide](../reproduction.md). For the original private data, point `--data-dir` at its preserved directory and use:

```bash
python -m src analyze --selection legacy --data-dir /path/to/private/root --output-dir results/legacy
python -m src analyze --data-dir /path/to/private/root --calibration calibrations/experimental_2023_2024.json --output-dir results/calibrated
python -m src validate --candidates results/calibrated/accepted_candidates.csv --output-dir results/calibrated/validation
python -m unittest discover -s tests -v
python -m flake8 src tests main.py validate_runs.py diagnostics tools
python tools/release_audit.py
git diff --check
```

For this preserved local checkout, the ignored `.private/reproduce.ps1` resolves the archive path automatically and writes a new timestamped output directory. It is a convenience helper, not a distributed dataset dependency.

## Approval before Git and publication

Review [the exact proposed commands and commit messages](commands.md), [draft PR description](PR_DESCRIPTION.md), [final release notes](v4.0.0.md), and [explicit staging paths](staging-paths.txt). No `git add`, commit, branch switch, merge, push, tag or release creation was performed.

Owner decisions remaining:

1. Approve the proposed changes and the commit/merge/push/tag/publication actions.
2. Confirm rights to publish the curated derived figures, aggregate summaries and dataset fingerprints, and confirm the MIT copyright attribution.
3. Decide whether restrictions apply to raw CSVs already present in Git history. Their working-tree copies are archived/removed, but preserving history means old blobs remain. No history rewrite is proposed or authorized.

## Final pre-publication checks

Publication-facing version metadata and release notes are final text for v4.0.0. Actual publication remains pending explicit authorization; no release date is claimed in citation metadata before a release exists. The headline is rounded to **2.106 ± 0.094 μs (statistical only)**; detailed tables and machine-readable results retain their existing precision.

Python 3.14.6 installation and synthetic tests are verified. The local Python launcher lists no Python 3.10 or 3.12; those declared-compatible versions have not been tested. No existing environment was changed during these final checks.

The owner must authorize publication of experimental derivatives and dataset-identifying calibration metadata separately from software licensing. Raw experimental files are absent from this release tree, but historical CSV blobs remain in preserved Git history.

Remote branch tips match local `main` and `investigation/lifetime-bias`; the investigation branch is one commit ahead of `main`. The proposed `codex/release-v4.0.0` branch does not exist locally or remotely. No local/remote v4.0.0 tag or public release exists. GitHub CLI is not installed, so its authentication and owner-only draft releases remain unverified; an authenticated check is required before publication. Anonymous GitHub metadata confirms that all 180 historical CSV blobs remain on remote main, totaling 41,368,792 bytes.
