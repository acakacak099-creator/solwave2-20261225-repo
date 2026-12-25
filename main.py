"""Lantern Rotation: cross-sectional momentum on hourly Solana bars.

Every six bars, rank the universe by volatility-penalised momentum over the
last 18 hourly closes and hold the top three names with positive momentum
at roughly a quarter of equity each (the per-symbol cap). Cash is the
default when nothing is trending up, which is how the bot aims to beat a
buy-and-hold baseline in a falling window while still riding a rising one.
Loose disaster stops (entry -8%, peak -8%) cut a position that collapses
between rebalances. Deterministic: no clock, no randomness, no network.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

LOOKBACK = 18          # hourly closes in the momentum window
MIN_HISTORY = 6        # start trading once this many closes exist
REBALANCE_EVERY = 6    # bars between rotations
TOP_N = 3
TARGET_BPS = 2400      # per-name target weight, under the 2500 cap
VOL_PENALTY = 0.5
STOP_LOSS = 0.08
TRAIL = 0.08
SLIPPAGE_BPS = 300

history = {}   # symbol -> list of closes (floats, scale-free ratios only)
peaks = {}     # symbol -> highest close since entry
pending_buy = False


def score(closes):
    window = closes[-LOOKBACK:]
    if len(window) < MIN_HISTORY or window[0] <= 0:
        return None
    momentum = window[-1] / window[0] - 1.0
    rets = [math.log(window[i] / window[i - 1]) for i in range(1, len(window))]
    vol = math.sqrt(sum(r * r for r in rets) / len(rets))
    return momentum - VOL_PENALTY * vol * math.sqrt(len(window)), momentum


def on_batch(state, batch):
    global pending_buy
    for bar in batch["bars"]:
        history.setdefault(bar["symbol"], []).append(float(bar["c"]))
    if state.warming_up:
        return []

    orders = []
    # Disaster stops first, checked every bar.
    stopped = set()
    for symbol, holding in list(state.positions.items()):
        closes = history.get(symbol) or []
        if not closes or holding.qty <= 0:
            continue
        peaks[symbol] = max(peaks.get(symbol, closes[-1]), closes[-1])
        value = state.value(symbol, holding.qty)
        if value <= 0:
            continue
        if value < holding.cost * (1 - STOP_LOSS) or closes[-1] < peaks[symbol] * (1 - TRAIL):
            orders.append({"side": "sell", "symbol": symbol, "qty": holding.qty,
                           "max_slippage_bps": SLIPPAGE_BPS})
            stopped.add(symbol)
            peaks.pop(symbol, None)
    if orders:
        pending_buy = True
        return orders

    seq = state.seq - state.warmup_bars
    if seq % REBALANCE_EVERY != 0 and not pending_buy:
        return []
    pending_buy = False

    ranked = []
    for symbol in state.symbols:
        result = score(history.get(symbol) or [])
        if result is not None:
            ranked.append((result[0], result[1], symbol))
    ranked.sort(reverse=True)
    want = {symbol for sc, mom, symbol in ranked[:TOP_N] if mom > 0 and sc > 0}

    # Sell names that fell out of the top set.
    for symbol, holding in list(state.positions.items()):
        if symbol not in want and holding.qty > 0:
            orders.append({"side": "sell", "symbol": symbol, "qty": holding.qty,
                           "max_slippage_bps": SLIPPAGE_BPS})
            peaks.pop(symbol, None)

    # Buy / top up wanted names toward the target weight with cash on hand
    # (same-reply sell proceeds cannot fund buys, so a rotation may finish
    # next bar via pending_buy).
    cash = state.cash
    target = state.equity * TARGET_BPS // 10000
    for symbol in sorted(want):
        holding = state.positions.get(symbol)
        held_value = state.value(symbol, holding.qty) if holding else 0
        room = min(target - held_value, state.weight_room(symbol), cash)
        if room >= state.equity // 200 and room > 0:  # at least 0.5% of equity
            orders.append({"side": "buy", "symbol": symbol,
                           "notional_quote_units": int(room),
                           "max_slippage_bps": SLIPPAGE_BPS})
            cash -= room
            closes = history.get(symbol) or []
            if closes:
                peaks[symbol] = max(peaks.get(symbol, closes[-1]), closes[-1])
        elif held_value < target // 2:
            pending_buy = True
    return orders[:16]


if __name__ == "__main__":
    makefun_bars.run(on_batch)
