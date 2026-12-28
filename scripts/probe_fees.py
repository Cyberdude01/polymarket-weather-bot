"""Print fee fields for a few open weather markets (diagnostic)."""
import datetime as dt, json, requests
from weatherbot.polymarket import fetch_event
S = requests.Session()
day = dt.date.today() + dt.timedelta(days=1)
for city in ["Panama City", "NYC", "London", "Seoul", "Dallas", "Paris", "Tokyo", "Miami"]:
    ev = fetch_event(city, day)
    if not ev: print(city, "no event"); continue
    m = ev["markets"][len(ev["markets"]) // 2]
    fee_keys = {k: v for k, v in m.items() if "fee" in k.lower() or "maker" in k.lower() or "taker" in k.lower()}
    ev_keys = {k: v for k, v in ev.items() if "fee" in k.lower()}
    tok = json.loads(m["clobTokenIds"])[0]
    out = {}
    for url in ("https://clob.polymarket.com/fee-rate", "https://clob.polymarket.com/markets/" + m.get("conditionId", "")):
        try:
            r = S.get(url, params={"token_id": tok} if url.endswith("fee-rate") else None, timeout=30)
            j = r.json() if r.ok else r.text[:200]
            if isinstance(j, dict) and "tokens" in j: j = {k: v for k, v in j.items() if "fee" in k.lower() or k in ("maker_base_fee", "taker_base_fee")}
            out[url.split("/")[-1][:12]] = j
        except Exception as e:
            out[url] = str(e)
    print(city, day, m.get("groupItemTitle"), "gamma:", fee_keys, ev_keys, "clob:", out)
