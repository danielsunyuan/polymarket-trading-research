# Polymarket Trading Research

As part of Entropy Labs, I built a pipeline to record Polymarket activity and replay decisions on London weather markets. One question shaped the work. **What could the bot actually see when it made a decision?**

[Run the offline example](#try-a-replay) · [Read the code](replay.py) · [Research notes](#what-i-tested)

## How the pieces fit

```mermaid
flowchart TD
    A[Polymarket market data] --> B[OGMA collector · AWS Ireland]
    B --> C[JSONL updates and snapshots]
    C --> D[Local archive]
    E[Weather observations] --> D
    D --> F[Timestamp and coverage checks]
    F --> G[Replay inputs]
    G -.-> N[NautilusTrader]
    W[Weather trading algorithms] -.-> N
    H[Geopolitical news crawlers] -.-> N
    S[Synthetic orders] --> N
    N --> T[Offline execution tests]
```

Solid lines describe the collection workflow and the separate offline test. Dotted lines show the research design. I haven’t verified the entire chain in a single run.

## Try a replay

A weather station records a reading at 12:00. The collector receives it at 12:03. A replay at 12:01 should still use the earlier reading.

Run [replay.py](replay.py) with Python 3.10 or newer. It uses the standard library and synthetic records only.

```sh
python3 replay.py
```

| Decision time (UTC) | Latest known temperature | Available quantity at the best ask |
| --- | --- | --- |
| 12:01 | 18°C | Unknown |
| 12:04 | 21°C | 12 contracts |

The example checks when records arrived and flags missing order book detail. A quoted price alone can’t establish how many contracts would have filled. Even a recorded quantity doesn’t guarantee a fill.

This is a small demonstration written for this repository. It makes no network calls and doesn’t run NautilusTrader or place orders.

## What I tested

I started with a bot that traded London weather markets on Polymarket. I later used paper testing to study how decisions held up in replay.

I ran OGMA on AWS in Ireland and copied its output to local storage. I needed to check whether each file parsed, whether timestamps had gaps and whether a feed was repeating stale observations. Some market snapshots lacked order book detail. I also couldn’t trace the origin of some weather observations.

I tested order handling offline with synthetic events in [NautilusTrader](https://github.com/nautechsystems/nautilus_trader). That exercise let me inspect how the framework handled simulated orders. It didn’t establish strategy performance.

## Archive snapshot

**2.15 TB across 54,493 readable files** on 9 December 2026.

| Selected contents | Approximate size |
| --- | ---: |
| Market recordings | 1.7 TiB |
| Market snapshots | 93 GiB |
| Weather recordings | 60 GiB |

The total covers the wider research archive, including other files. The inventory measured storage. Coverage and data quality varied.

If I repeated the collection, I’d start by trying to reconstruct one decision with an hour of records. That would have caught missing fields before I accumulated months of files.
