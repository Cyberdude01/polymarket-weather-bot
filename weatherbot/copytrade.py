"""Paper copy trader (no real money, no keys): follows the wallets in data/traders/leaders.json on weather markets.

Same rules as the copy test in weatherbot.traders: a leader's first bet on a bracket is copied with $10, DELAY seconds
later, from the taker buys that follow within an hour (asks someone really paid, up to their size). Prices outside
5-95c are skipped and it never pays more than 3c above the leader. Taker fee included, held to settlement.

GitHub's scheduler skips runs, so fills are rebuilt from timestamped public trades. A late run books the same copies a
run on time would have. State: data/copy/copies.json; scoreboard: data/copy/summary.md.
"""
import datetime as dt, json, os, re, sys, time
from .papertrade import FEE_RATE, STAKE
from .polymarket import GAMMA, get as pm_get, parse_bracket
from .trades import as_list, page

START_TS = 1798106400  # 2026-12-24 10:00 UTC: after the leaders were chosen, so nothing here was used to pick them
DELAY, WAIT, CHASE, LO, HI = 120, 3600, 0.03, 0.05, 0.95
LOOKBACK = 5 * 86400  # read this far before the last run, so a bet that adds to an older position is not seen as new
STATE, SUMMARY, LEADERS = "data/copy/copies.json", "data/copy/summary.md", "data/traders/leaders.json"
WEATHER = re.compile(r"^highest-temperature-in-")

def wallet_trades(wallet, start):
    """All fills of one wallet since `start`, oldest first."""
    rows, cursor = [], None
    while True:
        params = {"user": wallet, "taker_only": "false", "limit": 1000, "start": int(start)}
        if cursor: params["cursor"] = cursor
        j = page(params); rows += j["data"]; cursor = j["pagination"].get("next_cursor")
        if not cursor: return sorted(rows, key=lambda t: t["timestamp"])

def bracket_trades(condition, since, cache):
    """Taker fills of one bracket back to `since`, oldest first (the feed is newest first)."""
    if condition in cache and cache[condition][0] <= since: return cache[condition][1]
    rows, cursor = [], None
    while True:
        params = {"condition": condition, "taker_only": "true", "limit": 1000}
        if cursor: params["cursor"] = cursor
        j = page(params); rows += j["data"]; cursor = j["pagination"].get("next_cursor")
        if not cursor or (j["data"] and j["data"][-1]["timestamp"] < since): break
    rows.sort(key=lambda t: t["timestamp"]); cache[condition] = (since, rows)
    return rows

def first_bets(trades):
    """A wallet's first weather bet per bracket. Selling one side is the same bet as buying the other at 1 - price."""
    seen = {}
    for t in trades:
        if not WEATHER.match(t.get("event_slug") or "") or t["condition_id"] in seen: continue
        side = "YES" if (t["outcome_index"] == 0) == (t["side"] == "BUY") else "NO"
        seen[t["condition_id"]] = {"condition": t["condition_id"], "slug": t["event_slug"], "title": t["title"], "side": side,
                                   "leader_ts": t["timestamp"], "leader_price": round(t["price"] if t["side"] == "BUY" else 1 - t["price"], 4)}
    return list(seen.values())

def fill(o, trades):
    """Spend up to STAKE on the asks taken after the delay."""
    cap, usd, sh = min(HI, o["leader_price"] + CHASE), 0.0, 0.0
    want = 0 if o["side"] == "YES" else 1
    for t in trades:
        if t["timestamp"] < o["leader_ts"] + DELAY or t["proxy_wallet"] == o["wallet"]: continue
        if t["timestamp"] > o["leader_ts"] + DELAY + WAIT: break
        if t["side"] != "BUY" or t["outcome_index"] != want or not LO <= t["price"] <= cap: continue
        q = min(t["size"], (STAKE - usd) / t["price"]); sh += q; usd += q * t["price"]
        if STAKE - usd < 1e-6: break
    return usd, sh

def settle(copies):
    events = {}
    for o in copies:
        if o["status"] != "filled": continue
        if o["slug"] not in events:
            try: events[o["slug"]] = pm_get(f"{GAMMA}/events", slug=o["slug"])
            except Exception as e: print(f"!! {o['slug']}: {e}", file=sys.stderr); events[o["slug"]] = []
        for m in (events[o["slug"]] or [{}])[0].get("markets", []):
            if m.get("conditionId") != o["condition"] or not m.get("closed"): continue
            yes = float(as_list(m["outcomePrices"])[0])
            if 0.01 < yes < 0.99: continue  # not final yet
            o["won"] = (yes >= 0.99) == (o["side"] == "YES")
            p, worse = o["copy_price"], min(o["copy_price"] + 0.01, 0.99)
            net = lambda x: o["staked"] / x * (o["won"] - FEE_RATE * x * (1 - x)) - o["staked"]
            o.update(status="settled", pnl=round(net(p), 4), pnl_1c_worse=round(net(worse), 4))

def row(name, c):
    done = [o for o in c if o["status"] == "settled"]
    n, usd = len(done), sum(o["staked"] for o in done)
    if not n: return f"| {name} | {len(c)} | 0 | - | - | - | - | {sum(o['status'] == 'filled' for o in c)} |"
    pnl, worse = sum(o["pnl"] for o in done), sum(o["pnl_1c_worse"] for o in done)
    return (f"| {name} | {len(c)} | {n} | {100 * sum(o['won'] for o in done) / n:.1f}% | ${pnl:.2f} | {100 * pnl / usd:.1f}% | "
            f"{100 * worse / usd:.1f}% | {sum(o['status'] == 'filled' for o in c)} |")

def write_summary(copies, lead, now):
    head = ["| {} | Signals | Settled copies | Win rate | Net profit | Return per $ | Return if 1c worse | Awaiting result |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    out = ["# Paper copy trading", "", f"Updated {dt.datetime.fromtimestamp(now, dt.timezone.utc):%Y-%m-%d %H:%M} UTC. No real money. ${STAKE:.0f} per copy, "
           f"{DELAY} s after the leader, from {dt.datetime.fromtimestamp(START_TS, dt.timezone.utc):%Y-%m-%d %H:%M} UTC.", "", head[0].format("Group"), head[1]]
    for g, ws in lead["groups"].items(): out.append(row(g, [o for o in copies if o["wallet"] in ws]))
    out += ["", head[0].format("Leader"), head[1]]
    ws = {w for g in lead["groups"].values() for w in g}
    by = {w: [o for o in copies if o["wallet"] == w] for w in ws}
    for w in sorted(ws, key=lambda w: -sum(o.get("pnl", 0) for o in by[w])):
        out.append(row(f"{(lead['names'].get(w) or 'unnamed').replace('|', ' ')[:24]} ({w[:8]})", by[w]))
    open(SUMMARY, "w").write("\n".join(out) + "\n")

def main():
    os.makedirs("data/copy", exist_ok=True)
    lead = json.load(open(LEADERS)); now = time.time()
    state = json.load(open(STATE)) if os.path.exists(STATE) else {"read_to": {}, "copies": []}
    copies, cache = state["copies"], {}
    known = {(o["wallet"], o["condition"]) for o in copies}
    ready = now - DELAY - WAIT  # only book a copy once its fill window has fully passed
    for w in sorted({w for g in lead["groups"].values() for w in g}):
        since = state["read_to"].get(w, START_TS)
        try:
            for o in first_bets(wallet_trades(w, since - LOOKBACK)):
                if o["leader_ts"] < max(since, START_TS) or o["leader_ts"] > ready or (w, o["condition"]) in known: continue
                o["wallet"] = w; usd = sh = 0.0
                if LO <= o["leader_price"] <= HI: usd, sh = fill(o, bracket_trades(o["condition"], o["leader_ts"], cache))
                o.update(status="filled", staked=round(usd, 4), copy_price=round(usd / sh, 4)) if usd >= 1 else o.update(status="no fill")
                copies.append(o); known.add((w, o["condition"]))
            state["read_to"][w] = max(since, int(ready) + 1)
        except Exception as e: print(f"!! {w}: {e}", file=sys.stderr)  # retried from the same point next run
    settle(copies)
    json.dump(state, open(STATE, "w"), indent=0)
    write_summary(copies, lead, now)
    print(open(SUMMARY).read())

if __name__ == "__main__":
    main()
