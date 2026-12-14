"""Historical Polymarket prices for every resolved city-day in data/polymarket_resolved.json.

For each event: YES-token price history of every bracket, from two days before the day to noon UTC the
day after (data-api v2 prices-history, CLOB prices-history as fallback). Written to data/prices.json.gz.
Used by weatherbot.backtest; no lookahead is possible from here because every point carries its time.
"""
import datetime as dt, gzip, json, sys, time
from concurrent.futures import ThreadPoolExecutor
import requests
from .polymarket import GAMMA, get as pm_get, parse_bracket

CLOB = "https://clob.polymarket.com"
S = requests.Session()
S.headers["User-Agent"] = "weatherbot-research/0.1"
FIDELITY = 30

def post(url, body):
    for i in range(5):
        try:
            r = S.post(url, json=body, timeout=60)
        except requests.RequestException:
            time.sleep(3 * (i + 1)); continue
        if r.status_code in (429, 500, 502, 503):
            time.sleep(3 * (i + 1)); continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"failed after retries: {url}")

def history_single(token, start, end):
    for i in range(4):
        r = S.get(f"{CLOB}/prices-history", params={"market": token, "startTs": start, "endTs": end,
                                                    "fidelity": FIDELITY}, timeout=60)
        if r.status_code in (429, 500, 502, 503): time.sleep(3 * (i + 1)); continue
        if len(_logged) < 6:
            _logged.append(1); print(f"clob {r.status_code}: {r.text[:300]}", file=sys.stderr)
        if r.status_code >= 400: return []
        return r.json().get("history", [])
    return []

DATA_API = "https://data-api.polymarket.com/v2/prices-history"
_logged = []

def history_v2(token, start, end):
    """data-api v2: let the server pick the bucket (an explicit one can come back empty for old markets)."""
    pts, cursor = [], None
    for _ in range(10):
        params = {"token_id": token, "start": start, "end": end}
        if cursor: params["cursor"] = cursor
        for i in range(5):
            r = S.get(DATA_API, params=params, timeout=60)
            if r.status_code in (429, 500, 502, 503):
                time.sleep(float(r.headers.get("Retry-After") or 3 * (i + 1))); continue
            break
        if len(_logged) < 3:
            _logged.append(1); print(f"v2 {r.status_code}: {r.text[:300]}", file=sys.stderr)
        if r.status_code >= 400: return pts
        j = r.json()
        pts += [{"t": p["timestamp"], "p": p["price"]} for p in j.get("data", [])]
        cursor = (j.get("pagination") or {}).get("next_cursor")
        if not cursor: break
    return pts

def histories(tokens, start, end):
    out = {}
    for t in tokens:
        h = history_v2(t, start, end)
        if not h: h = history_single(t, start, end)
        out[t] = h
    return out

def one(row):
    try:
        ev = pm_get(f"{GAMMA}/events", slug=row["slug"])
        if not ev: return row["slug"], None
        ev = ev[0]
        d = dt.date.fromisoformat(row["date"])
        start = int(dt.datetime.combine(d - dt.timedelta(days=2), dt.time(), dt.timezone.utc).timestamp())
        end = int(dt.datetime.combine(d + dt.timedelta(days=1), dt.time(12), dt.timezone.utc).timestamp())
        mk = []
        for m in ev.get("markets", []):
            label = m.get("groupItemTitle") or m.get("question", "")
            b = parse_bracket(label)
            toks = m.get("clobTokenIds")
            toks = json.loads(toks) if isinstance(toks, str) else toks
            if not b or not toks: continue
            op = m.get("outcomePrices"); op = json.loads(op) if isinstance(op, str) else op
            mk.append({"label": label, "lo": b[0], "hi": b[1], "token": toks[0],
                       "won": bool(op and float(op[0]) >= 0.99), "volume": m.get("volumeNum")})
        h = {}
        toks = [m["token"] for m in mk]
        h = histories(toks, start, end)
        for m in mk:
            m["h"] = sorted([int(p["t"]), round(float(p["p"]), 4)] for p in h.get(m["token"], []))
        return row["slug"], {"city": row["city"], "date": row["date"], "unit": row["unit"],
                             "created": ev.get("createdDate") or ev.get("creationDate") or ev.get("startDate"),
                             "markets": mk}
    except Exception as e:
        print(f"!! {row['slug']}: {e}", file=sys.stderr)
        return row["slug"], None

def main(pm="data/polymarket_resolved.json", out="data/prices.json.gz"):
    rows = json.load(open(pm))["rows"]
    probe = [one(r)[1] for r in rows[-5:]]  # fail fast when no price source answers
    if not any(m["h"] for v in probe if v for m in v["markets"]):
        sys.exit("probe: no price history for the 5 newest events")
    res, empty = {}, 0
    with ThreadPoolExecutor(6) as ex:
        for i, (slug, v) in enumerate(ex.map(one, rows)):
            if v is None: continue
            res[slug] = v
            if not any(m["h"] for m in v["markets"]): empty += 1
            if i % 200 == 0: print(f"{i}/{len(rows)}", file=sys.stderr)
    with gzip.open(out, "wt") as f:
        json.dump({"generated": dt.datetime.now(dt.timezone.utc).isoformat(), "fidelity_min": FIDELITY,
                   "events": res}, f, separators=(",", ":"))
    print(f"{len(res)} events, {empty} with no price history", file=sys.stderr)
    if len(res) - empty < len(rows) // 4:
        sys.exit("too few events with price history")

if __name__ == "__main__":
    main()
