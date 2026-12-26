from __future__ import annotations
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class PricePoint:
    t: int
    p: float


def _parse_utc(value: str | datetime) -> datetime:
    if isinstance(value, datetime):
        dt = value
    else:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _event_history_window(event: dict[str, Any]) -> tuple[int, int]:
    end_ts = int(_parse_utc(event["endDate"]).timestamp())
    candidates = [end_ts]
    for field in ("createdAt", "startDate"):
        value = event.get(field)
        if value:
            candidates.append(int(_parse_utc(value).timestamp()))
    start_ts = min(candidates)
    if start_ts > end_ts:
        start_ts = end_ts
    return start_ts, end_ts


def _token_batches(token_ids: list[str], batch_size: int = 20) -> list[list[str]]:
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")
    return [token_ids[i : i + batch_size] for i in range(0, len(token_ids), batch_size)]


def validate_event_histories(
    expected_token_ids: list[str],
    histories: dict[str, list[PricePoint]],
    start_ts: int,
    end_ts: int,
) -> list[str]:
    if expected_token_ids and all(not histories.get(token_id) for token_id in expected_token_ids):
        return []

    errors: list[str] = []
    for token_id in expected_token_ids:
        points = histories.get(token_id)
        if not points:
            errors.append(f"missing history for token {token_id}")
            continue

        previous_ts: int | None = None
        for point in points:
            if point.t < start_ts or point.t > end_ts:
                errors.append(f"timestamp out of range for token {token_id} at {point.t}")
            if not 0.0 <= point.p <= 1.0:
                errors.append(f"price out of range for token {token_id} at {point.t}: {point.p}")
            if previous_ts is not None and point.t < previous_ts:
                errors.append(f"timestamps not sorted for token {token_id}: {previous_ts} then {point.t}")
            previous_ts = point.t
    return errors
