from __future__ import annotations
from collectors.universe_stream import _extract_london_weather_target_date, _extract_weather_line_c


def test_extract_weather_line_c_from_london_slugs():
    assert _extract_weather_line_c("highest-temperature-in-london-on-june-17-2026-24c", "") == 24.0
    assert _extract_weather_line_c("highest-temperature-in-london-on-june-17-2026-22corbelow", "") == 22.0
    assert _extract_weather_line_c("highest-temperature-in-london-on-june-17-2026-32corhigher", "") == 32.0


def test_extract_london_weather_target_date_from_slugs():
    assert (
        _extract_london_weather_target_date("highest-temperature-in-london-on-june-17-2026-24c")
        == "2026-06-17"
    )
    assert (
        _extract_london_weather_target_date("lowest-temperature-in-london-on-december-3-2026-4c")
        == "2026-12-03"
    )
    assert _extract_london_weather_target_date("temperature-in-paris-on-june-17-2026-24c") is None
