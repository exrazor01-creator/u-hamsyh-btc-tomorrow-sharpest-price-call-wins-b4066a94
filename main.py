#!/usr/bin/env python3
"""One-sentence BTC call for tomorrow (9 Dec 2026).

This script turns a frozen market read into a single committed call --
direction, target, catalyst, invalidation -- and drops it into
``/output/entry.txt`` (``./entry.txt`` when ``/output`` is unavailable).

Why the numbers are baked in: the contest forbids the entry from touching
the network while it runs, so the read below is a snapshot taken from
public market data on 2026-12-08 around 19:45 WIB (CoinGecko spot price
and 24h range, plus that day's crypto press). Nothing here is fetched,
nothing is random; the same input always yields the same sentence.

The read, in plain terms: BTC sits near $47,750, up about 1.7% on the
day, inside a $46,066-$48,720 band, and roughly 18% above the $40,864
Saturday washout low. Tomorrow brings the Federal Reserve decision
(9 Dec). A 25bp hike is about 95% priced in, so the hike itself is not
the trade -- the 2027 outlook is. With the binary risk already in the
price, a neutral-to-dovish outlook lets the rebound run toward the next
round number above the day's high, while a daily close back under the
band's low kills the setup outright.

Standard library only. No sockets, no subprocesses, no file reads
beyond what this file itself contains.
"""

import os
import re

# Frozen market read, 2026-12-08 ~19:45 WIB (12:45 UTC).
# Sources: CoinGecko (spot + 24h range), CoinGlass (Monday close),
# BitKan Daily / Blockhead / CryptoTimes / BBN Times (9 Dec Fed context).
MARKET_READ = (
    ("captured_at", "2026-12-08T12:45:00Z"),
    ("spot", 47750),            # BTC/USD at capture
    ("day_change_pct", 1.74),
    ("band_low", 46066),        # low of the last 24h
    ("band_high", 48720),       # high of the last 24h (peak printed 48,764)
    ("monday_close", 48094),    # Monday 7 Dec close
    ("washout_low", 40864),     # Saturday 5 Dec capitulation low
    ("rebound_pct", 18.0),      # recovery from the washout low
    ("event", "the Federal Reserve decision tomorrow (9 Dec)"),
    ("event_pricing", "a 25bp hike is ~95% priced in"),
    ("event_driver", "the 2027 outlook decides the move"),
)


def read_field(table, name):
    """Pull one named value out of the frozen market read."""
    for key, value in table:
        if key == name:
            return value
    raise KeyError(f"missing market field: {name}")


def snap_to_grid(value, grid):
    """Round a price to the nearest multiple of ``grid``."""
    return int(round(value / grid) * grid)


def price_target(table):
    """Upside objective: band high plus ~30% of the band's width.

    The band is $2,654 wide, so the extension lands just above $49,500;
    snapping to the nearest $500 gives a clean, checkable target.
    """
    high = read_field(table, "band_high")
    low = read_field(table, "band_low")
    return snap_to_grid(high + 0.30 * (high - low), 500)


def kill_level(table):
    """Invalidation: the band low, floored to the nearest $1,000."""
    return (read_field(table, "band_low") // 1000) * 1000


def compose_call(table):
    """Assemble the single-sentence call from the market read."""
    spot = read_field(table, "spot")
    target = price_target(table)
    floor = kill_level(table)
    low = read_field(table, "washout_low")
    catalyst = (
        f"{read_field(table, 'event')}: "
        f"{read_field(table, 'event_pricing')}, "
        f"so {read_field(table, 'event_driver')}"
    )
    head = f"Tomorrow BTC pushes to ${target:,} from ${spot:,} as {catalyst}, "
    tail = (
        f"extending the rebound off the ${low:,} capitulation low; "
        f"the call is dead on a daily close below ${floor:,}."
    )
    return head + tail


def check_call(text):
    """Gate the call the way the scorer will: one line, 1-400 chars,
    no links, no wallet-looking strings, exactly one sentence."""
    problems = []
    if not 1 <= len(text) <= 400:
        problems.append(f"length {len(text)} outside 1-400")
    if "\n" in text or "\r" in text:
        problems.append("call must be a single line")
    if text != text.strip() or not text.strip():
        problems.append("call must not be blank or padded")
    if "://" in text or "http" in text.lower():
        problems.append("call must not contain a link")
    if "BTC" not in text or "Tomorrow" not in text:
        problems.append("call must name BTC and tomorrow")
    if re.search(r"0x[0-9a-fA-F]{8,}|[13][a-km-zA-HJ-NP-Z1-9]{25,}", text):
        problems.append("call must not contain a wallet address")
    if text.count(".") != 1 or not text.endswith("."):
        problems.append("call must be exactly one sentence")
    if problems:
        raise ValueError("invalid call: " + "; ".join(problems))
    return text


def emit(text):
    """Write the call to /output/entry.txt, falling back to ./entry.txt."""
    for directory in ("/output", "."):
        try:
            os.makedirs(directory, exist_ok=True)
            path = os.path.join(directory, "entry.txt")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
            return path
        except OSError:
            continue
    raise OSError("could not write entry.txt anywhere")


def run():
    call = check_call(compose_call(MARKET_READ))
    destination = emit(call)
    print(call)
    print(f"({len(call)} chars -> {destination})")


if __name__ == "__main__":
    run()
