"""Deterministic synthetic waveforms, not experimental data."""

from pathlib import Path

import awkward as ak
import numpy as np
import uproot


def waveform(seed=5, delayed_time=2.0):
    rng = np.random.default_rng(seed)
    t = np.arange(-0.6, 9.4, 0.0016)
    ch1 = rng.normal(0, 0.001, len(t))
    ch2 = rng.normal(0, 0.001, len(t))
    ch1 -= 0.3 * np.exp(-0.5 * ((t - 0.04) / 0.006) ** 2)
    ch2 -= 0.2 * np.exp(-0.5 * ((t - 0.04) / 0.006) ** 2)
    ch2 -= 0.025 * np.exp(-0.5 * ((t - 0.5) / 0.006) ** 2)
    ch2 -= 0.08 * np.exp(-0.5 * ((t - delayed_time) / 0.008) ** 2)
    return t * 1e-6, ch1, ch2


def write_root(path: Path, count=6, mismatch=False):
    events = [waveform(i + 11, 1.0 + i * 0.35) for i in range(count)]
    arrays = {
        key: ak.Array([event[k] for event in events])
        for k, key in enumerate(("time", "channel1", "channel2"))
    }
    if mismatch:
        arrays["channel2"] = ak.Array([event[2][:-1] for event in events])
    with uproot.recreate(path) as output:
        tree = output.mktree("t1", {key: "var * float64" for key in arrays})
        tree.extend(arrays)
