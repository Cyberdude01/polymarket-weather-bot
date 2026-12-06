"""Pull resolved Polymarket 'Highest temperature in <city> on <date>' markets."""
import datetime as dt, json, re, sys, time, unicodedata
import requests

GAMMA = "https://gamma-api.polymarket.com"
S = requests.Session()
S.headers["User-Agent"] = "weatherbot-research/0.1"

def get(url, **params):
    for i in range(4):
        r = S.get(url, params=params, timeout=30)
        if r.status_code == 429:
            time.sleep(2 * (i + 1)); continue
        r.raise_for_status()
        return r.json()
    r.raise_for_status()

def slugify(city):
    c = unicodedata.normalize("NFKD", city).encode("ascii", "ignore").decode().lower()
    c = re.sub(r"\(.*?\)", "", c).strip()
    return re.sub(r"[^a-z0-9]+", "-", c).strip("-")

KNOWN_CITIES = ["Paris", "Lucknow", "Wellington", "Munich", "Seoul", "Busan", "Moscow", "Buenos Aires",
    "Warsaw", "Madrid", "Milan", "Tokyo", "NYC", "Los Angeles", "Amsterdam", "Qingdao", "London", "Helsinki",
    "Hong Kong", "Tel Aviv", "Beijing", "Atlanta", "Chicago", "Austin", "Taipei", "Dallas", "Shenzhen",
    "Chengdu", "Miami", "Houston", "Ankara", "Mexico City", "Shanghai", "Singapore", "Istanbul",
    "San Francisco", "Wuhan", "Manila", "Guangzhou", "Sao Paulo", "Toronto", "Chongqing", "Kuala Lumpur",
    "Karachi", "Jeddah", "Cape Town", "Seattle", "Denver", "Panama City"]

def discover_cities():
    """Cities with a daily highest-temperature market: open events scan plus the known list (Dec 2026)."""
    found = {}
    for c in KNOWN_CITIES: found[slugify(c)] = c
    offset = 0
    for _ in range(60):
        try:
            evs = get(f"{GAMMA}/events", closed="false", limit=100, offset=offset)
        except Exception as e:
            print(f"discovery stopped: {e}", file=sys.stderr); break
        if not evs: break
        for e in evs:
            m = re.match(r"Highest temperature in (.+?) on ", e.get("title", ""))
            if m: found.setdefault(slugify(m.group(1)), m.group(1))
        offset += len(evs)
    return sorted(found.values())

BRACKET = re.compile(r"(-?\d+(?:\.\d+)?)\s*(?:-|to)\s*(-?\d+(?:\.\d+)?)\s*°?\s*([FC])|(-?\d+(?:\.\d+)?)\s*°?\s*([FC])(?:\s*or\s*(below|higher|lower|above))?", re.I)

def parse_bracket(label):
    """'58-59°F' -> (58,59,'F'); '47°F or below' -> (None,47,'F'); '13°C' -> (13,13,'C')."""
    m = BRACKET.search(label.replace("–", "-"))
    if not m: return None
    if m.group(1):
        return float(m.group(1)), float(m.group(2)), m.group(3).upper()
    v, unit, tail = float(m.group(4)), m.group(5).upper(), (m.group(6) or "").lower()
    if tail in ("below", "lower"): return None, v, unit
    if tail in ("higher", "above"): return v, None, unit
    return v, v, unit

STATION = re.compile(r"\(([A-Z0-9]{4})\)|/([A-Z]{4})(?:[/?\s\"]|$)")

def fetch_event(city, day):
    month = day.strftime("%B").lower()
    base = f"highest-temperature-in-{slugify(city)}-on-{month}-{day.day}"
    for slug in (f"{base}-{day.year}", base):
        evs = get(f"{GAMMA}/events", slug=slug)
        if evs: return evs[0]
    return None

def resolved_row(city, day, ev):
    desc = ev.get("description") or ""
    sm = STATION.search(desc) or STATION.search(ev.get("resolutionSource") or "")
    station = (sm.group(1) or sm.group(2)) if sm else None
    brackets, winner = [], None
    for mk in ev.get("markets", []):
        label = mk.get("groupItemTitle") or mk.get("question", "")
        prices = mk.get("outcomePrices")
        prices = json.loads(prices) if isinstance(prices, str) else prices
        b = parse_bracket(label)
        if not b: continue
        brackets.append({"label": label, "lo": b[0], "hi": b[1], "yes": float(prices[0]) if prices else None})
        if prices and float(prices[0]) >= 0.99 and mk.get("closed"):
            winner = {"label": label, "lo": b[0], "hi": b[1]}
    unit = parse_bracket(brackets[0]["label"])[2] if brackets else None
    return {"city": city, "date": day.isoformat(), "slug": ev.get("slug"), "station": station,
            "unit": unit, "closed": bool(ev.get("closed")), "winner": winner,
            "brackets": brackets, "volume": ev.get("volume")}

def main(days_back=7, out="data/polymarket_resolved.json"):
    today = dt.datetime.now(dt.timezone.utc).date()
    days = [today - dt.timedelta(days=i) for i in range(1, days_back + 2)]  # +1: newest day may be unresolved
    cities = discover_cities()
    print(f"{len(cities)} cities: {', '.join(cities)}", file=sys.stderr)
    rows, missing = [], []
    for city in cities:
        for d in days:
            ev = fetch_event(city, d)
            if not ev: missing.append((city, d.isoformat())); continue
            row = resolved_row(city, d, ev)
            if row["winner"]: rows.append(row)
            else: missing.append((city, d.isoformat() + " (unresolved)"))
    # keep the latest `days_back` resolved days per city
    by = {}
    for r in sorted(rows, key=lambda r: r["date"], reverse=True):
        by.setdefault(r["city"], [])
        if len(by[r["city"]]) < days_back: by[r["city"]].append(r)
    final = [r for c in sorted(by) for r in sorted(by[c], key=lambda r: r["date"])]
    json.dump({"generated": dt.datetime.now(dt.timezone.utc).isoformat(), "rows": final, "missing": missing},
              open(out, "w"), indent=1)
    print(f"{len(final)} resolved city-days, {len(missing)} missing/unresolved", file=sys.stderr)

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
