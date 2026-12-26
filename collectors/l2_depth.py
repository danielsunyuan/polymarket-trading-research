from __future__ import annotations
import json
from datetime import UTC, datetime
from pathlib import Path


def _parse_book(raw: dict) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """Parse CLOB /book or WS book event into (bids, asks) as [(price, size), ...]."""
    bids = []
    for entry in raw.get("bids", []):
        try:
            bids.append((float(entry["price"]), float(entry["size"])))
        except (KeyError, ValueError, TypeError):
            continue
    asks = []
    for entry in raw.get("asks", []):
        try:
            asks.append((float(entry["price"]), float(entry["size"])))
        except (KeyError, ValueError, TypeError):
            continue
    return bids, asks


def compute_snapshot(
    *,
    token_id: str,
    market_slug: str,
    sport: str,
    bids: list[tuple[float, float]],
    asks: list[tuple[float, float]],
    max_levels: int = 20,
    event_type: str = "snapshot",
) -> dict:
    """Compute a snapshot dict from parsed bids/asks."""
    trimmed_bids = bids[-max_levels:] if len(bids) > max_levels else bids
    trimmed_asks = asks[:max_levels] if len(asks) > max_levels else asks

    best_bid = trimmed_bids[-1][0] if trimmed_bids else 0.0
    best_ask = trimmed_asks[0][0] if trimmed_asks else 0.0
    mid_price = round((best_bid + best_ask) / 2, 6) if (best_bid and best_ask) else 0.0
    spread = round(best_ask - best_bid, 6) if (best_bid and best_ask) else 0.0

    bid_depth_usd = round(sum(p * s for p, s in trimmed_bids), 4)
    ask_depth_usd = round(sum(p * s for p, s in trimmed_asks), 4)

    return {
        "event_type": event_type,
        "token_id": token_id,
        "market_slug": market_slug,
        "sport": sport,
        "bids": trimmed_bids,
        "asks": trimmed_asks,
        "best_bid": best_bid,
        "best_ask": best_ask,
        "mid_price": mid_price,
        "spread": spread,
        "bid_depth_usd": bid_depth_usd,
        "ask_depth_usd": ask_depth_usd,
        "bid_levels": len(trimmed_bids),
        "ask_levels": len(trimmed_asks),
        "timestamp": datetime.now(tz=UTC).isoformat(),
    }


def _jsonl_path(output_dir: Path) -> Path:
    date_str = datetime.now(tz=UTC).strftime("%Y-%m-%d")
    return output_dir / f"l2_depth_{date_str}.jsonl"


def write_snapshot(snapshot: dict, output_dir: Path) -> None:
    path = _jsonl_path(output_dir)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(snapshot, separators=(",", ":")) + "\n")
        f.flush()


def write_delta(delta: dict, output_dir: Path) -> None:
    """Write a price_change delta event."""
    path = _jsonl_path(output_dir)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(delta, separators=(",", ":")) + "\n")
        f.flush()
