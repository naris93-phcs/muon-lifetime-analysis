from collections.abc import Iterable

from src.detector import analyze_event
from src.io import WaveformEvent


def analyze_events(
    events: Iterable[WaveformEvent],
    minimum_amplitudes_v: dict[str, float] | None = None,
) -> list[dict]:
    """
    Analyze a sequence of waveform events.

    Parameters
    ----------
    events : iterable of WaveformEvent
        ROOT waveform events.

    Returns
    -------
    list of dict
        Event-analysis results.
    """

    results = []

    for event in events:
        minimum_amplitude = 0.0
        if minimum_amplitudes_v is not None:
            file_name = event.file_path.name
            if file_name not in minimum_amplitudes_v:
                raise ValueError(f"No amplitude calibration for {file_name}")
            minimum_amplitude = minimum_amplitudes_v[file_name]

        event_results = analyze_event(
            file_name=event.file_path.name,
            event_index=event.event_index,
            time=event.time,
            channel1=event.channel1,
            channel2=event.channel2,
            minimum_delayed_amplitude_v=minimum_amplitude,
        )

        results.extend(event_results)

    return results
