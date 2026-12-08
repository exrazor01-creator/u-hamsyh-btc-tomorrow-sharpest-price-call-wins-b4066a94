"""BTC Tomorrow: Sharpest Price Call Wins.

Writes tomorrow's BTC call (one sentence: direction, target, key catalyst,
exact invalidation level) to /output/entry.txt.

Self-contained by design: the competition rules forbid an entry from reading
anything from the network at run time, so the market snapshot below is the
data this program ships with -- captured from public sources on 2026-12-08
~19:45 WIB (CoinGecko + crypto press) -- and the call is derived from it
deterministically. No network access, no imports beyond the standard library.
"""

import os

# Market snapshot, captured 2026-12-08 ~19:45 WIB (12:45 UTC) from public
# sources (CoinGecko simple price + market chart; BitKan Daily, Blockhead,
# CryptoTimes, BBN Times, all 2026-12-08).
SNAPSHOT = {
    "as_of": "2026-12-08T12:45:00Z",
    "price_usd": 47750,          # CoinGecko BTC/USD at capture
    "change_24h_pct": 1.74,      # CoinGecko 24h change
    "low_24h_usd": 46066,        # 24h range low (CoinGecko / press)
    "high_24h_usd": 48720,       # 24h range high (intraday peak 48,764)
    "monday_close_usd": 48094,   # Monday 7 Dec close (CoinGlass)
    "saturday_low_usd": 40864,   # Saturday 5 Dec capitulation low
    "rebound_from_low_pct": 18.0,
    # Tomorrow's catalyst: the Federal Reserve rate decision, Wed 9 Dec.
    # A 25bp hike is ~95% priced in (CME FedWatch); what moves BTC is the
    # 2027 outlook / dot plot and Powell's tone, not the hike itself.
    "catalyst": "the Federal Reserve decision tomorrow (9 Dec): a 25bp hike "
                "is ~95% priced in, so the 2027 outlook decides the move",
    "catalyst_short": "the Fed decision tomorrow",
}


def round_to(value, step):
    return int(round(value / step) * step)


def build_call(snap):
    """Derive a committed one-sentence call from the snapshot.

    Direction: long. BTC has rebounded ~18% off the $40,864 capitulation
    low, holds above its 24h range midpoint, and the quantum-fear trigger
    has faded (Anthropic/OpenAI: no immediate threat; BlackRock, Fidelity,
    Coinbase and Strategy now back post-quantum signature research). The
    fully-priced Fed hike removes the binary risk; a neutral-to-dovish 2027
    outlook extends the rebound toward the next round level above the 24h
    high. Target = 24h high + ~30% of the 24h range, rounded to $500.
    Invalidation = 24h low rounded down to the nearest $1,000: a daily
    close under it breaks the rebound structure.
    """
    low = snap["low_24h_usd"]
    high = snap["high_24h_usd"]
    rng = high - low
    target = round_to(high + 0.30 * rng, 500)
    invalidation = (low // 1000) * 1000
    price = snap["price_usd"]
    call = (
        f"Tomorrow BTC pushes to ${target:,} from ${price:,} as {snap['catalyst']}, "
        f"extending the rebound off the ${snap['saturday_low_usd']:,} capitulation low; "
        f"the call is dead on a daily close below ${invalidation:,}."
    )
    return call


def main():
    call = build_call(SNAPSHOT)
    assert 1 <= len(call) <= 400, f"call length {len(call)} outside 1-400"
    assert call.count(".") <= 2, "call must be one or two sentences"
    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(call)
    except OSError:
        path = "entry.txt"
        with open(path, "w", encoding="utf-8") as f:
            f.write(call)
    print(call)
    print(f"({len(call)} chars -> {path})")


if __name__ == "__main__":
    main()
