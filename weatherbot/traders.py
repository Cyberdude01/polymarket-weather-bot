"""Rank wallets on resolved weather markets and simulate copying them. Input: out/trades.parquet (weatherbot.trades).

Profit is every fill marked to the final result: buy = shares x (payout - price), sell = the opposite. That stays
right when a wallet splits, merges or converts shares, because those moves are worth the same on both sides.
Taker fills pay the weather fee; maker rebates are left out.

Two windows: `recent` (the newest 21 days) and `prior` (the 21 before). Leaders are chosen on one window only and
judged on the other, so luck in the choosing window cannot help them.

The copier sees a leader's first bet on a bracket, waits `delay` seconds, then fills $10 from the taker buys that
follow within an hour (asks someone really paid, up to their size), plus fee. It skips prices outside 5-95c and never
pays more than 3c above the leader.
"""
import json, os, sys
import numpy as np, pandas as pd
from zoneinfo import ZoneInfo

FEE, STAKE, WINDOW = 0.05, 10.0, 21
DELAYS = (30, 120, 600)
RNG = np.random.default_rng(7)

def load(path="out/trades.parquet"):
    t = pd.read_parquet(path, columns=["city", "date", "bracket", "outcome", "won", "wallet", "name", "side", "size", "price", "ts", "taker"])
    W = json.load(open("data/weather.json"))
    t["won"] = t.won.astype(float)
    sgn = np.where(t.side == "BUY", 1.0, -1.0)
    t["fee"] = np.where(t.taker, t["size"] * FEE * t.price * (1 - t.price), 0.0)
    t["pnl"] = sgn * t["size"] * (t.won - t.price) - t.fee
    # money at risk for the fill: a sale is the same bet as buying the other side at 1 - price
    t["risk"] = t["size"] * np.where(t.side == "BUY", t.price, 1 - t.price)
    t["buy"] = np.where(t.side == "BUY", t["size"] * t.price, 0.0)
    t["yes"] = sgn * t["size"] * np.where(t.outcome == "YES", 1.0, -1.0)  # net YES-equivalent shares
    dates = sorted(t.date.astype(str).unique())
    t["window"] = np.where(t.date.astype(str) >= dates[-WINDOW], "recent", "prior")
    # hours from local midnight of the market day
    tz = {c: ZoneInfo(w["tz"]) for c, w in W.items()}
    mid = {(c, d): pd.Timestamp(d, tz=tz[c]).timestamp() for c, d in
           t[["city", "date"]].astype(str).drop_duplicates().itertuples(index=False)}
    k = t.groupby(["city", "date"], observed=True).ngroup()
    first = t.assign(k=k).drop_duplicates("k").set_index("k")
    m = pd.Series({i: mid[(str(r.city), str(r.date))] for i, r in first[["city", "date"]].iterrows()})
    t["hour"] = (t.ts - k.map(m)) / 3600
    return t, dates

def bets(t):
    """One row per wallet and bracket: profit, money traded, and the side held at the end."""
    g = t.groupby(["window", "wallet", "city", "date", "bracket"], observed=True)
    b = g.agg(pnl=("pnl", "sum"), risk=("risk", "sum"), buy=("buy", "sum"), yes=("yes", "sum"), gross=("size", "sum")).reset_index()
    return b

def boot(day_pnl, day_risk, n=2000):
    """90% range of return per dollar, resampling whole market days."""
    if len(day_pnl) < 5: return None
    i = RNG.integers(0, len(day_pnl), (n, len(day_pnl)))
    r = day_pnl[i].sum(1) / np.maximum(day_risk[i].sum(1), 1e-9)
    return [round(100 * float(x), 2) for x in np.quantile(r, [.05, .95])]

def score(t, b, by=("wallet",)):
    by = ["window", *by]
    b = b.assign(won_bet=b.pnl > 0)
    x = b.groupby(by, observed=True).agg(pnl=("pnl", "sum"), risk=("risk", "sum"), bets=("pnl", "size"),
                                         bets_won=("won_bet", "mean"))
    cd = b.groupby([*by, *[c for c in ("city", "date") if c not in by]], observed=True).agg(pnl=("pnl", "sum"), risk=("risk", "sum")).reset_index()
    x["city_days"] = cd.groupby(by, observed=True).size()
    x["city_days_won"] = cd.assign(w=cd.pnl > 0).groupby(by, observed=True).w.mean()
    d = b.groupby([*by, "date"], observed=True).pnl.sum().reset_index()
    g = d.groupby(by, observed=True).pnl
    x["days"] = g.size(); x["days_won"] = d.assign(w=d.pnl > 0).groupby(by, observed=True).w.mean()
    x["t"] = g.mean() / (g.std() / np.sqrt(g.size()))
    # picks: brackets where the wallet ended net long YES; its biggest one against the actual winner
    f = t.assign(rp=t.risk * t.price, rt=t.risk * t.taker, rl=t.risk * (t.hour >= 14),
                 rno=t.risk * ((t.side == "BUY") == (t.outcome == "NO")))
    s = f.groupby(by, observed=True)[["rt", "rl", "rno", "risk"]].sum()
    for a, n in (("rt", "taker_share"), ("rl", "late_share"), ("rno", "no_share")): x[n] = s[a] / s.risk
    x["roi"] = x.pnl / x.risk
    return x.reset_index()

def picks(t, b):
    won = t[t.outcome == "YES"].drop_duplicates(["city", "date", "bracket"])[["city", "date", "bracket", "won"]]
    y = b[b.yes > 1].sort_values("yes").drop_duplicates(["window", "wallet", "city", "date"], keep="last")
    return y.merge(won, on=["city", "date", "bracket"], how="left")

KEYS = ["city", "date", "bracket", "outcome"]
LO, HI, CHASE = 0.05, 0.95, 0.03  # copy only 5-95c fills, and never pay more than 3c above the leader

def tape(t, side):
    """Taker fills of one side per token in time order: real asks someone paid (BUY) or bids someone hit (SELL)."""
    a = t[(t.side == side) & t.taker].sort_values("ts")
    return {k: (g.ts.values, g.price.values, g["size"].values, g.wallet.astype(str).values) for k, g in a.groupby(KEYS, observed=True)}

def entries(t, wallets):
    """Each wallet's first bet per bracket, with the time it gave up half of its position (inf if it never did)."""
    x = t[t.wallet.isin(wallets)]
    x = x.assign(g=x.groupby(["wallet", "city", "date", "bracket"], observed=True).ngroup()).sort_values(["g", "ts"], kind="stable")
    x = x[["g", "window", "wallet", *KEYS, "ts", "price", "won", "hour", "yes"]].reset_index(drop=True)
    start = np.nonzero(np.r_[True, np.diff(x.g.values) != 0])[0]; end = np.r_[start[1:], len(x)]
    yes, ts = x.yes.values, x.ts.values
    side, gone = np.sign(yes[start]), np.full(len(start), np.inf)
    for n, (a, z) in enumerate(zip(start, end)):
        if z - a == 1: continue
        net = np.cumsum(yes[a:z]) * side[n]
        low = net <= 0.5 * np.maximum.accumulate(net)
        if low.any(): gone[n] = ts[a + low.argmax()]
    e = x.iloc[start].drop(columns=["g", "yes"]).reset_index(drop=True)
    o = np.where(side > 0, "YES", "NO"); same = e.outcome.astype(str).values == o
    e["price"] = np.where(same, e.price, 1 - e.price); e["won"] = np.where(same, e.won, 1 - e.won)
    e["outcome"] = o; e["exit_ts"] = gone
    for c in ("wallet", "city", "date", "bracket"): e[c] = e[c].astype(str)
    return e

def walk(book, ts, me, limit, want, spend):
    """Fill from the trades that follow `ts` within an hour, skipping the leader's own. Returns (shares, dollars)."""
    if book is None: return 0.0, 0.0
    T, P, Z, W = book; i = np.searchsorted(T, ts); sh = usd = 0.0
    while i < len(T) and T[i] <= ts + 3600:
        if W[i] != me and limit(P[i]):
            q = min(Z[i], (want - usd) / P[i] if spend else want - sh)
            sh += q; usd += q * P[i]
            if (want - usd if spend else want - sh) < 1e-6: break
        i += 1
    return sh, usd

def copies(e, asks, bids, delay):
    """Copy every entry with $10, then hold to settlement (`pnl`) or sell when the leader has sold half (`pnl_exit`)."""
    rows = []
    for r in e.itertuples():
        k = (r.city, r.date, r.bracket, r.outcome)
        cap = min(HI, r.price + CHASE)
        sh, usd = walk(asks.get(k), r.ts + delay, r.wallet, lambda p: LO <= p <= cap, STAKE, True) if LO <= r.price <= HI else (0, 0)
        if usd < 1: rows.append((0.0, np.nan, np.nan, np.nan, np.nan)); continue
        p = usd / sh; cost = usd + sh * FEE * p * (1 - p); hold = sh * r.won - cost; ex = hold
        if np.isfinite(r.exit_ts):
            q, got = walk(bids.get(k), max(r.exit_ts, r.ts) + delay, r.wallet, lambda p: True, sh, False)
            if q > 0: ex = got - q * FEE * (got / q) * (1 - got / q) + (sh - q) * r.won - cost
        worse = min(p + 0.01, 0.99); sh2 = usd / worse  # the same dollars at a price 1c worse
        rows.append((usd, p, hold, ex, sh2 * r.won - usd - sh2 * FEE * worse * (1 - worse)))
    return e.assign(**dict(zip(("usd", "copy_price", "pnl", "pnl_exit", "pnl_1c"), map(list, zip(*rows)))))

def sim_row(c):
    n, c = len(c), c[c.usd > 0]
    if not len(c): return {"signals": n, "copied": 0}
    d = c.groupby("date", observed=True)[["usd", "pnl", "pnl_exit", "pnl_1c"]].sum()
    return {"signals": n, "copied": len(c), "win_rate": round(100 * c.won.mean(), 1), "leader_price": round(c.price.mean(), 3),
            "copy_price": round(c.copy_price.mean(), 3), "staked": round(c.usd.sum()), "profit": round(c.pnl.sum(), 2),
            "return_pct": round(100 * c.pnl.sum() / c.usd.sum(), 2), "range90": boot(d.pnl.values, d.usd.values),
            "days_up": int((d.pnl > 0).sum()), "days": len(d), "exit_return_pct": round(100 * c.pnl_exit.sum() / c.usd.sum(), 2),
            "return_pct_1c_worse": round(100 * c.pnl_1c.sum() / c.usd.sum(), 2), "range90_1c_worse": boot(d.pnl_1c.values, d.usd.values),
            "exit_range90": boot(d.pnl_exit.values, d.usd.values)}

def main():
    t, dates = load()
    b = bets(t)
    s = score(t, b)
    p = picks(t, b)
    pk = p.groupby(["window", "wallet"], observed=True).won.agg(pick_rate="mean", pick_days="size").reset_index()
    s = s.merge(pk, on=["window", "wallet"], how="left"); s["wallet"] = s.wallet.astype(str)
    # win rate the prices paid already implied, for a fair reading of the real one
    q = t[t.side == "BUY"]; q = q.assign(pw=q.price * q["size"], ww=q.won * q["size"]).groupby(["window", "wallet"], observed=True)[["pw", "ww", "size"]].sum()
    q = pd.DataFrame({"avg_buy_price": q.pw / q["size"], "shares_won": q.ww / q["size"]}).reset_index(); q["wallet"] = q.wallet.astype(str)
    s = s.merge(q, on=["window", "wallet"], how="left")
    names = t.drop_duplicates("wallet").assign(wallet=lambda d: d.wallet.astype(str)).set_index("wallet").name.astype(str)
    s["name"] = s.wallet.map(names)
    os.makedirs("data/traders", exist_ok=True)
    rep = {"dates": [dates[0], dates[-1]], "recent_from": dates[-WINDOW], "fills": len(t), "wallets": int(t.wallet.nunique()),
           "volume_taker": round(float((t["size"] * t.price)[t.taker].sum())), "fee_rate": FEE}
    s["active"] = (s.city_days >= 20) & (s.days >= 10)
    # "real" traders risk enough to matter and are not just collecting the last cent of decided markets
    s["real"] = s.active & (s.risk >= 500) & (s.roi.abs() >= 0.005)
    for w, g in s.groupby("window"):
        a, z = g[g.active], g[g.real]
        rep[w] = {"wallets": len(g), "profitable_share": round(float((g.pnl > 0).mean()), 3), "active": len(a),
                  "active_profitable": round(float((a.pnl > 0).mean()), 3), "active_won_90pct_of_city_days": int((a.city_days_won >= .9).sum()),
                  "of_those_roi_under_half_pct": int(((a.city_days_won >= .9) & (a.roi < .005)).sum()), "real": len(z), "real_profitable": round(float((z.pnl > 0).mean()), 3)}
    act = s[s.active].set_index("wallet")
    both = act[act.window == "prior"].join(act[act.window == "recent"], lsuffix="_a", rsuffix="_b", how="inner")
    rep["carry_over"] = {"active_in_both": len(both), "rank_corr_t": round(float(both.t_a.rank().corr(both.t_b.rank())), 3),
                         "rank_corr_roi": round(float(both.roi_a.rank().corr(both.roi_b.rank())), 3),
                         "profitable_a": round(float((both.pnl_a > 0).mean()), 3), "profitable_b": round(float((both.pnl_b > 0).mean()), 3),
                         "profitable_in_both": int(((both.pnl_a > 0) & (both.pnl_b > 0)).sum())}
    # copy every active wallet, then ask whether wallets that copied well in one window do so in the other
    who = set(s[s.active].wallet)
    e = entries(t, who); asks, bids = tape(t, "BUY"), tape(t, "SELL")
    C = {d: copies(e, asks, bids, d) for d in DELAYS}
    each = pd.DataFrame([{"window": w, "wallet": a, **sim_row(g)} for (w, a), g in C[120].groupby(["window", "wallet"])])
    each["name"] = each.wallet.map(names)
    each.to_csv("data/traders/copy_each.csv", index=False)
    m = s.merge(each[["window", "wallet", "copied", "return_pct", "exit_return_pct", "profit", "days_up", "days"]]
                .rename(columns={"days": "copy_days", "profit": "copy_profit"}), on=["window", "wallet"], how="left")
    ok = each[each.copied >= 30].pivot(index="wallet", columns="window", values="return_pct").dropna()
    rep["copy_carry_over"] = {"wallets": len(ok), "rank_corr": round(float(ok.prior.rank().corr(ok.recent.rank())), 3)}
    rep["copy_everyone"] = {f"{w}_{d}s": sim_row(C[d][C[d].window == w]) for w in ("prior", "recent") for d in DELAYS}
    sel = {}
    for a, z in (("prior", "recent"), ("recent", "prior")):
        g = m[(m.window == a) & m.real & (m.pnl > 0)]; h = g[(g.copied >= 30) & (g.return_pct > 0)]
        rules = {"consistency": g.sort_values("t"), "profit": g.sort_values("pnl"), "win rate": g.sort_values("city_days_won"),
                 "copied profit": h.sort_values("copy_profit"), "copied return": h.sort_values("return_pct"),
                 "consistency and copied well": h[h.t > 2].sort_values("t")}
        for rule, o in rules.items():
            top = set(o.wallet[-20:]); after = s[(s.window == z) & s.wallet.isin(top)]
            r = {"chosen": len(top), "still_trading": len(after), "still_profitable": int((after.pnl > 0).sum()),
                 "own_roi_after_pct": round(100 * float(after.pnl.sum() / max(after.risk.sum(), 1)), 2)}
            for d in DELAYS:
                c = C[d][(C[d].window == z) & C[d].wallet.isin(top)]
                r[f"copy_{d}s"] = sim_row(c)
            # several leaders on the same side of one bracket count as one bet
            c = C[120][(C[120].window == z) & C[120].wallet.isin(top)].sort_values("ts")
            r["copy_120s_one_bet_per_side"] = sim_row(c[c.usd > 0].drop_duplicates(KEYS))
            sel[f"{a}->{z} by {rule}"] = r
    rep["copy_test"] = sel
    # who the paper copy trader follows: (A) profitable and steady in both windows, and so were copies of them;
    # (B) the 20 wallets whose copies made the most over all 42 days, the only rule that held in both directions
    j = m[m.real & (m.copied >= 30)].set_index("wallet")
    j = j[j.window == "prior"].join(j[j.window == "recent"], lsuffix="_prior", rsuffix="_recent", how="inner")
    A = j[(j.pnl_prior > 0) & (j.pnl_recent > 0) & (j.t_prior > 1.5) & (j.t_recent > 1.5) & (j.copy_profit_prior > 0) & (j.copy_profit_recent > 0)]
    tot = m[m.real & (m.copied >= 30)].groupby("wallet").agg(copy_profit=("copy_profit", "sum"), pnl=("pnl", "sum"))
    B = tot[tot.pnl > 0].sort_values("copy_profit", ascending=False).index[:20]
    groups = {"steady": list(A.index), "top20": list(B)}
    json.dump({"chosen_on": [dates[0], dates[-1]], "groups": groups, "names": {w: names[w] for g in groups.values() for w in g}},
              open("data/traders/leaders.json", "w"), indent=1)
    rep["groups_in_sample"] = {n: {w: sim_row(C[120][(C[120].window == w) & C[120].wallet.isin(g)]) for w in ("prior", "recent")} for n, g in groups.items()}
    # cities: wallets good in the same city in both windows, against how many luck alone would leave
    sc = score(t[t.wallet.isin(who)], b[b.wallet.isin(who)], by=("wallet", "city")); sc["wallet"] = sc.wallet.astype(str)
    pc = p[p.wallet.isin(who)].groupby(["window", "wallet", "city"], observed=True).won.agg(pick_rate="mean", pick_days="size").reset_index()
    pc["wallet"] = pc.wallet.astype(str); sc = sc.merge(pc, on=["window", "wallet", "city"], how="left"); sc["name"] = sc.wallet.map(names)
    k = sc[(sc.city_days >= 10) & (sc.risk >= 50)].copy(); k["good"] = (k.city_days_won >= .7) & (k.roi >= .02)
    k = k.set_index(["wallet", "city"])
    kk = k[k.window == "prior"].join(k[k.window == "recent"], lsuffix="_prior", rsuffix="_recent", how="inner")
    good = kk[kk.good_prior & kk.good_recent]
    rep["cities"] = {"pairs_in_both": len(kk), "good_prior": int(kk.good_prior.sum()), "good_recent": int(kk.good_recent.sum()),
                     "good_both": len(good), "expected_if_unrelated": round(len(kk) * kk.good_prior.mean() * kk.good_recent.mean(), 1)}
    c = C[120][C[120].usd > 0].groupby(["window", "wallet", "city"]).agg(copied=("usd", "size"), usd=("usd", "sum"), pnl=("pnl", "sum")).reset_index()
    c["return_pct"] = 100 * c.pnl / c.usd
    cc = c.pivot(index=["wallet", "city"], columns="window", values=["copied", "return_pct"]); cc.columns = [f"copy_{x}_{y}" for x, y in cc.columns]
    good = good.reset_index(); good["city"] = good.city.astype(str)
    good.merge(cc.reset_index(), on=["wallet", "city"], how="left").round(4).to_csv("data/traders/city_specialists.csv", index=False)
    keep = m[m.real | (m.t > 3)].wallet.unique()
    m[m.wallet.isin(keep)].round(4).to_csv("data/traders/wallets.csv", index=False)
    if os.path.exists("data/traders/wallet_cities.csv"): os.remove("data/traders/wallet_cities.csv")
    json.dump(rep, open("data/traders/report.json", "w"), indent=1)
    print(json.dumps(rep, indent=1))

if __name__ == "__main__":
    main()
