"""Dataset-bound amplitude calibration from background-enriched early pulses."""

import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import awkward as ak
import numpy as np
import uproot

from src import config
from src.detector import (
    baseline_and_noise,
    find_delayed_channel2_peaks,
    validate_initial_trigger,
)

CONTROL_WINDOW_US = (0.4, 0.8)
CONTROL_QUANTILE = 0.95
_SETTING_NAMES = (
    "BASELINE_END_US",
    "TRIGGER_START_US",
    "TRIGGER_END_US",
    "TRIGGER_MIN_SIGMA",
    "DECAY_SEARCH_START_US",
    "DECAY_SEARCH_END_US",
    "DELAYED_HEIGHT_SIGMA",
    "DELAYED_PROMINENCE_SIGMA",
    "MIN_PEAK_DISTANCE_NS",
    "MIN_PEAK_WIDTH_NS",
    "COINCIDENCE_WINDOW_NS",
    "CH1_VETO_SIGMA",
    "CH1_TO_CH2_MAX_RATIO",
    "ONE_CANDIDATE_PER_EVENT",
)


def settings() -> dict:
    return {name: getattr(config, name) for name in _SETTING_NAMES}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def root_files(directory: Path) -> list[Path]:
    paths = sorted(Path(directory).glob("*.root"))
    if not paths:
        raise FileNotFoundError(f"No ROOT files found in {directory}")
    return paths


def generate_calibration(paths: list[Path]) -> dict:
    """Use all eligible control peaks, never fitted lifetimes or reference values.

    Invalid records are counted and skipped for calibration. Analysis retains
    the historical whole-file skip on a malformed ROOT acquisition.
    """
    records, thresholds, excluded = {}, {}, {}
    for path in paths:
        print(f"Calibrating {path.name}", flush=True)
        amplitudes, counts = [], Counter()
        entries = 0
        with uproot.open(path) as source:
            tree = source[config.ROOT_TREE_NAME]
            missing = {"time", "channel1", "channel2"} - set(tree.keys())
            if missing:
                raise ValueError(f"{path.name}: missing branches {sorted(missing)}")
            entries = tree.num_entries
            for arrays in tree.iterate(
                ["time", "channel1", "channel2"], step_size="100 MB", library="ak"
            ):
                for index in range(len(arrays["time"])):
                    time, ch1, ch2 = (
                        np.asarray(ak.to_numpy(arrays[key][index]), dtype=float)
                        for key in ("time", "channel1", "channel2")
                    )
                    if len(time) < 3 or not (len(time) == len(ch1) == len(ch2)):
                        counts["invalid_lengths"] += 1
                        continue
                    if not all(np.isfinite(v).all() for v in (time, ch1, ch2)):
                        counts["nonfinite"] += 1
                        continue
                    if not np.all(np.diff(time) > 0):
                        counts["time_order"] += 1
                        continue
                    time_us = time * 1e6
                    try:
                        b1, s1 = baseline_and_noise(time_us, ch1)
                        b2, s2 = baseline_and_noise(time_us, ch2)
                    except ValueError:
                        counts["invalid_baseline"] += 1
                        continue
                    y1, y2 = b1 - ch1, b2 - ch2
                    if not validate_initial_trigger(time_us, y1, y2, s1, s2)[0]:
                        counts["invalid_trigger"] += 1
                        continue
                    counts["valid_trigger"] += 1
                    candidates = find_delayed_channel2_peaks(
                        time_us, y2, s2, search_start_us=0.3, retain_all=True
                    )
                    amplitudes.extend(
                        p["channel2_amplitude_v"]
                        for p in candidates
                        if CONTROL_WINDOW_US[0]
                        <= p["decay_time_us"]
                        < CONTROL_WINDOW_US[1]
                    )
        record = {
            "sha256": sha256(path),
            "size_bytes": path.stat().st_size,
            "entries": entries,
            "control_peak_count": len(amplitudes),
            "record_counts": dict(counts),
        }
        if amplitudes:
            threshold = float(np.quantile(amplitudes, CONTROL_QUANTILE))
            thresholds[path.name] = threshold
            record.update(status="calibrated", threshold_v=threshold)
        else:
            reason = "No eligible early-control pulses; no calibration inferred"
            excluded[path.name] = reason
            record.update(status="excluded", reason=reason)
        records[path.name] = record
    if not thresholds:
        raise ValueError("No files supplied eligible early-control pulses")
    return {
        "schema_version": 2,
        "selection": "early_control_amplitude",
        "quantile": CONTROL_QUANTILE,
        "control_window_us": list(CONTROL_WINDOW_US),
        "control_search_start_us": 0.3,
        "time_unit": "s",
        "voltage_unit": "V",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "detector_settings": settings(),
        "files": records,
        "thresholds_v": thresholds,
        "excluded_files": excluded,
        "interpretation": (
            "Background-enriched controls are not pure noise. This is a "
            "dataset-specific candidate selection, not an absolute calibration."
        ),
    }


def load_calibration(path: Path) -> dict:
    profile = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if profile.get("schema_version") != 2:
        raise ValueError("Dataset-bound schema 2 required; regenerate calibration")
    if (
        profile.get("quantile") != CONTROL_QUANTILE
        or profile.get("control_window_us") != list(CONTROL_WINDOW_US)
        or profile.get("control_search_start_us") != 0.3
        or profile.get("selection") != "early_control_amplitude"
        or profile.get("time_unit") != "s"
        or profile.get("voltage_unit") != "V"
    ):
        raise ValueError("Incompatible calibration method or units")
    if profile.get("detector_settings") != settings():
        raise ValueError("Calibration detector settings do not match this analysis")
    thresholds = profile.get("thresholds_v")
    records = profile.get("files")
    excluded = profile.get("excluded_files")
    if not all(isinstance(v, dict) for v in (thresholds, records, excluded)):
        raise ValueError("Calibration mappings are missing")
    if not thresholds or set(records) != set(thresholds) | set(excluded):
        raise ValueError("Incomplete calibration file coverage")
    if set(thresholds) & set(excluded):
        raise ValueError("A file cannot be both calibrated and excluded")
    for name, record in records.items():
        if (
            not isinstance(name, str)
            or Path(name).name != name
            or "/" in name
            or "\\" in name
            or not name.endswith(".root")
        ):
            raise ValueError("Calibration keys must be ROOT basenames")
        if not isinstance(record, dict):
            raise ValueError(f"Invalid file record for {name}")
        digest = record.get("sha256", "")
        if (
            not isinstance(digest, str)
            or len(digest) != 64
            or any(c not in "0123456789abcdef" for c in digest)
        ):
            raise ValueError(f"Invalid fingerprint for {name}")
        if type(record.get("size_bytes")) is not int or record["size_bytes"] <= 0:
            raise ValueError(f"Invalid file size for {name}")
        if name in thresholds:
            value = thresholds[name]
            if (
                type(value) not in (int, float)
                or not np.isfinite(value)
                or value <= 0
                or record.get("threshold_v") != value
                or record.get("status") != "calibrated"
            ):
                raise ValueError(f"Invalid amplitude calibration for {name}")
        elif record.get("status") != "excluded":
            raise ValueError(f"Invalid exclusion for {name}")
    return profile


def validate_dataset(profile: dict, paths: list[Path]) -> None:
    """Preflight the entire dataset before opening output files or reconstructing."""
    if {p.name for p in paths} != set(profile["files"]):
        raise ValueError("Dataset file set differs from calibration manifest")
    for path in paths:
        record = profile["files"][path.name]
        if (
            path.stat().st_size != record["size_bytes"]
            or sha256(path) != record["sha256"]
        ):
            raise ValueError(f"Dataset fingerprint mismatch: {path.name}")
