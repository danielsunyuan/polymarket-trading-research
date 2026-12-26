from __future__ import annotations
from collectors.london_history import PricePoint, _event_history_window, _token_batches, validate_event_histories


def test_token_batches_respects_batch_limit():
    token_ids = [f"tok-{i}" for i in range(45)]

    batches = list(_token_batches(token_ids, batch_size=20))

    assert batches == [
        [f"tok-{i}" for i in range(20)],
        [f"tok-{i}" for i in range(20, 40)],
        [f"tok-{i}" for i in range(40, 45)],
    ]


def test_validate_event_histories_rejects_missing_tokens_and_out_of_range_points():
    histories = {
        "yes-token": [
            PricePoint(t=1778716800, p=0.25),
            PricePoint(t=1778716860, p=1.2),
        ],
    }

    errors = validate_event_histories(
        expected_token_ids=["yes-token", "no-token"],
        histories=histories,
        start_ts=1778716800,
        end_ts=1778954400,
    )

    assert "missing history for token no-token" in errors
    assert "price out of range for token yes-token at 1778716860: 1.2" in errors


def test_validate_event_histories_allows_all_tokens_missing_for_empty_event():
    errors = validate_event_histories(
        expected_token_ids=["yes-token", "no-token"],
        histories={},
        start_ts=1778716800,
        end_ts=1778954400,
    )

    assert errors == []


def test_event_history_window_clamps_invalid_start_after_end():
    event = {
        "createdAt": "2026-05-19T22:00:01Z",
        "startDate": "2026-05-17T04:00:00Z",
        "endDate": "2026-05-19T12:00:00Z",
    }

    start_ts, end_ts = _event_history_window(event)

    assert start_ts <= end_ts
    assert start_ts == 1778990400
    assert end_ts == 1779192000
