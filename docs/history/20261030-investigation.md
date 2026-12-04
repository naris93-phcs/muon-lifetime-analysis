# ROOT muon-lifetime investigation — 30 October 2026

**Finding:** the nominal ~1.034 µs result is reproducible, but the selected sample is not described by one exponential over 0.8–6 µs. The strongest evidence points to a small-pulse, early-time detector population, admitted differently across runs by noise-dependent thresholds. PMT afterpulsing and electronics response are plausible mechanisms, not experimentally proven identifications. Two software defects were corrected; neither resolves the physical discrepancy.

## Before and after the corrections

| Quantity | Original | Corrected |
|---|---:|---:|
| Accepted candidates | 6,963 | 6,962 |
| Fit events, 0.8–6 µs | 6,612 | 6,611 |
| Nominal lifetime (µs) | 1.034021 ± 0.013939 | 1.034107 ± 0.013942 |

The full corrected pipeline and existing validation were rerun on all available input files. All retained candidate rows are exactly unchanged. 20 records are now explicitly rejected as `nonfinite_samples`; 1 previously accepted candidate was removed: `CH_t12_131223_1.root`, entry 9642, t=1.325456 µs. Its CH2 waveform contains eight −∞ samples at scope times −0.13454 to −0.12894 µs, which previously survived the robust baseline and prompt-window checks. The correction rejects malformed input rather than imputing it. The known channel-length mismatch remains excluded.

The separate tail diagnostic now uses production input paths and the shared finite-window likelihood, applies the configured 6 µs upper cut, and normalizes to that fixed bound rather than the sample maximum. On the same 2,594 observations in 1.5–6 µs, the old lower-only formula gives 1.38784 µs; the corrected estimate is 1.77533 ± 0.05518 µs. This isolates the diagnostic's truncation error; it is **not** a before/after change to the nominal production lifetime. The old standalone diagnostic also had a broken repository-root path after directory reorganization.

All four regression tests passed, including the actual malformed ROOT event, 27 non-finite-input subcases, unchanged valid-event output, and a known finite-window lifetime through the corrected plotting diagnostic. No detection thresholds, channel assignments, veto rules or nominal fit boundaries were changed. **The physical lifetime discrepancy is not resolved.**


## Data and reproduction

The local dataset contains 19 ROOT files and 262,596 tree entries. The production pipeline processes 18 files; `CH_t12_150124.root` is skipped because its first entry has 6,250 time/CH1 samples but 12,500 CH2 samples. No resampling or invented channel-time mapping was applied. The other files contain 246,241 entries.

The original full rerun produced 6,963 accepted candidates, including 6,612 in the nominal fit window, and **τ = 1.034021 ± 0.013939 µs**. Candidate, detector-result, per-file and fit-stability tables reproduce the saved tables exactly. `validate_runs.py` also completed. There was no pre-existing automated assertion-based test suite found; the validation script is a descriptive analysis, not a physics acceptance test.

Several older diagnostics still reference removed CSV APIs, obsolete result directories, or lower-cut-only estimators. Those are not executed by the production pipeline and should not be treated as independent validation of its result. The bounded-fit implementation in `src/analysis.py`, used by `main.py` and `validate_runs.py`, was audited directly.

Only `src/detector.py` and `diagnostics/statistics/plot_exponential_tail_fit.py` were changed. The starting implementation remains in Git at the SHA recorded in `original_head.txt`; exact local copies of the changed files are also saved here. Nothing was committed or pushed. Original data, README, and result files were preserved. The many pre-existing tracked changes were line-ending differences, not substantive code differences. Audit outputs are separate from production results.

## What the code actually does

- Baseline: per-channel median for scope times below −0.10 µs; noise: 1.4826 × MAD, falling back to ordinary standard deviation.
- Both channels are treated as negative-going signals. A maximum excursion of at least 20 noise sigmas in **each** channel within [−0.10, 0.20] µs validates the prompt event. This checks amplitudes in a common window, not prompt-to-prompt timing coincidence.
- Delayed search: CH2, 0.8–9 µs; height and prominence each ≥6 noise sigmas, peak separation ≥40 ns, half-prominence width ≥2 ns. The most prominent peak is selected, regardless of other candidates.
- Veto: CH1 maximum within ±40 ns of that CH2 peak must exceed **both** 8 noise sigmas and 20% of the CH2 amplitude to reject it. The veto is applied after ranking; no fallback candidate is selected.
- Recorded delay is the CH2 peak's **scope timestamp**, without subtracting an event-specific prompt time. Fit selection is 0.8–6 µs, narrower than the detection window.

The available time arrays are consistent numerically with seconds, with 0.8 or 1.6 ns sampling and endpoints about 9.4–9.5 µs (one run extends to 18.8 µs). No examined event ends before the fit limit. Of 7,942 examined candidate-bearing or regularly sampled entries, all time arrays were increasing; one had non-finite CH2 amplitudes. An independent clock calibration is not available from these checks.

Prompt CH2 times have run-dependent modes near −0.097 and +0.044 µs. Such offsets require calibration, but are much smaller than the discrepancy. A constant offset does not change an exponential slope when the corresponding selection bounds are handled consistently. CH1 has a nearly fixed ~1.455 V prompt excursion and ~139 ns width: it looks logic-like or saturated. CH2 has variable analog pulse amplitudes. The actual wiring, gain and saturation settings must be established before interpreting CH1/CH2 amplitude ratios physically; the waveforms do not justify blindly swapping channels.

## Statistical audit

For a single exponential conditioned on a finite interval [a,b], the implemented density is

\[
f(t\mid\tau,a,b)=\frac{e^{-(t-a)/\tau}}{\tau[1-e^{-(b-a)/\tau}]}.
\]

Thus the negative log likelihood is

\[
N\log\tau + \sum_i(t_i-a)/\tau + N\log[1-e^{-(b-a)/\tau}].
\]

**The production implementation includes both cuts, with the correct normalization sign.** An independent minimization gives 1.034023 µs. Its conditional 95% profile interval is [1.00725, 1.06191] µs; this is not a physical confidence interval when the model is wrong. Ignoring the upper cut on the same nominal sample gives 0.99976 µs, so fixing truncation cannot double the production estimate: it is already fixed there.

Fifteen deterministic synthetic quantile checks, covering lifetimes 0.5–10 µs and three fit intervals, recover their inputs within 0.001 µs. In 500 ideal truncated-exponential experiments at τ=2.197 µs, N=6,612, the mean fit is 2.1952 µs, empirical scatter 0.04634 µs, mean reported error 0.04496 µs, and one-sigma coverage 67.6%. This supports the likelihood and curvature errors **under the assumed model**.

| Lower cut (µs); upper cut fixed at 6 | N | τ (µs), statistical only | Fitted-model KS bootstrap p |
|---|---:|---:|---:|
| 0.8 | 6,612 | 1.0340 ± 0.0139 | 0/1,000 simulations exceed observed D |
| 1.0 | 5,299 | 1.0728 ± 0.0166 | 0/1,000 |
| 1.2 | 3,834 | 1.2964 ± 0.0261 | 0/1,000 |
| 1.5 | 2,594 | 1.7753 ± 0.0552 | 0/1,000 |
| 2.0 | 1,843 | 1.9559 ± 0.0852 | 0.343 |
| 2.5 | 1,357 | 2.0042 ± 0.1161 | 0.067 |
| 3.0 | 982 | 2.0457 ± 0.1625 | 0.060 |

The nominal KS distance is 0.1473. Bootstrap simulations refit τ in each replica, avoiding the usual fitted-parameter KS error. Zero exceedances imply a resolution-limited Monte Carlo p≈0.001 (approximately 0.003 upper 95% bound), not an exact zero. The larger-cut fits are **sensitivity diagnostics**, not a newly selected lifetime measurement. A cutoff chosen after looking for agreement with 2.197 would introduce additional bias. Even the existing 1.5 µs tail fit fails this model check.

Run-to-run variation is substantial. A descriptive bootstrap over the 18 runs gives ~0.105 µs scatter, versus the nominal 0.014 µs curvature error; this is a sensitivity illustration, not a calibrated systematic-error prescription. The quoted production uncertainty omits detector efficiency, non-decay backgrounds, channel interpretation, run dependence and model inadequacy.

## Evidence about the low value

1. **Pulse populations differ.** Median selected CH2 amplitude/width is 18.0 mV/12.4 ns in 0.8–1.0 µs, versus 34.3 mV/16.8 ns in 3–6 µs. There are 4,018 candidates below 1.5 µs. Representative local waveforms show small negative pulses rather than a simple timing-unit error. Candidate-bearing waveform averages and pre-cut extrema show repeatable structures around 0.5 and 0.63 µs; the 0.8 µs veto does not establish that all subsequent detector response is gone.
2. **Run thresholds matter.** Median CH2 baseline noise varies from ~1.44 to 10.89 mV among runs. Six-sigma selection therefore imposes very different absolute pulse thresholds. Across 18 runs, median noise and early-candidate fraction have Spearman correlation −0.709 (exploratory p≈0.001). The low-noise runs dominate much of the short-time population. Post-trigger baseline noise is generally similar to pretrigger noise (median late/pre ratio 1.026), so a gross universal noise-underestimate is not evident.
3. **Veto changes are too small.** On the original sample, removing the veto gives 1.04278 ± 0.01401 µs. Ranking after veto gives 1.03614 ± 0.01396 µs and rescues 16 candidates overall. Only 92 selected peaks were vetoed originally. Neither counterfactual was adopted as a correction.
4. **Injection checks do not show a large late-time efficiency loss in clean records.** In 180 candidate-free real waveforms, ten per run, Gaussian pulses (σ=6 ns, FWHM≈14 ns) were injected at eight times from 0.85 to 8 µs. Recovery is 23–28% for 20 mV, 94–97% for 50 mV, and 100% for 100 mV. There is strong amplitude dependence but no large systematic decline with delay. These selected controls cannot measure overall false-positive rates or efficiency in events containing competing pulses.
5. **Competition is a plausible bias mechanism, not a proven decomposition.** 12.45% of accepted events contain multiple qualifying CH2 candidates. In a labeled synthetic illustration, ideal decays with τ=2.197 µs reconstruct consistently with their generated sample (2.2867±0.0648 µs versus generated-sample fit 2.2733 µs). Adding stronger early pulses to 60% of synthetic events changes the reconstruction to 0.7905 µs while the generated decay sample fits 2.1291 µs. These deliberately simple simulations demonstrate susceptibility of strongest-peak selection; they do not estimate the real afterpulse fraction.
6. **The data are not just symmetric baseline excursions.** A regular-index sample of 858 valid-trigger records contains 30 negative candidate events and zero positive candidates under the sign-reversed search. This supports a negative-pulse population, but does not distinguish decay scintillation, PMT afterpulses, and electronics transients.

The pipeline's acceptance fraction is conditional on returned records: valid-trigger events with no delayed candidate return an empty list. Originally, 220,746 processed entries therefore do not appear in the detector-result table. 6,963/25,495 is not detector efficiency; the unconditional selection fraction among the 246,241 processed entries is ~2.83%. Acquisition preselection and stopping efficiency remain unknown.

## Physics and remaining validation

For negative muons, disappearance includes decay plus nuclear capture. Carbon lifetimes are about 2.03 µs; a positive/negative mixture stopping in the documented plastic cannot explain a ~1.03 µs slope by capture alone. Stopping in other materials could change this conclusion, but needs actual material/geometry evidence. See [Suzuki, Measday & Roalsvig, PRC 35 (1987), Table III](https://dpnc.unige.ch/~bravar/LaboIV/tvmuonos/Suzuki_PRC35_87_2212.pdf).

PMT afterpulses can occur hundreds of ns to several µs after a large pulse, so they are physically plausible here; timing alone cannot identify them. See the [Hamamatsu PMT handbook, afterpulsing discussion](https://www.hamamatsu.com/resources/pdf/etd/PMT_handbook_v4E.pdf). Peak width here means width at half prominence, not necessarily physical FWHM; see [SciPy peak-width documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.peak_widths.html).

Priority next steps are to recover the channel wiring, discriminator/trigger mode, PMT voltages and gain settings for each run; measure the delayed response using pulsed light/electronics controls without stopped muons; vary HV and cable/termination settings to discriminate PMT afterpulsing from reflections; and inject measured pulse templates into unbiased waveforms including competing pulses. Only after calibrating time/amplitude-dependent efficiency and background should a run-dependent decay-plus-background model be used to report a physical lifetime. Do not select amplitude cuts, runs or fit thresholds because they approach 2.197 µs.

## Archived artifacts

This historical report describes the October 2026 investigation. Its full original report, scripts, figures, numerical results and reproduction commands are preserved in the private archive. Use the current [reproduction guide](../reproduction.md) for v4.0.0.
