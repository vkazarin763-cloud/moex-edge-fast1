"""Read-only multi-timeframe candle collection, isolated from frozen D1 research."""
from __future__ import annotations

import argparse
import json
import os
import time
from http.client import IncompleteRead, RemoteDisconnected
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from .finam_market_data import FinamAPIError, FinamMarketDataClient, create_access_token
from .moex_iss import fetch_candles, fetch_history_records

MOSCOW = ZoneInfo("Europe/Moscow")
# Finam's documented lookback limits are enforced by FinamMarketDataClient.
FINAM_FRAMES = {
    "M1": ("TIME_FRAME_M1", 7),
    "M5": ("TIME_FRAME_M5", 30),
    "M15": ("TIME_FRAME_M15", 30),
    "M30": ("TIME_FRAME_M30", 30),
    "H1": ("TIME_FRAME_H1", 30),
    "H2": ("TIME_FRAME_H2", 30),
    "H4": ("TIME_FRAME_H4", 30),
    "H8": ("TIME_FRAME_H8", 30),
}
# Native MOEX ISS candle intervals: 10m, weekly, monthly, quarterly.
MOEX_FRAMES = {"M10": 10, "W1": 7, "MN": 31, "QR": 4}
ALL_FRAMES = (*FINAM_FRAMES.keys(), *MOEX_FRAMES.keys(), "D1")


def _normalize_frames(frames):
    """Select supported feeds while preserving the stable default order."""
    if frames is None:
        return ALL_FRAMES
    if isinstance(frames, str):
        frames = frames.split(",")
    selected = {
        str(frame).strip().upper()
        for frame in frames
        if str(frame).strip()
    }
    if not selected:
        raise ValueError("At least one timeframe must be selected")
    unknown = sorted(selected - set(ALL_FRAMES))
    if unknown:
        raise ValueError(f"Unsupported timeframes: {', '.join(unknown)}")
    if "D1" not in selected:
        raise ValueError("D1 is required for the latest-signal scanner")
    return tuple(frame for frame in ALL_FRAMES if frame in selected)


DEFAULT_TICKERS = [
    "AFKS", "AFLT", "ALRS", "BSPB", "CBOM", "CHMF", "CNRU", "DOMRF",
    "ENPG", "FLOT", "GAZP", "GMKN", "HEAD", "IRAO", "LKOH", "MAGN",
    "MDMG", "MOEX", "MTSS", "NLMK", "NVTK", "OZON", "PHOR", "PLZL",
    "POSI", "RAGR", "RENI", "ROSN", "RTKM", "RUAL", "SBER", "SBERP",
    "SNGS", "SNGSP", "SVCB", "T", "TATN", "TATNP", "TRNFP", "UGLD",
    "VKCO", "VTBR", "X5", "YDEX",
]




class RefreshingFinamClient:
    """Refresh a short-lived Finam access token once after HTTP 401."""

    def __init__(self, api_token, source_app_id=None):
        self._api_token = api_token
        self._source_app_id = source_app_id
        self._client = FinamMarketDataClient.from_api_token(api_token, source_app_id)

    def fetch_bars(self, *args):
        refreshed = False
        for attempt in range(3):
            try:
                return self._client.fetch_bars(*args)
            except FinamAPIError as exc:
                if "HTTP 401" in str(exc) and not refreshed:
                    self._client = FinamMarketDataClient.from_api_token(
                        self._api_token, self._source_app_id
                    )
                    refreshed = True
                    continue
                raise
            except (IncompleteRead, RemoteDisconnected, ConnectionResetError, TimeoutError) as exc:
                # DOMRF H1 returned a truncated HTTP body. Retry only known
                # transient transport failures; never accept partial data.
                if attempt >= 2:
                    raise FinamAPIError(
                        f"Finam transient transport failure after 3 attempts: {type(exc).__name__}"
                    ) from None
                time.sleep(0.5 * (2 ** attempt))
        raise AssertionError("unreachable Finam retry state")


FINAM_FRAME_MINUTES = {
    "M1": 1, "M5": 5, "M15": 15, "M30": 30,
    "H1": 60, "H2": 120, "H4": 240, "H8": 480, "D1": 1440,
}


def _finam_bar_is_complete(timestamp, frame, now_utc):
    """Finam intraday timestamps mark bar starts; require the full interval to end."""
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        return False
    duration = timedelta(minutes=FINAM_FRAME_MINUTES[frame])
    return timestamp.astimezone(timezone.utc) + duration <= now_utc


def _moex_bar_is_complete(timestamp, frame, now_moscow):
    """MOEX ISS timestamps are exchange-local naive datetimes."""
    if timestamp.tzinfo is not None and timestamp.utcoffset() is not None:
        local_stamp = timestamp.astimezone(MOSCOW).replace(tzinfo=None)
    else:
        local_stamp = timestamp
    if frame == "M10":
        return local_stamp + timedelta(minutes=10) <= now_moscow
    start = local_stamp.date()
    if frame == "W1":
        period_end = start + timedelta(days=7)
    elif frame == "MN":
        year, month = start.year, start.month
        period_end = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
    else:  # QR
        month_index = start.month - 1 + 3
        year = start.year + month_index // 12
        month = month_index % 12 + 1
        period_end = date(year, month, 1)
    return period_end <= now_moscow.date()


def _serialize(rows, *, snapshot_field=False):
    result = []
    for row in rows:
        item = {
            "timestamp": row.timestamp.isoformat(),
            "open": float(row.open), "high": float(row.high),
            "low": float(row.low), "close": float(row.close),
            "volume": float(row.volume),
        }
        if snapshot_field:
            item["is_data_snapshot"] = row.is_data_snapshot
        result.append(item)
    return result


def collect_multi_timeframe(
    tickers, *, api_token, source_app_id=None, now=None,
    moex_fetcher=fetch_candles, moex_history_fetcher=fetch_history_records, finam_client=None,
    frames=None,
):
    """Collect each interval independently; never resample or merge providers."""
    requested_frames = _normalize_frames(frames)
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    current = current.astimezone(timezone.utc)
    local_today = current.astimezone(MOSCOW).date()
    client = finam_client or RefreshingFinamClient(api_token, source_app_id)
    now_moscow = current.astimezone(MOSCOW).replace(tzinfo=None)
    results = {}

    for raw_ticker in tickers:
        ticker = str(raw_ticker).strip().upper()
        if not ticker:
            continue
        symbol_result = {}
        # Finam intraday bars: preserve snapshot metadata and exclude only
        # explicitly marked snapshots from the completed-bar collection.
        for frame, (api_frame, lookback) in FINAM_FRAMES.items():
            if frame not in requested_frames:
                continue
            start = current - timedelta(days=lookback)
            try:
                raw = client.fetch_bars(f"{ticker}@MISX", api_frame, start, current)
                snapshot_eligible = [bar for bar in raw if bar.is_data_snapshot is not True]
                completed = [
                    bar for bar in snapshot_eligible
                    if _finam_bar_is_complete(bar.timestamp, frame, current)
                ]
                symbol_result[frame] = {
                    "source": "Finam",
                    "status": "OK" if completed else "NO_COMPLETED_BARS",
                    "lookback_calendar_days": lookback,
                    "raw_bars": len(raw),
                    "completed_bars": len(completed),
                    "snapshot_true_excluded": len(raw) - len(snapshot_eligible),
                    "incomplete_bars_excluded": len(snapshot_eligible) - len(completed),
                    "snapshot_unknown_retained": sum(
                        bar.is_data_snapshot is None for bar in completed
                    ),
                    "candles": _serialize(completed, snapshot_field=True),
                }
            except Exception as exc:
                symbol_result[frame] = {
                    "source": "Finam", "status": "ERROR",
                    "error": str(exc),
                }

        # MOEX ISS native intervals. Intraday M10 uses a recent window;
        # W1/MN/QR retain a longer context for trend analysis.
        for frame, interval in MOEX_FRAMES.items():
            if frame not in requested_frames:
                continue
            lookback = 30 if frame == "M10" else 365 * 5
            start_date = (local_today - timedelta(days=lookback)).isoformat()
            end_date = local_today.isoformat()
            try:
                rows = moex_fetcher(
                    ticker, start_date, end_date, interval=interval, board="TQBR"
                )
                completed = [
                    row for row in rows
                    if _moex_bar_is_complete(row.timestamp, frame, now_moscow)
                ]
                symbol_result[frame] = {
                    "source": "MOEX ISS",
                    "status": "OK" if completed else "NO_COMPLETED_BARS",
                    "lookback_calendar_days": lookback,
                    "raw_bars": len(rows), "completed_bars": len(completed),
                    "incomplete_bars_excluded": len(rows) - len(completed),
                    "candles": _serialize(completed),
                }
            except Exception as exc:
                symbol_result[frame] = {
                    "source": "MOEX ISS", "status": "ERROR",
                    "error": str(exc),
                }
        # D1 comes from the official per-security TQBR daily history endpoint,
        # not from resampling intraday candles or MOEX candle interval=24.
        # The latest-signal scanner needs a modest D1 warm-up, not the full
        # five-year frozen-research history. Keep this collector lightweight;
        # the frozen research dataset and its five-year history are untouched.
        d1_lookback = 365
        d1_start = (local_today - timedelta(days=d1_lookback)).isoformat()
        try:
            history_rows = moex_history_fetcher(
                ticker, d1_start, local_today.isoformat(), board="TQBR"
            )
            d1_candles = []
            excluded_zero_trade = 0
            excluded_incomplete = 0
            for row in history_rows:
                if row.num_trades == 0:
                    excluded_zero_trade += 1
                    continue
                values = (row.open, row.high, row.low, row.close, row.volume)
                if row.num_trades is None or any(value is None for value in values):
                    excluded_incomplete += 1
                    continue
                open_, high, low, close, volume = (float(value) for value in values)
                if (not all(__import__("math").isfinite(value) for value in (open_, high, low, close, volume))
                        or high < max(open_, close, low) or low > min(open_, close, high)
                        or volume < 0):
                    excluded_incomplete += 1
                    continue
                if row.trade_date >= local_today:
                    excluded_incomplete += 1
                    continue
                d1_candles.append({
                    "timestamp": f"{row.trade_date.isoformat()}T00:00:00",
                    "open": open_, "high": high, "low": low,
                    "close": close, "volume": volume,
                })
            symbol_result["D1"] = {
                "source": "MOEX ISS TQBR history",
                "status": "OK" if d1_candles else "NO_COMPLETED_BARS",
                "lookback_calendar_days": d1_lookback,
                "raw_bars": len(history_rows),
                "completed_bars": len(d1_candles),
                "zero_trade_rows_excluded": excluded_zero_trade,
                "incomplete_or_invalid_rows_excluded": excluded_incomplete,
                "candles": d1_candles,
            }
        except Exception as exc:
            # MOEX ISS remains the preferred independent D1 source. If it is
            # unavailable, use Finam's documented daily timeframe. Keep the
            # provider failure visible; fallback candles are never mislabeled.
            moex_error = f"{type(exc).__name__}: {exc}"
            try:
                # Finam daily candles are stamped at 00:00 UTC. A rolling
                # timestamp such as 06:37 UTC on the first requested day
                # wrongly excludes that day's candle; request from the UTC
                # calendar-day boundary instead.
                # Finam validates the exact UTC duration, not inclusive calendar labels.
                # Starting at midnight 364 days ago preserves up to 365 daily
                # date labels while keeping the requested interval <= 365 days.
                daily_start_date = current.date() - timedelta(days=364)
                daily_start = datetime(
                    daily_start_date.year, daily_start_date.month,
                    daily_start_date.day, tzinfo=timezone.utc,
                )
                raw_daily = client.fetch_bars(
                    f"{ticker}@MISX", "TIME_FRAME_D", daily_start, current
                )
                eligible_daily = [
                    bar for bar in raw_daily if bar.is_data_snapshot is not True
                ]
                completed_daily = [
                    bar for bar in eligible_daily
                    if _finam_bar_is_complete(bar.timestamp, "D1", current)
                ]
                symbol_result["D1"] = {
                    "source": "Finam daily fallback (MOEX ISS unavailable)",
                    "status": "OK" if completed_daily else "NO_COMPLETED_BARS",
                    "lookback_calendar_days": 365,
                    "raw_bars": len(raw_daily),
                    "completed_bars": len(completed_daily),
                    "snapshot_true_excluded": len(raw_daily) - len(eligible_daily),
                    "incomplete_bars_excluded": len(eligible_daily) - len(completed_daily),
                    "moex_iss_error": moex_error,
                    "candles": _serialize(completed_daily, snapshot_field=True),
                }
            except Exception as fallback_exc:
                symbol_result["D1"] = {
                    "source": "MOEX ISS TQBR history; Finam daily fallback",
                    "status": "ERROR",
                    "error": f"MOEX ISS: {moex_error}; Finam D1: {type(fallback_exc).__name__}: {fallback_exc}",
                    "moex_iss_error": moex_error,
                }
        results[ticker] = symbol_result

    summary = {}
    for frame in requested_frames:
        items = [value[frame] for value in results.values()]
        summary[frame] = {
            "source": items[0]["source"] if items else (
                "Finam" if frame in FINAM_FRAMES else ("MOEX ISS TQBR history" if frame == "D1" else "MOEX ISS")
            ),
            "symbols": len(items),
            "ok": sum(item["status"] == "OK" for item in items),
            "no_completed_bars": sum(item["status"] == "NO_COMPLETED_BARS" for item in items),
            "errors": sum(item["status"] == "ERROR" for item in items),
            "total_completed_bars": sum(item.get("completed_bars", 0) for item in items),
        }
    return {
        "generated_at_utc": current.isoformat(),
        "timezone": "Europe/Moscow",
        "universe": list(results),
        "requested_frames": list(requested_frames),
        "timeframes": summary,
        "results": results,
        "methodology": {
            "source_policy": "Finam intraday and native MOEX ISS candle feeds remain separate. D1 is sourced independently from official per-security TQBR history records, not resampled from intraday candles.",
            "completion_policy": "Finam bars explicitly marked is_data_snapshot=true are excluded; unknown flags are retained and counted. All Finam intraday bars are also required to have reached timestamp plus interval duration. MOEX M10 bars are included only after their 10-minute interval has ended; W1/MN/QR bars are included only after the corresponding calendar period has ended. D1 includes only prior-date TQBR history rows with positive trade count and complete valid OHLCV; zero-trade, incomplete, invalid, and current-date rows are excluded and counted.",
            "aggregation_policy": "No resampling, filling, interpolation, provider merging, or strategy use.",
            "research_isolation": "This artifact does not modify the frozen D1 research dataset, candidate cohort, holdout, or trading configuration.",
        },
        "safety": "Read-only public market-data requests only; no account, order, position, or execution endpoints.",
    }


def main():
    parser = argparse.ArgumentParser(description="Read-only multi-timeframe MOEX/Finam candle collection")
    parser.add_argument("--tickers", default=",".join(DEFAULT_TICKERS))
    parser.add_argument("--output", default="moex_edge_multi_timeframe_candles.json")
    parser.add_argument("--frames", default=None,
                        help="Comma-separated timeframes; defaults to all supported frames. D1 is required.")
    args = parser.parse_args()
    token = os.environ.get("FINAM_API_TOKEN", "").strip()
    if not token:
        parser.error("FINAM_API_TOKEN must be supplied through the environment")
    source_app_id = os.environ.get("FINAM_SOURCE_APP_ID", "").strip() or None
    tickers = [item.strip().upper() for item in args.tickers.split(",") if item.strip()]
    frames = [item.strip().upper() for item in args.frames.split(",") if item.strip()] if args.frames else None
    report = collect_multi_timeframe(
        tickers, api_token=token, source_app_id=source_app_id, frames=frames
    )
    Path(args.output).write_text(
        json.dumps(report, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print("Multi-timeframe collection complete:")
    for frame, values in report["timeframes"].items():
        print(
            f"{frame} ({values['source']}): {values['ok']}/{values['symbols']} symbols, "
            f"{values['total_completed_bars']} completed bars, "
            f"{values['errors']} errors"
        )
    return 0 if any(value["ok"] for value in report["timeframes"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
