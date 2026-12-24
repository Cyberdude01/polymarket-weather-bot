"""Every fill (maker and taker side) in the resolved city-days of data/polymarket_resolved.json.

Uses Polymarket's public data-api v2 trades feed, per event. Writes one row per wallet per fill to
out/trades.parquet and one row per bracket to out/markets.parquet. The files are too big for git, so the
"Trader analysis" workflow keeps them as a build artifact. Used by weatherbot.traders.
"""
import json, os, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import requests
from .polymarket import GAMMA, get as pm_get, parse_bracket

API = "https://data-api.polymarket.com/v2/trades"
S = requests.Session()
S.headers["User-Agent"] = "weatherbot-research/0.1"
S.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=16))

def page(params):
    for i in range(8):
        try:
            r = S.get(API, params=params, timeout=60)
        except requests.RequestException:
            time.sleep(2 * (i + 1)); continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(float(r.headers.get("Retry-After") or 2 * (i + 1))); continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"no answer after retries: {params}")

def fills(event_id, taker_only):
    rows, cursor = [], None
    while True:
        params = {"event_id": event_id, "taker_only": str(taker_only).lower(), "limit": 1000}
        if cursor: params["cursor"] = cursor
        j = page(params)
        rows += j["data"]
        cursor = j["pagination"].get("next_cursor")
        if not cursor: return rows

def key(t):
    return t["transaction_hash"], t["proxy_wallet"], t["token_id"], t["side"], t["size"], t["price"]

def as_list(v):
    return json.loads(v) if isinstance(v, str) else v

def one(row):
    ev = pm_get(f"{GAMMA}/events", slug=row["slug"])[0]
    mk, tokens = [], {}
    for m in ev["markets"]:
        label = m.get("groupItemTitle") or m.get("question", "")
        toks, op = as_list(m.get("clobTokenIds")), as_list(m.get("outcomePrices"))
        if not parse_bracket(label) or not toks or not op: continue
        yes_won = float(op[0]) >= 0.99
        mk.append({"city": row["city"], "date": row["date"], "slug": row["slug"], "bracket": label, "yes_won": yes_won,
                   "condition": m["conditionId"], "yes_token": toks[0], "no_token": toks[1]})
        tokens[toks[0]] = (label, "YES", yes_won); tokens[toks[1]] = (label, "NO", not yes_won)
    everything = fills(ev["id"], False)
    taker = Counter(key(t) for t in fills(ev["id"], True))
    out = []
    for t in everything:
        if t["token_id"] not in tokens: continue
        label, outcome, won = tokens[t["token_id"]]
        k = key(t); is_taker = taker[k] > 0
        if is_taker: taker[k] -= 1
        out.append((row["city"], row["date"], label, outcome, won, t["proxy_wallet"], t.get("name") or t.get("pseudonym") or "",
                    t["side"], float(t["size"]), float(t["price"]), int(t["timestamp"]), is_taker, t["transaction_hash"]))
    return mk, out, sum(taker.values())

COLS = ["city", "date", "bracket", "outcome", "won", "wallet", "name", "side", "size", "price", "ts", "taker", "tx"]

def main(days=42, pm="data/polymarket_resolved.json"):
    rows = json.load(open(pm))["rows"]
    keep = set(sorted({r["date"] for r in rows})[-days:])
    rows = [r for r in rows if r["date"] in keep]
    print(f"{len(rows)} city-days, {min(keep)} to {max(keep)}", file=sys.stderr)
    probe = page({"event_id": pm_get(f"{GAMMA}/events", slug=rows[0]["slug"])[0]["id"], "limit": 2})
    print(json.dumps(probe)[:1500], file=sys.stderr)
    mk, tr, failed, unmatched = [], [], [], 0
    def safe(r):
        try: return one(r)
        except Exception as e: return e
    with ThreadPoolExecutor(8) as ex:
        for i, (r, res) in enumerate(zip(rows, ex.map(safe, rows))):
            if isinstance(res, Exception):
                failed.append(r["slug"]); print(f"!! {r['slug']}: {res}", file=sys.stderr); continue
            mk += res[0]; tr += res[1]; unmatched += res[2]
            if i % 100 == 0: print(f"{i}/{len(rows)} events, {len(tr)} fills", file=sys.stderr, flush=True)
    os.makedirs("out", exist_ok=True)
    df = pd.DataFrame(tr, columns=COLS)
    for c in ("city", "date", "bracket", "outcome", "wallet", "name", "side", "tx"): df[c] = df[c].astype("category")
    df.to_parquet("out/trades.parquet", compression="zstd")
    pd.DataFrame(mk).to_parquet("out/markets.parquet", compression="zstd")
    print(f"{len(df)} fills, {df.wallet.nunique()} wallets, {df.taker.mean():.1%} taker rows, "
          f"{unmatched} taker rows unmatched, failed events: {failed}", file=sys.stderr)
    if len(failed) > len(rows) // 50: sys.exit("too many failed events")

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 42)
