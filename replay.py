"""Offline illustration of data availability using synthetic observations."""

from dataclasses import dataclass
from datetime import time


@dataclass(frozen=True)
class Observation:
    measured: time
    received: time
    celsius: int


def latest_known(records: list[Observation], decision: time) -> Observation | None:
    """Return the newest measurement received by decision time on one UTC day."""
    known = (r for r in records if r.measured <= r.received <= decision)
    return max(known, key=lambda r: (r.measured, r.received), default=None)


if __name__ == "__main__":
    weather = [
        Observation(time(11, 50), time(11, 51), 18),
        Observation(time(12, 0), time(12, 3), 21),
    ]
    # Two invented market snapshots taken at the decision times.
    for decision, quantity in [(time(12, 1), None), (time(12, 4), 12)]:
        reading = latest_known(weather, decision)
        temperature = "Unknown" if reading is None else f"{reading.celsius}°C"
        depth = "Unknown" if quantity is None else f"{quantity} contracts"
        print(f"{decision:%H:%M} UTC | {temperature} | best ask quantity: {depth}")
