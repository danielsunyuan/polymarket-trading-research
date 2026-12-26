# Polymarket Trading Research

I built collectors for a question I ran into while studying London weather markets. If I replayed a decision, could I reconstruct the forecast, the contract and the prices available at the time?

This is a selection of the Python code I used for Entropy Labs. The collection functions and tests are extracted from the project. Imports have been narrowed so the examples run offline.

## Start with the order book

[Order book code](collectors/l2_depth.py) · [Tests](tests/test_l2_depth.py)

A last trade gives me one price. For a replay I also want to know how much was available on either side of the market. The snapshot function computes the midpoint, spread and depth across a chosen number of levels. The tests include an empty book and a limit on the number of levels. A snapshot alone can’t establish whether an order would have filled.

## Weather markets

| Code | What it handles | Tests |
| --- | --- | --- |
| [Market stream](collectors/universe_stream.py) | Extracts the target date and temperature threshold from London contracts and parses book levels. | [Contract examples](tests/test_universe_stream.py) |
| [Forecasts](collectors/ensemble_forecast.py) | Parses daily ensemble forecasts for a target date and writes JSONL records. | [Missing dates, empty responses and file output](tests/test_ensemble_forecast.py) |
| [Price history](collectors/london_history.py) | Batches outcome tokens and checks the timestamps and coverage of historical prices. | [Batch limits and incomplete histories](tests/test_london_history.py) |

One distinction matters during a backfill. A market can have no recorded trades at all. A response that contains prices for some expected outcomes but omits others needs a separate check. The history tests cover both cases.

## Run the tests

Use Python 3.11 or newer with pytest installed. Run this command at the repository root.

```sh
python -m pytest -q
```

The 18 tests use local fixtures and temporary files. They need no account, API key or running collector.

## Research context

I ran OGMA on AWS in Ireland and copied the recordings to local storage. The wider research archive held 2.15 TB across 54,493 readable files on 9 December 2026. That inventory included weather recordings and other research files. Coverage and quality varied.

In separate experiments I used [NautilusTrader](https://github.com/nautechsystems/nautilus_trader) to test simulated order handling. The tests here cover the collector code. They don’t exercise the backtester or establish trading performance.
