# Early detector background and muon lifetime investigation

4 December 2026

The new professor statement independently supports a detector-background problem, but supplies no quantitative calibration. A full waveform census now supports a run-specific amplitude rejection derived from early-control pulses. It changes the nominal candidate lifetime from **1.034107 ± 0.013942 µs to 2.105558 ± 0.093866 µs**, using the same 0.8–6 µs likelihood and fit limits. The gross short-lifetime anomaly is removed in this selected sample; an unbiased precision muon-lifetime measurement is still not established.

## Evidence and selection criteria

All 19 ROOT files were assessed, covering 262,596 entries. There are 227,798 valid-trigger records and 69,198 qualifying delayed peaks in the expanded 0.3–9 µs study. Counts include sub-0.8 µs controls as well as later candidates. The nineteenth file, `CH_t12_150124.root`, has CH1 identically zero in every entry; its first entry also has incompatible channel lengths. The census records 16,335 baseline failures, 19 non-finite records and one length mismatch in that file. It cannot support the configured two-channel trigger reconstruction and remains excluded from the production fit. No missing samples or channel-time mapping were invented.

Early pulses differ statistically from later candidates, but overlap substantially. For all qualifying pulses at 0.8–1.0 versus 3–6 µs, median amplitude is 16.8 versus 31.3 mV, half-prominence width 12.3 versus 15.8 ns, prominence 21.1 versus 44.5 mV, SNR 7.85 versus 9.64, and local signed area 0.215 versus 0.378 V ns. Area integrates −50 to +80 ns around the peak after estimating a local wing baseline; it is not a calibrated deposited energy. The 0.4–0.8 µs population includes repeatable trigger-associated structure. Within runs, its amplitude and area correlate with prompt amplitude (median Spearman coefficients about 0.19 and 0.33 over the broader 0.4–1.2 µs sample). Repeated peaks within events and exploratory comparisons prevent treating naive correlation p-values as independent causal evidence. Prompt saturation and channel mapping remain calibration limitations.

The implemented optional policy is:

1. In each run, form a background-enriched control sample from all otherwise qualifying CH2 peaks at **0.4 ≤ scope time < 0.8 µs**. These times were motivated by the previously observed response and lie outside the existing lifetime sample. They are enriched controls, not pure noise labels.
2. Set that run's amplitude floor to the **95th percentile of the control amplitudes**. The resulting floors span 35–174 mV, median 59 mV. The quantile is an operational noise-suppression choice; it does not imply 95% sample purity. Genuine early pulses can contaminate the controls.
3. Require a delayed peak to pass both this floor and the original six-noise-sigma height threshold, then rank surviving peaks by prominence. Keep the existing width, prominence, timing and CH1 veto rules. Continue the search after excluded peaks. No extra width cut or new timing veto is adopted.

No lifetime reference enters calibration. The 90th and 99th percentiles and independently derived pulse-area floors were tested as sensitivities. The nominal **6 µs upper fit limit is retained**, although an auxiliary 9 µs result happens to agree more closely with the free-muon reference.

## Before and after and alternative approaches

All uncertainties in this table are conditional statistical errors. Accepted counts cover the 0.8–9 µs search, or the stated higher lower limit; fit counts use the method's lower limit through 6 µs.

| Method | Accepted | Fitted | Lifetime µs | Refitted KS bootstrap p |
|---|---:|---:|---:|---:|
| Original | 6,962 | 6,611 | 1.0341 ± 0.0139 | 0/500 exceedances |
| Time ≥1.0 µs, reselect | 5,752 | 5,398 | 1.0643 ± 0.0162 | 0/500 |
| Time ≥1.2 µs, reselect | 4,347 | 3,987 | 1.2732 ± 0.0249 | 0/500 |
| Width ≥16 ns | 2,281 | 2,100 | 1.7637 ± 0.0548 | 0/500 |
| Time ≥1.2 µs and width ≥16 ns | 1,806 | 1,623 | 1.8263 ± 0.0699 | 0/500 |
| Time ≥2 µs, reselect | 2,348 | 1,983 | 1.8648 ± 0.0753 | 0.337 |
| Control-amplitude 95th percentile | **1,419** | **1,310** | **2.1056 ± 0.0939** | **0.591** |
| Control-area 95th percentile | 1,333 | 1,236 | 2.0704 ± 0.0939 | 0.477 |

Zero bootstrap exceedances are resolution-limited Monte Carlo results, not exact p=0. The plus-one estimates are about 0.002 for 500 simulations. Background-aware Gaussian-early-component fits to the uncleaned sample give a nominal exponential slope near 1.89 µs but still fail goodness of fit (0/200 exceedances). Adding a uniform component to late uncleaned data gives different slopes and window dependence. Neither supplies a validated background subtraction.

The calibrated selection removes 5,543 originally accepted waveforms, retains 1,419, and vetoes 91 additional selected peaks. These are **selection rejections, not confirmed noise identities**. Within the 227,798 valid-trigger records, 226,288 have no qualifying calibrated peak. Acceptance fractions based only on returned detector rows are not detector efficiency.

Rejecting early candidates and continuing the search does matter for timing-based approaches: the 2 µs policy replaces 151 originally accepted peaks with later qualifying peaks. This explains why reselecting gives 1.865 µs whereas cutting the old selected tail gives approximately 1.956 µs. Their decay identities cannot be established from timing alone. For the adopted amplitude policy, the retained event IDs and peak times are unchanged apart from one equal-height peak timed one 1.6 ns sample differently; **no additional later decay is claimed recovered** in this dataset. Its principal effect is removing small-pulse events.

## Stability, acceptance and uncertainties

The production likelihood remains the correctly normalized finite-window exponential, with density proportional to exp[−(t−a)/τ] / {τ[1−exp(−(b−a)/τ)]}. Both cuts are respected in every reported fit. Calibration changes event acceptance, not this normalization formula.

Evidence for the amplitude policy includes:

- **Quantile stability:** the 90%, 95% and 99% amplitude-control floors give 2.0667, 2.1056 and 2.0487 µs at 0.8–6 µs. The area-control alternative gives 2.0704 µs. These comparisons do not select a threshold by proximity to 2.197 µs.
- **Fit-window stability:** with the amplitude floor and 0.8 µs lower limit, upper limits 5, 6, 8 and 9 µs give 2.0320±0.1074, 2.1056±0.0939, 2.1515±0.0760 and 2.1978±0.0724 µs. All pass the refitted single-exponential KS check (p=0.22–0.67). A paired parametric test of the 9-versus-6 µs difference gives p≈0.19, accounting for shared observations. Raising the lower limit to 1.2 or 2 µs gives 2.0533±0.1053 or 2.0596±0.1529 µs.
- **Run consistency:** the common-slope likelihood-ratio statistic changes from 359.6/17 degrees of freedom for the original selection to 13.21/17 after the amplitude cut (approximate p=0.72). The per-run counts, floors and fits are in `run_before_after.csv`. Small runs remain imprecise.
- **Split-sample check:** thresholds trained on even-index controls and evaluated on odd events give 2.3256±0.1596 µs; the reverse gives 1.9034±0.1108 µs. The halves differ by about 2.2 statistical standard deviations. Combined opposite-fold calibration gives 2.0955±0.0932 µs, close to the full calibration, but this split is not a blinded external dataset.
- **Threshold uncertainty:** an event-cluster Bayesian bootstrap of the control quantiles, holding analyzed waveforms fixed, gives about 0.0081 µs scatter in the fitted slope. A separate run bootstrap gives 0.0769 µs. Neither is an independent variance to add blindly to the 0.0939 µs statistical error.

Injections use measured late-pulse templates in **685 regularly sampled valid-trigger waveforms**, including records with competitors. At each run's floor multiplied by 1.5 or 2, recovery is 684/685 (99.85%) at every tested time from 0.85 to 8 µs. Near the threshold, at 1.05 times the floor, recovery declines from about 92% early to 88% at 8 µs; below the floor, at 0.8 times it, recovery is only about 3–6%. Trials at different times in one waveform are correlated. Pointwise waveform-bootstrap intervals are provided; template diversity and the unknown true electron amplitude distribution limit extrapolation.

Consequently, a universal time-efficiency correction cannot be inferred. Conditional acceptance-weighted fits assuming every signal is at 1.05 times its run floor give 2.1377 µs, versus 2.1056 µs for the injected plateau amplitudes. This is a sensitivity test, not a calibrated correction to the physical sample. Residual-background modeling also remains uncertain: an exponential-plus-uniform fit gives about 1.984 µs with a 4.7% uniform fraction over 0.8–6 µs, but improves 2 log likelihood by only 0.24. It does not identify a real background fraction. Selection, acceptance and background sensitivities are separate from statistical uncertainty; no defensible single total systematic error is assigned.

## Implementation and validation

The production change adds an optional minimum delayed amplitude to `src/detector.py`, passes a per-file calibration through `src/pipeline.py` and `src/workflow.py`, and adds `diagnostics/detector_studies/run_amplitude_selection.py`. The runner validates calibration values, records the applied floor, requires a new output directory and saves its calibration and run metadata. `main.py` retains the original selection by default. No lifetime reference, fit limit, polarity or veto criterion was changed.

The complete calibrated production rerun attempted all 19 files, processed 18 and skipped the known invalid file. It produced 1,419 accepted candidates and 1,310 fit events, with τ = 2.105558 ± 0.093866 µs. Every accepted event ID, amplitude and prominence matches the independent census. One equal-height/equal-prominence peak has a one-sample (1.6 ns) timestamp difference because the height floor precedes SciPy distance filtering. This shifts the fitted lifetime by only 0.0000032 µs and does not change the stated precision; timing_tie.json records it. The existing validation script completed on the new production outputs. Ten new regression tests and the four previous regression tests passed; the changed production files pass flake8 and Git whitespace checks. The source-default compatibility tests pass. The original-census event IDs and times also match the archived 6,962-candidate baseline exactly.

Git history, the original reports/results and input data are preserved. Starting source copies are in `source_before/`; the starting SHA is in `provenance.json`. Nothing was committed, pushed, merged or released.

The strongest supported conclusion is that acceptance of small detector-related pulses caused much of the anomalously short reconstructed slope. The amplitude-controlled candidate sample is statistically compatible with the expected muon timescale. The exact electronics/PMT mechanism, remaining purity, material-dependent capture mixture and full energy-dependent efficiency are not calibrated. **The gross discrepancy is substantially explained and removed under the tested selection; an unbiased precision lifetime is not yet demonstrated.** The next experiment should measure prompt-related background and recovery with independently tagged pulsed-light/electronics controls, and test the frozen policy on a new run.

## Diagnostic artifacts and reproduction

- [Before and after fits and residuals](results/figures/calibrated_before_after_residuals.png), [calibrated efficiency and stability](results/figures/calibrated_efficiency_stability.png), [quantile and area-cut stability](results/figures/control_derived_cut_stability.png).
- [Early-control, rejected and retained waveform examples](results/figures/calibrated_waveforms.png); timing/shape candidate replacements (private archive). Examples are chosen by amplitude quantiles or event order, not resemblance to an ideal decay.
- [All-run comparison](results/tables/run_before_after.csv), [early timing by run](results/figures/early_timing_by_run.png), [observable overlap](results/figures/pulse_observable_overlap.png), initial selection/window comparison (private archive).
- `calibrated_fit_diagnostics.csv`, `calibrated_residuals.csv`, `calibrated_injection_efficiency.csv`, `crossfit_validation.csv`, `control_validation_summary.json`, and `calibrated_background_sensitivity.csv` contain the numerical evidence.
- `production_corrected/` holds the fresh production rerun. `amplitude_calibration.json` freezes the detector-derived thresholds. The `background_*.py` scripts reproduce the census, comparisons and diagnostics; `test_*.py` contains regression tests. All are exploratory investigation artifacts, not a new release.

For the maintained calibration, analysis and validation commands, see [Reproduction](reproduction.md). The full exploratory scripts, reports, provenance and event-level outputs are preserved in a verified private archive outside this repository. Public numerical summaries are under `docs/results/tables/`. The preserved nominal production values are 2.105558 ± 0.093866 µs with 1,310 fit events; the independent census differs by only the documented one-sample timing tie.
