from __future__ import annotations
import json
from datetime import date
from pathlib import Path
from collectors.ensemble_forecast import parse_forecast_response, write_forecast


def _make_payload(highs: list[float], lows: list[float], target: str = "2026-04-25"):
    daily = {
        "time": [target],
        "temperature_2m_max": [max(highs)] if highs else [],
        "temperature_2m_min": [min(lows)] if lows else [],
    }
    for i, (h, l) in enumerate(zip(highs, lows)):
        daily[f"temperature_2m_max_member{i:02d}"] = [h]
        daily[f"temperature_2m_min_member{i:02d}"] = [l]
    return {
        "daily": daily,
        "daily_units": {"temperature_2m_max": "°C", "temperature_2m_min": "°C"},
        "latitude": 51.5,
        "longitude": -0.1,
        "timezone": "GMT",
    }


def test_parse_forecast_basic():
    payload = _make_payload([18.0, 19.0, 17.5], [10.0, 11.0, 9.5])
    snap = parse_forecast_response(
        payload,
        city="London",
        latitude=51.5,
        longitude=-0.1,
        target_date=date(2026, 4, 25),
        model_name="test_model",
    )
    assert snap is not None
    assert snap["city"] == "London"
    assert snap["member_count"] == 3
    assert len(snap["member_highs"]) == 3
    assert len(snap["member_lows"]) == 3


def test_parse_forecast_missing_date():
    payload = _make_payload([18.0], [10.0], target="2026-04-25")
    snap = parse_forecast_response(
        payload,
        city="London",
        latitude=51.5,
        longitude=-0.1,
        target_date=date(2026, 4, 30),  # Not in payload
        model_name="test",
    )
    assert snap is None


def test_parse_forecast_empty_daily():
    snap = parse_forecast_response(
        {"daily": {}, "daily_units": {}},
        city="London", latitude=0, longitude=0,
        target_date=date(2026, 4, 25), model_name="test",
    )
    assert snap is None


def test_write_forecast_jsonl(tmp_path: Path):
    snap = {
        "city": "London",
        "member_count": 3,
        "ensemble_high": 18.5,
        "timestamp": "2026-04-25T12:00:00Z",
    }
    write_forecast(snap, tmp_path)
    files = list(tmp_path.glob("forecasts_*.jsonl"))
    assert len(files) == 1
    parsed = json.loads(files[0].read_text().strip())
    assert parsed["city"] == "London"
