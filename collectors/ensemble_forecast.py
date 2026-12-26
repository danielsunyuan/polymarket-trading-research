from __future__ import annotations
import json
import re
from datetime import UTC, date, datetime
from pathlib import Path


_MAX_MEMBER_RE = re.compile(r"^temperature_2m_max_member(?P<member>\d+)$")


_MIN_MEMBER_RE = re.compile(r"^temperature_2m_min_member(?P<member>\d+)$")


def parse_forecast_response(
    payload: dict,
    *,
    city: str,
    latitude: float,
    longitude: float,
    target_date: date,
    model_name: str,
) -> dict | None:
    """Parse Open-Meteo ensemble response into a snapshot dict."""
    daily = payload.get("daily")
    daily_units = payload.get("daily_units")
    if not isinstance(daily, dict) or not isinstance(daily_units, dict):
        return None

    times = daily.get("time")
    if not isinstance(times, list):
        return None

    index = None
    for idx, raw_time in enumerate(times):
        try:
            if date.fromisoformat(str(raw_time).strip()) == target_date:
                index = idx
                break
        except ValueError:
            continue
    if index is None:
        return None

    def _float_at(series, idx):
        if not isinstance(series, list) or idx >= len(series):
            return None
        try:
            return float(series[idx])
        except (TypeError, ValueError):
            return None

    ensemble_high = _float_at(daily.get("temperature_2m_max"), index)
    ensemble_low = _float_at(daily.get("temperature_2m_min"), index)

    max_keys = {}
    min_keys = {}
    for key in daily:
        m = _MAX_MEMBER_RE.match(key)
        if m:
            max_keys[m.group("member")] = key
            continue
        m = _MIN_MEMBER_RE.match(key)
        if m:
            min_keys[m.group("member")] = key

    member_highs = []
    member_lows = []
    for mid in sorted(set(max_keys) & set(min_keys)):
        high = _float_at(daily.get(max_keys[mid]), index)
        low = _float_at(daily.get(min_keys[mid]), index)
        if high is not None and low is not None:
            member_highs.append(high)
            member_lows.append(low)

    if not member_highs:
        return None

    # Extract unit
    unit = ""
    for k in ("temperature_2m_max", "temperature_2m_min"):
        raw = str(daily_units.get(k, "")).strip()
        letters = "".join(ch for ch in raw if ch.isalpha())
        if letters:
            unit = letters.upper()
            break

    return {
        "city": city,
        "latitude": latitude,
        "longitude": longitude,
        "target_date": target_date.isoformat(),
        "member_highs": member_highs,
        "member_lows": member_lows,
        "member_count": len(member_highs),
        "ensemble_high": ensemble_high,
        "ensemble_low": ensemble_low,
        "model_name": model_name,
        "source": "open_meteo_ensemble",
        "temperature_unit": unit,
        "timestamp": datetime.now(tz=UTC).isoformat(),
    }


def _jsonl_path(output_dir: Path) -> Path:
    date_str = datetime.now(tz=UTC).strftime("%Y-%m-%d")
    return output_dir / f"forecasts_{date_str}.jsonl"


def write_forecast(snapshot: dict, output_dir: Path) -> None:
    path = _jsonl_path(output_dir)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(snapshot, separators=(",", ":")) + "\n")
        f.flush()
