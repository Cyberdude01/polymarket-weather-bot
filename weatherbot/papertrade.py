"""Paper trading (no real money) of three rules from the backtest, run every 30 minutes.

  NO-maker   18:00 local the day before: for each bracket whose NO price is 80-90c, post a paper
             NO buy 5c below it. Filled only if the NO price later trades below the order before
             10:00 local on the day. No fee (makers pay none).
  YES-maker  same timing: for each bracket whose YES price is 50-70c, post a paper YES buy 5c below it.
  YES-fav    08:00-10:00 local on the day: buy YES (taker) on brackets priced 90-95c, at price + 1c,
             plus the weather taker fee 0.01 x p x (1 - p) per share (feeSchedule rate 0.01, taker only).

Every order stakes STAKE dollars. Prices are Polymarket's data-api v2 price history (the same source as
the backtest). Those prices are midpoints, so a mid just past our limit may not be a real fill. The strict
score therefore counts a maker order only if the mid goes STRICT_EXTRA further past the limit before the
cancel time (about half the usual 4c book width). It only adds a second scoreboard: orders, fills and the
main score do not depend on it. State lives in data/paper/orders.json; the scoreboard in data/paper/summary.{json,md}.
"""
import datetime as dt, json, os, random, sys, time
from zoneinfo import ZoneInfo
import requests
from .polymarket import fetch_event, parse_bracket

DATA_API = "https://data-api.polymarket.com/v2/prices-history"
STATE, SUMMARY = "data/paper/orders.json", "data/paper/summary"
STAKE = 10.0
FEE_RATE = 0.01  # weather feeSchedule rate (taker only), checked on 8 open markets 28 Dec 2026
STRATEGIES = {
    "NO-maker":  {"side": "NO",  "lo": 0.80, "hi": 0.90, "offset": 0.05, "day": -1, "open": 18, "close": 20, "maker": True},
    "YES-maker": {"side": "YES", "lo": 0.50, "hi": 0.70, "offset": 0.05, "day": -1, "open": 18, "close": 20, "maker": True},
    "YES-fav":   {"side": "YES", "lo": 0.90, "hi": 0.95, "slip": 0.01, "day": 0, "open": 8, "close": 10, "maker": False},
}
START_TS = 1797267600  # 2026-12-14 17:00 UTC: paper trading began; no earlier entries
CANCEL_HOUR = 10  # maker orders are cancelled at 10:00 local on the market day
STRICT_EXTRA = 0.02  # strict score: the mid must pass the limit by this much more
PLACE_BUDGET_S = 10 * 60  # keep each run well inside the job time limit; later runs pick up the rest
S = requests.Session(); S.headers["User-Agent"] = "weatherbot-research/0.1"

def history(token, start, end=None):
    params = {"token_id": token, "start": int(start)}
    if end: params["end"] = int(end)
    for i in range(4):
        try:
            r = S.get(DATA_API, params=params, timeout=30)
        except requests.RequestException:
            time.sleep(2 * (i + 1)); continue
        if r.status_code in (429, 500, 502, 503): time.sleep(2 * (i + 1)); continue
        if r.status_code >= 400: return []
        return [(p["timestamp"], float(p["price"])) for p in r.json().get("data", [])]
    return []

def yes_now(token, now):
    h = history(token, now - 3 * 3600, now + 60)
    return h[-1][1] if h and now - h[-1][0] <= 3 * 3600 else None

def markets(ev, include_closed=False):
    out = []
    for m in ev.get("markets", []):
        label = m.get("groupItemTitle") or ""
        toks = m.get("clobTokenIds"); toks = json.loads(toks) if isinstance(toks, str) else toks
        if parse_bracket(label) and toks and (include_closed or not m.get("closed")): out.append((label, toks[0]))
    return out

def price_at(token, ts):
    """YES price at or before ts (at most 3 h old): what a live run at ts would have seen."""
    h = [x for x in history(token, ts - 3 * 3600, ts + 1) if x[0] <= ts]
    return h[-1][1] if h else None

def place(orders, evaluated, now):
    """Orders are placed as of each rule's entry time (18:00 or 08:00 local) using the price at that time.
    GitHub's scheduler often skips runs, so a run also places orders whose entry time passed in the last
    10 days (never before START_TS). The decision only uses the price at entry and fills only count price moves after entry, so a
    late run makes the same decision a run on time would have."""
    W = json.load(open("data/weather.json"))
    t0 = time.time()
    for city, w in sorted(W.items()):
        if time.time() - t0 > PLACE_BUDGET_S:
            print("placement time budget used; the next run continues", file=sys.stderr); return
        tz = ZoneInfo(w["tz"]); today = dt.datetime.fromtimestamp(now, tz).date()
        for name, s in STRATEGIES.items():
            for k in range(-11, 3):
                day = today + dt.timedelta(days=k)
                entry = dt.datetime.combine(day + dt.timedelta(days=s["day"]), dt.time(s["open"]), tz).timestamp()
                if not max(START_TS, now - 10 * 86400) <= entry <= now: continue
                key = f"{name}|{city}|{day.isoformat()}"
                if key in evaluated: continue
                try: ev = fetch_event(city, day)
                except Exception as e: print(f"!! {city} {day}: {e}", file=sys.stderr); continue
                if not ev: continue  # market not listed yet: try again next run
                for label, token in markets(ev, include_closed=True):
                    y = price_at(token, entry)
                    if y is None: continue
                    px = y if s["side"] == "YES" else 1 - y
                    if not s["lo"] <= px < s["hi"]: continue
                    o = {"strategy": name, "city": city, "date": day.isoformat(), "slug": ev["slug"], "bracket": label,
                         "token": token, "side": s["side"], "price_at_order": round(px, 4), "placed_ts": int(entry),
                         "placed_local": dt.datetime.fromtimestamp(entry, tz).strftime("%Y-%m-%d %H:%M"),
                         "recorded_ts": int(now), "stake": STAKE}
                    if s["maker"]:
                        o.update(limit=round(px - s["offset"], 4), status="open",
                                 cancel_ts=int(dt.datetime.combine(day, dt.time(CANCEL_HOUR), tz).timestamp()))
                    else:
                        cost = min(0.99, px + s["slip"])
                        o.update(limit=round(cost, 4), status="filled", fill_ts=int(entry),
                                 fee=round(STAKE / cost * FEE_RATE * cost * (1 - cost), 4), fee_rate=FEE_RATE)
                    orders.append(o)
                    print(f"placed {name} {city} {day} {label} @ {o['limit']}", file=sys.stderr)
                evaluated.add(key)
                time.sleep(0.2)

def refee(orders):
    """Charge taker orders at the current FEE_RATE. Orders placed before 28 Dec 2026 used 0.05, which
    was wrong for weather markets (their feeSchedule rate is 0.01); this rescores them the same way."""
    for o in orders:
        if o.get("strategy") != "YES-fav" or o.get("fee_rate") == FEE_RATE or "fee" not in o: continue
        c = o["limit"]
        o["fee"] = round(o["stake"] / c * FEE_RATE * c * (1 - c), 4); o["fee_rate"] = FEE_RATE
        if o["status"] == "settled":
            o["pnl"] = round((o["stake"] / c if o["won"] else 0) - o["stake"] - o["fee"], 4)

def check_fills(orders, now):
    for o in orders:
        if o["status"] != "open": continue
        end = min(now, o["cancel_ts"])
        for t, y in history(o["token"], o["placed_ts"] + 1, end + 1):
            px = y if o["side"] == "YES" else 1 - y
            if t > o["placed_ts"] and t <= o["cancel_ts"] and px < o["limit"]:
                o.update(status="filled", fill_ts=t, fee=0.0); break
        else:
            if now >= o["cancel_ts"]: o["status"] = "cancelled"

def check_strict(orders, now):
    """Set o["strict_fill"] on filled maker orders: True once the mid passes the limit by STRICT_EXTRA before
    the cancel time, False if it had not by then. Undecided orders (or ones with no price data) are retried."""
    for o in orders:
        if o["status"] not in ("filled", "settled") or "strict_fill" in o or "cancel_ts" not in o: continue
        h = [(t, y if o["side"] == "YES" else 1 - y)
             for t, y in history(o["token"], o["placed_ts"] + 1, min(now, o["cancel_ts"]) + 1)]
        if any(o["placed_ts"] < t <= o["cancel_ts"] and px < o["limit"] - STRICT_EXTRA for t, px in h):
            o["strict_fill"] = True
        elif h and now >= o["cancel_ts"]:
            o["strict_fill"] = False

def settle(orders):
    cache = {}
    for o in orders:
        if o["status"] != "filled": continue
        if o["slug"] not in cache:
            try:
                d = dt.date.fromisoformat(o["date"])
                cache[o["slug"]] = fetch_event(o["city"], d)
            except Exception: cache[o["slug"]] = None
        ev = cache[o["slug"]]
        if not ev: continue
        for m in ev.get("markets", []):
            if (m.get("groupItemTitle") or "") != o["bracket"] or not m.get("closed"): continue
            op = m.get("outcomePrices"); op = json.loads(op) if isinstance(op, str) else op
            if not op: continue
            yes_won = float(op[0]) >= 0.99
            if not yes_won and float(op[0]) > 0.01: continue  # not final yet
            won = yes_won if o["side"] == "YES" else not yes_won
            shares = o["stake"] / o["limit"]
            o.update(status="settled", won=won, pnl=round((shares if won else 0) - o["stake"] - o.get("fee", 0), 4))

def scoreboard(orders):
    out = {}
    for name in STRATEGIES:
        mine = [o for o in orders if o["strategy"] == name]
        done = sorted((o for o in mine if o["status"] == "settled"), key=lambda o: (o["date"], o.get("fill_ts", 0)))
        pnl = [o["pnl"] for o in done]
        cum, peak, mdd = 0.0, 0.0, 0.0
        for p in pnl:
            cum += p; peak = max(peak, cum); mdd = max(mdd, peak - cum)
        staked = sum(o["stake"] for o in done)
        byday = {}
        for o in done: byday[o["date"]] = byday.get(o["date"], 0) + o["pnl"]
        ci = None
        if len(byday) >= 5:  # 90% range of return per $ by resampling days
            days = list(byday); per = {d: (byday[d], sum(o["stake"] for o in done if o["date"] == d)) for d in days}
            bs = []
            for _ in range(2000):
                pick = random.choices(days, k=len(days))
                bs.append(sum(per[d][0] for d in pick) / sum(per[d][1] for d in pick))
            bs.sort(); ci = [round(100 * bs[100], 2), round(100 * bs[1900], 2)]
        out[name] = {"orders_posted": len(mine), "filled": sum(o["status"] in ("filled", "settled") for o in mine),
                     "awaiting_result": sum(o["status"] == "filled" for o in mine), "open": sum(o["status"] == "open" for o in mine),
                     "trades_settled": len(done), "wins": sum(o["won"] for o in done),
                     "win_rate_pct": round(100 * sum(o["won"] for o in done) / len(done), 1) if done else None,
                     "staked": round(staked, 2), "net_profit": round(sum(pnl), 2),
                     "return_per_dollar_pct": round(100 * sum(pnl) / staked, 2) if staked else None,
                     "return_90pct_range": ci, "max_drawdown": round(mdd, 2), "days": len(byday),
                     "fees": round(sum(o.get("fee", 0) for o in done), 2)}
    return out

def strict_scoreboard(orders):
    """The same scoreboard over orders that also pass the strict fill test (taker orders always count)."""
    board = scoreboard([o for o in orders if o.get("strict_fill", "cancel_ts" not in o)])
    for name, b in board.items():
        b["unchecked"] = sum(o["strategy"] == name and o["status"] == "settled" and "cancel_ts" in o
                             and "strict_fill" not in o for o in orders)
    return board

def write_summary(board, strict, now):
    rank = sorted(board, key=lambda k: -board[k]["net_profit"])
    lines = [f"# Paper trading scoreboard", "", f"Updated {dt.datetime.fromtimestamp(now, dt.timezone.utc):%Y-%m-%d %H:%M} UTC. "
             f"Stake ${STAKE:.0f} per order, no real money. Ranked by net profit after fees.", "",
             "| Rank | Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Awaiting result |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for i, k in enumerate(rank, 1):
        b = board[k]
        lines.append(f"| {i} | {k} | {b['trades_settled']} | {b['win_rate_pct'] if b['win_rate_pct'] is not None else '-'}% | "
                     f"${b['net_profit']:.2f} | {b['return_per_dollar_pct'] if b['return_per_dollar_pct'] is not None else '-'}% | "
                     f"{b['return_90pct_range'] or '-'} | ${b['max_drawdown']:.2f} | {b['awaiting_result']} |")
    lines += ["", "## Strict fills", "", f"The same trades, counting a maker order only if the mid price went more than "
              f"{100 * STRICT_EXTRA:.0f}c past its limit before the cancel time. YES-fav buys at the market, so it is unchanged.", "",
              "| Strategy | Settled trades | Win rate | Net profit | Return per $ | 90% range | Max drawdown | Not yet checked |",
              "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for k in rank:
        b = strict[k]
        lines.append(f"| {k} | {b['trades_settled']} | {b['win_rate_pct'] if b['win_rate_pct'] is not None else '-'}% | "
                     f"${b['net_profit']:.2f} | {b['return_per_dollar_pct'] if b['return_per_dollar_pct'] is not None else '-'}% | "
                     f"{b['return_90pct_range'] or '-'} | ${b['max_drawdown']:.2f} | {b['unchecked']} |")
    open(SUMMARY + ".md", "w").write("\n".join(lines) + "\n")
    out = {k: {**board[k], "strict": strict[k]} for k in board}
    json.dump({"updated": now, "stake": STAKE, "strategies": out, "rank": rank}, open(SUMMARY + ".json", "w"), indent=1)

def main():
    os.makedirs("data/paper", exist_ok=True)
    orders = json.load(open(STATE)) if os.path.exists(STATE) else []
    EV = "data/paper/evaluated.json"
    evaluated = set(json.load(open(EV))) if os.path.exists(EV) else set()
    # markets already handled by the earlier live-only placement
    evaluated |= {f"{o['strategy']}|{o['city']}|{o['date']}" for o in orders}
    now = time.time()
    place(orders, evaluated, now)
    # save new orders before marking their city-days done, so a later crash can't lose them
    json.dump(orders, open(STATE, "w"), indent=0)
    json.dump(sorted(evaluated), open(EV, "w"), indent=0)
    check_fills(orders, now)
    settle(orders)
    refee(orders)
    json.dump(orders, open(STATE, "w"), indent=0)  # keep the main results even if the strict check fails
    check_strict(orders, now)
    json.dump(orders, open(STATE, "w"), indent=0)
    board = scoreboard(orders)
    write_summary(board, strict_scoreboard(orders), now)
    print(open(SUMMARY + ".md").read())

if __name__ == "__main__":
    main()
