"""Rank wallets on resolved weather markets and simulate copying them. Input: out/trades.parquet (weatherbot.trades).

Profit is every fill marked to the final result: buy = shares x (payout - price), sell = the opposite. That stays
right when a wallet splits, merges or converts shares, because those moves are worth the same on both sides.
Taker fills pay the weather fee; maker rebates are left out.

Two windows: `recent` (the newest 21 days) and `prior` (the 21 before). Leaders are chosen on one window only and
judged on the other, so luck in the choosing window cannot help them.

The copier sees a leader's fill, waits `delay` seconds, then pays the price of the next taker buy of the same
token within an hour (a real ask someone paid), plus fee. $10 per leader, bracket and side, held to settlement.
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

def ask_book(t):
    """Taker buys per token in time order: (times, prices, wallets)."""
    a = t[(t.side == "BUY") & t.taker].sort_values("ts")
    a = a.assign(w=a.wallet.astype(str))
    return {k: (g.ts.values, g.price.values, g.w.values) for k, g in a.groupby(KEYS, observed=True)}

def first_buys(t):
    """Each wallet's first buy of each token, indexed by window and wallet. Copies are buys only."""
    f = t[t.side == "BUY"].sort_values("ts").drop_duplicates(["wallet", *KEYS])
    f = f[["window", "wallet", *KEYS, "ts", "price", "won", "hour"]].astype({"wallet": str})
    return f.set_index(["window", "wallet"]).sort_index(kind="stable")

def copy_sim(first, a, leaders, window, delay, max_hour=None):
    """Each leader's first buy of a token, copied at the next taker buy of that token after the delay."""
    leaders = set(leaders)
    have = [(window, w) for w in leaders if (window, w) in first.index]
    lead = first.loc[have].reset_index() if have else first.iloc[:0].reset_index()
    if max_hour is not None: lead = lead[lead.hour < max_hour]
    out = []
    for r in lead.itertuples():
        h = a.get((r.city, r.date, r.bracket, r.outcome))
        if h is None: continue
        i = np.searchsorted(h[0], r.ts + delay)
        while i < len(h[0]) and h[2][i] in leaders: i += 1  # the leaders' own buys are not our fills
        if i >= len(h[0]) or h[0][i] > r.ts + delay + 3600: continue
        p = h[1][i]
        if p >= 0.995: continue
        sh = STAKE / p
        out.append((r.wallet, str(r.date), str(r.city), r.price, p, r.won, sh * (r.won - p) - sh * FEE * p * (1 - p)))
    return pd.DataFrame(out, columns=["wallet", "date", "city", "leader_price", "copy_price", "won", "pnl"]), len(lead)

def sim_row(c, n):
    if not len(c): return {"signals": n, "copied": 0}
    d = c.groupby("date").pnl.agg(["sum", "size"])
    return {"signals": n, "copied": len(c), "win_rate": round(100 * c.won.mean(), 1), "leader_price": round(c.leader_price.mean(), 3),
            "copy_price": round(c.copy_price.mean(), 3), "profit": round(c.pnl.sum(), 2),
            "return_pct": round(100 * c.pnl.sum() / (STAKE * len(c)), 2), "range90": boot(d["sum"].values, STAKE * d["size"].values)}

def main():
    t, dates = load()
    b, book, first = bets(t), ask_book(t), first_buys(t)
    s = score(t, b)
    p = picks(t, b)
    pk = p.groupby(["window", "wallet"], observed=True).won.agg(pick_rate="mean", pick_days="size").reset_index()
    s = s.merge(pk, on=["window", "wallet"], how="left")
    names = t.drop_duplicates("wallet").set_index("wallet").name.astype(str)
    s["name"] = s.wallet.map(names)
    os.makedirs("data/traders", exist_ok=True)
    rep = {"dates": [dates[0], dates[-1]], "recent_from": dates[-WINDOW], "fills": len(t), "wallets": int(t.wallet.nunique()),
           "volume_taker": round(float(t[t.taker].eval("size * price").sum())), "fee_rate": FEE}
    for w, g in s.groupby("window"):
        act = g[(g.city_days >= 20) & (g.days >= 10)]
        rep[w] = {"wallets": len(g), "profitable_share": round(float((g.pnl > 0).mean()), 3), "active": len(act),
                  "active_profitable": round(float((act.pnl > 0).mean()), 3), "active_t_over_3": int((act.t > 3).sum()),
                  "median_days_won_active": round(float(act.days_won.median()), 3)}
    # does being good in one window carry over to the other?
    act = s[(s.city_days >= 20) & (s.days >= 10)]
    pv = act.pivot(index="wallet", columns="window", values=["t", "roi", "pnl"]).dropna()
    rep["carry_over"] = {"wallets_active_in_both": len(pv), "rank_corr_t": round(float(pv["t"].corr(method="spearman").iloc[0, 1]), 3),
                         "rank_corr_roi": round(float(pv["roi"].corr(method="spearman").iloc[0, 1]), 3)}
    sel = {}
    for a, z in (("prior", "recent"), ("recent", "prior")):
        good = act[(act.window == a) & (act.pnl > 200) & (act.t > 0)]
        for rule, col in (("t", "t"), ("profit", "pnl"), ("win_rate", "city_days_won")):
            top = list(good.sort_values(col, ascending=False).wallet[:20])
            after = s[(s.window == z) & s.wallet.isin(top)]
            r = {"chosen": len(top), "still_trading": len(after), "still_profitable": int((after.pnl > 0).sum()),
                 "profit_after": round(float(after.pnl.sum())), "roi_after_pct": round(100 * float(after.pnl.sum() / max(after.risk.sum(), 1)), 2)}
            for d in DELAYS: r[f"copy_{d}s"] = sim_row(*copy_sim(first, book, top, z, d))
            r["copy_120s_before_day"] = sim_row(*copy_sim(first, book, top, z, 120, 0))
            sel[f"{a}->{z} top 20 by {rule}"] = r
    rep["copy_test"] = sel
    top = act[act.window == "recent"].sort_values("t", ascending=False)[:150]
    keep = set(top.wallet) | set(act.sort_values("pnl", ascending=False).wallet[:150])
    s[s.wallet.isin(keep)].round(4).to_csv("data/traders/wallets.csv", index=False)
    sc = score(t[t.wallet.isin(keep)], b[b.wallet.isin(keep)], by=("wallet", "city"))
    pc = p[p.wallet.isin(keep)].groupby(["window", "wallet", "city"], observed=True).won.agg(pick_rate="mean", pick_days="size").reset_index()
    sc = sc.merge(pc, on=["window", "wallet", "city"], how="left"); sc["name"] = sc.wallet.map(names)
    sc[sc.city_days >= 8].round(4).to_csv("data/traders/wallet_cities.csv", index=False)
    # copy each wallet on its own, one row per wallet and window
    rows = []
    for w in keep:
        for win in ("prior", "recent"):
            c, n = copy_sim(first, book, [w], win, 120)
            if len(c): rows.append({"wallet": w, "window": win, **sim_row(c, n)})
    pd.DataFrame(rows).to_csv("data/traders/copy_each.csv", index=False)
    json.dump(rep, open("data/traders/report.json", "w"), indent=1)
    print(json.dumps(rep, indent=1))

if __name__ == "__main__":
    main()
