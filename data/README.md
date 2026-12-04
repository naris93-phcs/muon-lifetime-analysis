# Experimental data

Raw ROOT and CSV waveforms are not distributed. Supply a private directory explicitly with `--data-dir`. ROOT files require a `t1` tree with `time`, `channel1`, and `channel2` arrays; time is in seconds and channels are in volts. Calibration profiles bind to exact file SHA-256 fingerprints and detector settings. See [the reproduction guide](../docs/reproduction.md).
