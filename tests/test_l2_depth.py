from __future__ import annotations
import json
from pathlib import Path
from collectors.l2_depth import _parse_book, compute_snapshot, write_delta, write_snapshot


def test_parse_book_valid():
    raw = {
        "bids": [{"price": "0.50", "size": "100"}, {"price": "0.52", "size": "200"}],
        "asks": [{"price": "0.55", "size": "150"}, {"price": "0.57", "size": "50"}],
    }
    bids, asks = _parse_book(raw)
    assert bids == [(0.50, 100.0), (0.52, 200.0)]
    assert asks == [(0.55, 150.0), (0.57, 50.0)]


def test_parse_book_empty():
    bids, asks = _parse_book({})
    assert bids == []
    assert asks == []


def test_compute_snapshot_mid_and_spread():
    snap = compute_snapshot(
        token_id="abc",
        market_slug="test-market",
        sport="tennis",
        bids=[(0.50, 100), (0.52, 200)],
        asks=[(0.55, 150), (0.57, 50)],
    )
    assert snap["best_bid"] == 0.52
    assert snap["best_ask"] == 0.55
    assert snap["mid_price"] == 0.535
    assert snap["spread"] == 0.03


def test_compute_snapshot_depth_usd():
    snap = compute_snapshot(
        token_id="abc",
        market_slug="test",
        sport="ufc",
        bids=[(0.50, 100), (0.52, 200)],
        asks=[(0.55, 150)],
    )
    assert snap["bid_depth_usd"] == round(0.50 * 100 + 0.52 * 200, 4)
    assert snap["ask_depth_usd"] == round(0.55 * 150, 4)


def test_compute_snapshot_empty_book():
    snap = compute_snapshot(
        token_id="abc", market_slug="", sport="",
        bids=[], asks=[],
    )
    assert snap["mid_price"] == 0.0
    assert snap["spread"] == 0.0


def test_compute_snapshot_max_levels():
    bids = [(0.01 * i, 10) for i in range(1, 50)]
    snap = compute_snapshot(
        token_id="abc", market_slug="", sport="",
        bids=bids, asks=[(0.99, 10)],
        max_levels=5,
    )
    assert snap["bid_levels"] == 5


def test_write_snapshot_jsonl(tmp_path: Path):
    snap = compute_snapshot(
        token_id="abc", market_slug="test", sport="tennis",
        bids=[(0.5, 100)], asks=[(0.6, 50)],
    )
    write_snapshot(snap, tmp_path)
    files = list(tmp_path.glob("l2_depth_*.jsonl"))
    assert len(files) == 1
    line = files[0].read_text().strip()
    parsed = json.loads(line)
    assert parsed["token_id"] == "abc"
    assert parsed["mid_price"] == 0.55


def test_price_change_write_delta_produces_correct_output(tmp_path: Path):
    """Verify write_delta produces correct JSONL for price_change events."""
    deltas = [
        {"event_type": "price_change", "token_id": "token_A",
         "market_slug": "m-a", "sport": "tennis", "side": "BUY",
         "price": "0.72", "size": "150"},
        {"event_type": "price_change", "token_id": "token_B",
         "market_slug": "m-b", "sport": "ufc", "side": "SELL",
         "price": "0.30", "size": "0"},
    ]
    for d in deltas:
        write_delta(d, tmp_path)

    files = list(tmp_path.glob("l2_depth_*.jsonl"))
    assert len(files) == 1
    lines = files[0].read_text().strip().split("\n")
    assert len(lines) == 2
    d0 = json.loads(lines[0])
    d1 = json.loads(lines[1])
    assert d0["token_id"] == "token_A"
    assert d1["token_id"] == "token_B"
    assert d0["side"] == "BUY"
    assert d1["size"] == "0"
