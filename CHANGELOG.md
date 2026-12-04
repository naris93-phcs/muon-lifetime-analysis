# Changelog

## 4.0.0

- Promote the reviewed run-specific amplitude selection to the primary documented workflow.
- Add portable calibration generation from 95th-percentile 0.4–0.8 µs control amplitudes.
- Bind profiles to exact dataset file sets, SHA-256 fingerprints and detector settings; reject incompatible profiles before reconstruction.
- Preserve the original ROOT selection as explicit legacy mode and keep compatibility wrappers.
- Isolate output directories and add portable per-run validation/residual diagnostics.
- Add a permanent synthetic regression suite independent of private ROOT files.
- Curate accepted scientific figures, aggregate summaries, calibration metadata and investigation reports.
- Archive raw inputs, exploratory scripts and obsolete duplicates outside the public tree, with verified preservation manifests and a complete Git bundle.
- Prepare installable metadata, dependency ranges/lock, updated documentation and final release notes and proposed publication commands.

Scientific results and likelihood are unchanged: nominal calibrated τ = 2.105558 ± 0.093866 µs (statistical only), fit window 0.8–6 µs. Legacy τ = 1.034107 ± 0.013942 µs. No unbiased precision measurement claim.

## 3.0

- ROOT analysis, detector validation, maximum-likelihood lifetime estimation and fit-range stability.
- Modular architecture and scientific documentation.

## Investigation fixes preceding 4.0.0

- Reject non-finite waveform samples.
- Correct the standalone finite-window tail diagnostic.
- Introduce the reviewed optional per-run amplitude floor without changing legacy defaults.
