"""
Danh gia toan dien bo quy tac quan ly lenh v1 (backtest.V1), chi tinh bang R.

    python evaluate.py            -> in ket qua + ghi output/v1_evaluation.json

Cac nhom danh gia:
  1. Hieu suat co ban      (ky vong, ty le thang, PF, SQN, sut giam, chuoi thua, do tap trung)
  2. Y nghia thong ke      (t-test, Wilcoxon, sign test, bootstrap, so lenh can de chac chan)
  3. Monte Carlo           (xao thu tu lenh, lay mau lai 100 lenh)
  4. Mo phong quy tac FTMO (dat +10R / +5R truoc khi mat -10R; tai khoan funded)
  5. Do ben                (do nhay tham so, luoi BE x TP, bo tung thanh phan, bo lenh lai nhat, chia nhom)
  6. Kiem tra overfit      (v1 dung o dau trong luoi; kiem dinh cheo bo tung thang / bo tung lenh)
  7. Diem vao co edge?     (vao lenh ngau nhien cung SL, cung cach quan ly v1)
  8. Thuc thi thuc te      (tre lenh, ngu dem, chi phi, truot SL, chong lenh, lo trong ngay)
  9. So voi cac cach khac  (thuc te, Phan V, cac ban don gian)
Khong dung tien: moi so lieu la R.
"""
from __future__ import annotations

import itertools
import json
import sys

import numpy as np
import pandas as pd
from scipy import stats as st

import analyze
import backtest as bt

OUT = bt.ROOT / "output" / "v1_evaluation.json"
V1 = bt.V1
EARLY = ("back_to_entry", "struct_break", "false_break")
NIGHT = frozenset(range(0, 7))          # nen H1 dong cua 0h..6h VN: dang ngu (quy tac: day 06:00)
DEFAULTS = {k: v.default for k, v in __import__("inspect").signature(bt.simulate_v).parameters.items() if k != "p"}


def is_v1(prm: dict) -> bool:
    full = {**DEFAULTS, **V1}
    return all(full[k] == v for k, v in prm.items())


def r2(x, n=2):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), n)


# --------------------------------------------------------------------------- #
# Du lieu
# --------------------------------------------------------------------------- #
def prepare():
    d = analyze.load().dropna(subset=["R", "risk_px"])
    d = d[d["symbol"].isin(bt.ALLOWED)].sort_values("open_vn").reset_index(drop=True)
    paths = [bt.load_path(r) for r in d.itertuples()]
    ok = [p is not None for p in paths]
    return d[ok].reset_index(drop=True), [p for p in paths if p is not None]


def sim(paths, prm):
    res = [bt.simulate_v(p, **prm) for p in paths]
    return (np.array([x["R"] for x in res], float), [x["why"] for x in res], np.array([x["i"] for x in res]))


# --------------------------------------------------------------------------- #
# 1. Hieu suat
# --------------------------------------------------------------------------- #
def max_dd(r):
    eq = np.r_[0, np.cumsum(r)]
    return float((eq - np.maximum.accumulate(eq)).min())


def longest(mask):
    best = cur = 0
    for m in mask:
        cur = cur + 1 if m else 0
        best = max(best, cur)
    return best


def metrics(r):
    r = np.asarray(r, float)
    w, l = r[r > 0.05], r[r < -0.05]
    eq = np.r_[0, np.cumsum(r)]
    hi = np.maximum.accumulate(eq)
    under = longest(eq[1:] < hi[1:] - 1e-9)
    srt = np.sort(r)[::-1]
    return {
        "n": len(r), "total_R": r2(r.sum()), "avg_R": r2(r.mean(), 3), "median_R": r2(np.median(r)),
        "std_R": r2(r.std(ddof=1)), "win_rate": r2(len(w) / len(r), 3),
        "be_rate": r2(((r >= -0.05) & (r <= 0.05)).mean(), 3), "loss_rate": r2(len(l) / len(r), 3),
        "avg_win_R": r2(w.mean()), "avg_loss_R": r2(l.mean()),
        "payoff": r2(w.mean() / -l.mean()) if len(l) else None,
        "profit_factor": r2(w.sum() / -l.sum()) if len(l) else None,
        "sqn": r2(np.sqrt(len(r)) * r.mean() / r.std(ddof=1)),
        "max_dd_R": r2(max_dd(r)), "recovery_factor": r2(r.sum() / -max_dd(r)) if max_dd(r) < 0 else None,
        "longest_loss_streak": longest(r < -0.05), "longest_no_win_streak": longest(r <= 0.05),
        "longest_underwater_trades": under, "full_losses": int((r <= -0.95).sum()),
        "worst_R": r2(r.min()), "best_R": r2(r.max()), "skew": r2(st.skew(r)),
        "top1_share": r2(srt[:1].sum() / r.sum(), 3), "top3_share": r2(srt[:3].sum() / r.sum(), 3),
        "top5_share": r2(srt[:5].sum() / r.sum(), 3),
    }


# --------------------------------------------------------------------------- #
# 2. Thong ke
# --------------------------------------------------------------------------- #
def significance(r, rng):
    t = st.ttest_1samp(r, 0, alternative="greater")
    wil = st.wilcoxon(r, alternative="greater")
    nz = r[np.abs(r) > 0.05]
    sign = st.binomtest(int((nz > 0).sum()), len(nz), 0.5, alternative="greater")
    bs = rng.choice(r, (20000, len(r))).mean(1)
    sd = r.std(ddof=1)
    return {
        "t_stat": r2(t.statistic), "p_ttest": r2(t.pvalue, 4), "p_wilcoxon": r2(wil.pvalue, 4),
        "p_sign": r2(sign.pvalue, 4), "wins_vs_losses": [int((nz > 0).sum()), int((nz < 0).sum())],
        "boot_ci90": [r2(np.percentile(bs, 5), 3), r2(np.percentile(bs, 95), 3)],
        "boot_ci95": [r2(np.percentile(bs, 2.5), 3), r2(np.percentile(bs, 97.5), 3)],
        "p_mean_le_0": r2((bs <= 0).mean(), 4),
        # so lenh can de can duoi khoang tin cay 95% (1 phia) > 0 neu ky vong that = muc nay
        "trades_needed": {str(m): int(np.ceil((1.645 * sd / m) ** 2)) for m in (0.6, 0.4, 0.3, 0.2)},
    }


def runs_test(r):
    x = r[np.abs(r) > 0.05] > 0
    n1, n2 = x.sum(), (~x).sum()
    runs = 1 + (x[1:] != x[:-1]).sum()
    mu = 2 * n1 * n2 / (n1 + n2) + 1
    var = 2 * n1 * n2 * (2 * n1 * n2 - n1 - n2) / ((n1 + n2) ** 2 * (n1 + n2 - 1))
    z = (runs - mu) / np.sqrt(var)
    return {"runs": int(runs), "expected": r2(mu), "z": r2(z), "p": r2(2 * st.norm.sf(abs(z)), 3),
            "lag1_autocorr": r2(np.corrcoef(r[:-1], r[1:])[0, 1], 3)}


# --------------------------------------------------------------------------- #
# 3-4. Monte Carlo + FTMO
# --------------------------------------------------------------------------- #
def monte_carlo(r, rng, n_sim=20000):
    dd, streak = np.empty(n_sim), np.empty(n_sim)
    for k in range(n_sim):
        x = rng.permutation(r)
        dd[k], streak[k] = max_dd(x), longest(x < -0.05)
    pct = lambda a, q: r2(np.percentile(a, q))
    # sut giam la so am: "p95" = 95% truong hop sut giam KHONG te hon muc nay (lay phan vi 5)
    out = {"shuffle_dd": {f"p{q}": pct(dd, 100 - q) for q in (50, 90, 95, 99)},
           "shuffle_loss_streak": {f"p{q}": pct(streak, q) for q in (50, 90, 95, 99)}}
    for n in (35, 100):
        s = rng.choice(r, (n_sim, n))
        tot = s.sum(1)
        d2 = np.array([max_dd(x) for x in s[:5000]])
        out[f"resample_{n}"] = {"total_p5": pct(tot, 5), "total_p50": pct(tot, 50), "total_p95": pct(tot, 95),
                                "p_total_le_0": r2((tot <= 0).mean(), 4),
                                "dd_p50": pct(d2, 50), "dd_p95": pct(d2, 5), "dd_p99": pct(d2, 1),
                                "p_dd_le_-10": r2((d2 <= -10).mean(), 4)}
    return out


def ftmo(r, rng, n_sim=20000, max_trades=300):
    """1R = 1% von ban dau (quy tac Phan VI). Gioi han lo toi da FTMO = 10% -> -10R tu dinh xuat phat."""
    def race(target, limit=-10.0):
        win, used = 0, []
        for _ in range(n_sim):
            eq = np.cumsum(rng.choice(r, max_trades))
            hit_t = np.argmax(eq >= target) if (eq >= target).any() else None
            hit_l = np.argmax(eq <= limit) if (eq <= limit).any() else None
            if hit_t is not None and (hit_l is None or hit_t < hit_l):
                win += 1
                used.append(hit_t + 1)
        u = np.array(used) if used else np.array([np.nan])
        return {"p_reach": r2(win / n_sim, 4), "trades_median": r2(np.nanmedian(u), 1),
                "trades_p90": r2(np.nanpercentile(u, 90), 1)}

    funded = {}
    for n in (50, 100, 200):
        eq = np.cumsum(rng.choice(r, (n_sim, n)), 1)
        funded[str(n)] = r2((eq.min(1) <= -10).mean(), 4)
    return {"phase1_+10R": race(10.0), "phase2_+5R": race(5.0), "funded_p_hit_-10R": funded}


# --------------------------------------------------------------------------- #
# 5-6. Do ben + overfit
# --------------------------------------------------------------------------- #
def one_at_a_time(paths):
    axes = {"be_at": [0.5, 0.6, 0.75, 0.9, 1.0, 1.25, None], "tp": [1.5, 2.0, 2.25, 2.5, 2.75, 3.0, 3.5, bt.INF],
            "re_at": [None, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5], "k": [1, 2, 3],
            "struct_break": [True, False], "false_break": [True, False], "friday": [True, False]}
    out = []
    for key, vals in axes.items():
        for v in vals:
            R, _, _ = sim(paths, {**V1, key: v})
            out.append({"param": key, "value": str(v), "is_v1": is_v1({key: v}),
                        "total_R": r2(R.sum()), "avg_R": r2(R.mean(), 3), "max_dd_R": r2(max_dd(R)),
                        "full_losses": int((R <= -0.95).sum())})
    return out


def be_tp_grid(paths):
    rows = []
    for be in (0.5, 0.75, 1.0, 1.25):
        for tp in (2.0, 2.25, 2.5, 2.75, 3.0):
            R, _, _ = sim(paths, {**V1, "be_at": be, "tp": tp})
            rows.append({"be_at": be, "tp": tp, "total_R": r2(R.sum())})
    return rows


def ablation(paths, base):
    parts = [("bỏ dời hòa vốn", {"be_at": None}), ("bỏ TP (giữ tới khi thoát cách khác)", {"tp": bt.INF}),
             ("bỏ thoát quay về entry", {"re_at": None}), ("bỏ cắt gãy cấu trúc", {"struct_break": False}),
             ("bỏ thoát phá vỡ giả", {"false_break": False}), ("bỏ đóng tối thứ Sáu", {"friday": False}),
             ("bỏ cả 3 kiểu thoát sớm", {"re_at": None, "struct_break": False, "false_break": False})]
    out = []
    for name, chg in parts:
        R, _, _ = sim(paths, {**V1, **chg})
        out.append({"name": name, "total_R": r2(R.sum()), "contribution_R": r2(base.sum() - R.sum()),
                    "max_dd_R": r2(max_dd(R)), "full_losses": int((R <= -0.95).sum())})
    return out


def config_grid():
    keys = ("be_at", "tp", "re_at", "k", "struct_break")
    vals = ((0.5, 0.75, 1.0), (2.0, 2.5, 3.0), (None, 0.3, 0.5), (1, 2), (True, False))
    return [dict(zip(keys, c)) for c in itertools.product(*vals)]


def overfit(paths, d, base, rng):
    cfgs = config_grid()
    M = np.array([sim(paths, {**V1, **c})[0] for c in cfgs])          # cau hinh x lenh
    tot = M.sum(1)
    v1_idx = next(i for i, c in enumerate(cfgs) if is_v1(c))
    # bo tung thang
    month = d["open_vn"].dt.strftime("%Y-%m").to_numpy()
    oos_m = np.empty(len(base))
    picks = {}
    for m in np.unique(month):
        tr = month != m
        best = int(np.argmax(M[:, tr].sum(1)))
        oos_m[~tr] = M[best, ~tr]
        picks[m] = cfgs[best]
    # bo tung lenh
    oos_t = np.empty(len(base))
    for j in range(len(base)):
        tr = np.arange(len(base)) != j
        oos_t[j] = M[int(np.argmax(M[:, tr].sum(1))), j]
    # chon cau hinh tot nhat tren mau bootstrap, do tren phan con lai (out-of-bag)
    oob = []
    for _ in range(300):
        idx = rng.integers(0, len(base), len(base))
        rest = np.setdiff1d(np.arange(len(base)), idx)
        if len(rest) == 0:
            continue
        b = int(np.argmax(M[:, idx].mean(1)))
        oob.append(M[b, rest].mean())
    return {"n_configs": len(cfgs), "v1_total": r2(tot[v1_idx]), "best_total": r2(tot.max()),
            "best_cfg": {k: str(v) for k, v in cfgs[int(np.argmax(tot))].items()},
            "median_total": r2(np.median(tot)), "p10_total": r2(np.percentile(tot, 10)),
            "worst_total": r2(tot.min()), "v1_rank": int((tot > tot[v1_idx]).sum()) + 1,
            "share_configs_positive": r2((tot > 0).mean(), 3),
            "cv_month_total": r2(oos_m.sum()), "cv_month_avg": r2(oos_m.mean(), 3),
            "cv_month_picks": {m: {k: str(v) for k, v in c.items()} for m, c in picks.items()},
            "cv_trade_total": r2(oos_t.sum()), "cv_trade_avg": r2(oos_t.mean(), 3),
            "oob_avg": r2(np.mean(oob), 3), "oob_p10": r2(np.percentile(oob, 10), 3)}


def breakdown(d, R, why, hold_h):
    x = d.assign(R_v1=R, why=why, hold_h=hold_h)
    x["dir"] = np.where(x["sign"] > 0, "Buy", "Sell")
    x["month"] = x["open_vn"].dt.strftime("%Y-%m")
    x["weekday"] = x["open_vn"].dt.dayofweek.map(dict(enumerate(["T2", "T3", "T4", "T5", "T6", "T7", "CN"])))
    h = x["open_vn"].dt.hour
    x["session"] = np.select([h < 6, h < 14, h < 19], ["0-6h", "6-14h", "14-19h"], "19-24h")
    out = {}
    for col in ("symbol", "dir", "month", "weekday", "session"):
        g = x.groupby(col)["R_v1"]
        out[col] = [{"group": k, "n": int(v.size), "total_R": r2(v.sum()), "avg_R": r2(v.mean(), 3),
                     "win_rate": r2((v > 0.05).mean(), 2)} for k, v in g]
    out["exits"] = [{"why": k, "n": int(v.size), "total_R": r2(v.sum()), "avg_R": r2(v.mean(), 3)}
                    for k, v in x.groupby("why")["R_v1"]]
    return out


def leave_top_out(R):
    s = np.sort(R)[::-1]
    return {str(k): r2(R.sum() - s[:k].sum()) for k in (1, 2, 3, 5)}


# --------------------------------------------------------------------------- #
# 7. Diem vao ngau nhien
# --------------------------------------------------------------------------- #
def random_entries(d, base_total, rng, draws=200, min_left_h=48):
    """Cung lenh, cung khoang SL (risk_px), cung cach quan ly v1, nhung vao o 1 phut ngau nhien trong cua so nen
    (tu 1h truoc khi vao lenh that toi luc con >= 48h du lieu). Buy vao o gia ASK, dong o BID; Sell nguoc lai."""
    res = {"same_dir": np.zeros((len(d), draws)), "rand_dir": np.zeros((len(d), draws))}
    for j, tr in enumerate(d.itertuples()):
        f = bt.CANDLES_DIR / tr.source_account / f"{tr.source_ticket}.json"
        js = json.loads(f.read_text(encoding="utf-8"))
        b = pd.DataFrame(js["candles"]["BID"], columns=js["columns"])
        a = pd.DataFrame(js["candles"]["ASK"], columns=js["columns"])
        m = b.merge(a, on="timestamp", suffixes=("_b", "_a"))
        t = pd.to_datetime(m["timestamp"], utc=True).dt.tz_convert(None).to_numpy()
        last_ok = np.searchsorted(t, t[-1] - np.timedelta64(min_left_h, "h"))
        if last_ok < 2:
            continue
        for mode in res:
            for k in range(draws):
                s = int(rng.integers(0, last_ok))
                sign = tr.sign if mode == "same_dir" else int(rng.choice([-1, 1]))
                entry = m["open_a"].iat[s] if sign > 0 else m["open_b"].iat[s]
                sfx = "_b" if sign > 0 else "_a"
                e = min(len(m), s + 7 * 24 * 60)
                kk = sign / tr.risk_px
                o, h, l, c = (kk * (m[x + sfx].to_numpy()[s:e] - entry) for x in ("open", "high", "low", "close"))
                best, worst = (h, l) if sign > 0 else (l, h)
                p = bt.Path_(t[s:e], o, best, worst, c, entry, tr.risk_px, sign)
                res[mode][j, k] = bt.simulate_v(p, **V1)["R"]
    out = {}
    for mode, M in res.items():
        tot = M.sum(0)
        out[mode] = {"avg_R": r2(M.mean(), 3), "total_p50": r2(np.median(tot)), "total_p95": r2(np.percentile(tot, 95)),
                     "total_max": r2(tot.max()), "p_value": r2((tot >= base_total).mean(), 4),
                     "win_rate": r2((M > 0.05).mean(), 3), "full_loss_rate": r2((M <= -0.95).mean(), 3)}
    return out


# --------------------------------------------------------------------------- #
# 8. Thuc thi
# --------------------------------------------------------------------------- #
def delayed(paths, R, why, idx, minutes):
    out = R.copy()
    for j, (p, w, i) in enumerate(zip(paths, why, idx)):
        if w not in EARLY + ("friday",) or minutes == 0:
            continue
        e = min(len(p.t) - 1, i + minutes)
        out[j] = p.c[e]
        for q in range(i + 1, e + 1):          # trong luc cho, SL goc / TP van co the bi cham (SL xet truoc)
            if p.worst[q] <= -1:
                out[j] = -1.0
                break
            if p.best[q] >= V1["tp"]:
                out[j] = V1["tp"]
                break
    return out


def execution(paths, d, R, why, idx):
    rows = [{"name": "v1 (lý tưởng)", "total_R": r2(R.sum()), "avg_R": r2(R.mean(), 3)}]
    for m in (1, 5, 15, 30):
        x = delayed(paths, R, why, idx, m)
        rows.append({"name": f"thoát sớm/thứ Sáu trễ {m} phút", "total_R": r2(x.sum()), "avg_R": r2(x.mean(), 3)})
    for hrs, name in ((NIGHT, "ngủ 0h-6h (bỏ quyết định đêm)"), (frozenset([23, *NIGHT]), "ngủ 23h-6h")):
        x, w, _ = sim(paths, {**V1, "skip_vn_hours": hrs})
        rows.append({"name": name, "total_R": r2(x.sum()), "avg_R": r2(x.mean(), 3),
                     "changed": int((np.abs(x - R) > 0.01).sum())})
    for c in (0.02, 0.05, 0.1):
        rows.append({"name": f"chi phí {c}R/lệnh", "total_R": r2(R.sum() - c * len(R)), "avg_R": r2(R.mean() - c, 3)})
    slip = R.copy()
    wh = np.array(why)
    slip[(wh == "sl") & (R <= -0.95)] -= 0.1
    slip[(wh == "sl") & (np.abs(R) < 0.05)] -= 0.05
    rows.append({"name": "trượt SL 0.1R, trượt BE 0.05R", "total_R": r2(slip.sum()), "avg_R": r2(slip.mean(), 3)})
    x, w, i2 = sim(paths, {**V1, "skip_vn_hours": NIGHT})
    x = delayed(paths, x, w, i2, 5)
    xs = x.copy()
    ww = np.array(w)
    xs[(ww == "sl") & (x <= -0.95)] -= 0.1
    xs[(ww == "sl") & (np.abs(x) < 0.05)] -= 0.05
    xs -= 0.03
    rows.append({"name": "gộp bi quan: ngủ đêm + trễ 5 phút + trượt SL + chi phí 0.03R",
                 "total_R": r2(xs.sum()), "avg_R": r2(xs.mean(), 3), "max_dd_R": r2(max_dd(xs))})
    return rows


def concurrency(d, paths, R, idx):
    t0 = np.array([p.t[0] for p in paths])
    t1 = np.array([p.t[i] for p, i in zip(paths, idx)])
    ev = sorted([(a, 1) for a in t0] + [(b, -1) for b in t1], key=lambda z: (z[0], z[1]))
    cur = mx = 0
    for _, s in ev:
        cur += s
        mx = max(mx, cur)
    order = np.argsort(t1, kind="stable")
    exit_vn = pd.to_datetime(t1) + pd.Timedelta(hours=7)
    day = pd.Series(R).groupby(exit_vn.date).sum()
    hold = (t1 - t0) / np.timedelta64(1, "h")
    return {"max_open_same_time": int(mx), "max_dd_by_exit_order": r2(max_dd(R[order])),
            "worst_day_R": r2(day.min()), "best_day_R": r2(day.max()), "days_traded": int(len(day)),
            "hold_h_median": r2(np.median(hold), 1), "hold_h_p90": r2(np.percentile(hold, 90), 1),
            "hold_h_max": r2(hold.max(), 1)}, hold


# --------------------------------------------------------------------------- #
# 9. So sanh
# --------------------------------------------------------------------------- #
def compare(paths, d, R, rng):
    alts = [("Thực tế (anh quản lý tay)", d["R"].to_numpy()),
            ("Phần V nguyên văn (bản 04/11)", sim(paths, {})[0]),
            ("Hòa vốn +0.75R, TP 2.5R, không thoát sớm", sim(paths, {"be_at": 0.75, "tp": 2.5, "false_break": False,
                                                                     "struct_break": False})[0]),
            ("Chỉ SL 1R / TP 2.5R, không quản lý", sim(paths, {"be_at": None, "tp": 2.5, "false_break": False,
                                                              "struct_break": False, "friday": False})[0]),
            ("Chỉ SL 1R / TP 2R, không quản lý", sim(paths, {"be_at": None, "tp": 2.0, "false_break": False,
                                                            "struct_break": False, "friday": False})[0])]
    out = []
    for name, x in alts:
        diff = R - x
        bs = rng.choice(diff, (20000, len(diff))).mean(1)
        out.append({"name": name, "total_R": r2(x.sum()), "avg_R": r2(x.mean(), 3), "max_dd_R": r2(max_dd(x)),
                    "full_losses": int((x <= -0.95).sum()), "v1_minus_R": r2(diff.sum()),
                    "p_v1_better": r2((bs > 0).mean(), 3)})
    return out


# --------------------------------------------------------------------------- #
# 10. So voi cach anh quan ly that, tung lenh
# --------------------------------------------------------------------------- #
CAUSES = [
    ("same", "Giống nhau (lệch ≤ 0.1R)"),
    ("tp_vs_2R", "Anh chốt quanh 2R, v1 chạy tới TP 2.5R"),
    ("held_past", "Anh giữ quá 2.5R"),
    ("be_early", "Anh dời hòa vốn sớm rồi bị quét, v1 giữ tới TP"),
    ("v1_be_stop", "v1 bị quét ở hòa vốn, anh chốt lời tay trước đó"),
    ("v1_cut_winner", "v1 thoát sớm, anh giữ và lệnh chạm TP"),
    ("friday", "v1 đóng tối thứ Sáu, anh đóng lúc khác"),
    ("pre_be", "Trước hòa vốn: anh cắt tay, v1 cắt theo quy tắc"),
]


def cause(act, v1, why, act_exit):
    if abs(v1 - act) <= 0.1:
        return "same"
    if why == "tp" and 1.5 <= act < 2.45:
        return "tp_vs_2R"
    if act > 2.5:
        return "held_past"
    if why == "tp" and abs(act) < 0.1 and act_exit == "sl":
        return "be_early"
    if why == "sl" and v1 > -0.95 and act > 0.1:
        return "v1_be_stop"
    if why in EARLY and act >= 1.5:
        return "v1_cut_winner"
    if why == "friday":
        return "friday"
    return "pre_be"


def vs_actual(d, paths, R, why, idx, rng):
    act = d["R"].to_numpy()
    t0 = np.array([p.t[0] for p in paths])
    t1 = np.array([p.t[i] for p, i in zip(paths, idx)])
    tc = pd.to_datetime(d["closed_utc"], utc=True).dt.tz_convert(None).to_numpy()
    h_v1, h_act = (t1 - t0) / np.timedelta64(1, "h"), (tc - t0) / np.timedelta64(1, "h")
    diff = R - act
    bs = rng.choice(diff, (20000, len(diff))).mean(1)
    cs = [cause(a, v, w, x) for a, v, w, x in zip(act, R, why, d["exit_type"])]
    eqa, eqv = np.cumsum(act), np.cumsum(R)
    groups = []
    for key, name in CAUSES:
        m = np.array([c == key for c in cs])
        if m.any():
            groups.append({"cause": name, "n": int(m.sum()), "actual_R": r2(act[m].sum()), "v1_R": r2(R[m].sum()),
                           "v1_minus_actual": r2(diff[m].sum()), "v1_better": int((diff[m] > 0.1).sum()),
                           "actual_better": int((diff[m] < -0.1).sum())})
    month = d["open_vn"].dt.strftime("%Y-%m")
    monthly = [{"month": k, "n": int(g.size), "actual_R": r2(act[g.index].sum()), "v1_R": r2(R[g.index].sum())}
               for k, g in month.groupby(month)]
    return {
        "metrics_actual": metrics(act), "metrics_v1": metrics(R),
        "total_diff": r2(diff.sum()), "same": int((np.abs(diff) <= 0.1).sum()),
        "v1_better": int((diff > 0.1).sum()), "actual_better": int((diff < -0.1).sum()),
        "v1_better_sum": r2(diff[diff > 0.1].sum()), "actual_better_sum": r2(-diff[diff < -0.1].sum()),
        "p_v1_better": r2((bs > 0).mean(), 3), "diff_ci90": [r2(np.percentile(bs, 5) * len(diff)),
                                                            r2(np.percentile(bs, 95) * len(diff))],
        "corr": r2(np.corrcoef(act, R)[0, 1], 3),
        "hold_h_median": {"actual": r2(np.median(h_act), 1), "v1": r2(np.median(h_v1), 1)},
        "hold_h_total": {"actual": r2(h_act.sum(), 0), "v1": r2(h_v1.sum(), 0)},
        "max_lead_v1": r2((eqv - eqa).max()), "max_lead_actual": r2((eqa - eqv).max()),
        "groups": groups, "monthly": monthly,
        "trades": [{"date": str(r.open_vn)[:16], "symbol": r.symbol, "dir": "Buy" if r.sign > 0 else "Sell",
                    "actual_R": r2(act[j]), "actual_exit": r.exit_type, "actual_h": r2(h_act[j], 1),
                    "v1_R": r2(R[j]), "v1_why": why[j], "v1_h": r2(h_v1[j], 1), "diff": r2(diff[j]),
                    "cause": dict(CAUSES)[cs[j]]} for j, r in enumerate(d.itertuples())],
    }


# --------------------------------------------------------------------------- #
# 11. SL ngan hon / TP xa hon
# --------------------------------------------------------------------------- #
def scaled(p, f):
    """SL moi = f x khoang SL goc. Doi duong gia sang R moi (1R moi = f x R cu); cac nguong v1 tinh theo R moi."""
    return bt.Path_(p.t, p.o / f, p.best / f, p.worst / f, p.c / f, p.entry, p.risk * f, p.sign)


def sl_tp(paths, d, R, why, idx, rng):
    lab = (d["open_vn"].dt.strftime("%d/%m %H:%M") + " " + d["symbol"]).to_numpy()
    # lenh cham TP 2.5R: neu khong co TP thi chay toi dau truoc khi thoat (hoa von / thu Sau / het du lieu)
    Ri, wi, ii = sim(paths, {**V1, "tp": bt.INF})
    runup = [{"trade": lab[j], "peak_R": r2(paths[j].best[:ii[j] + 1].max()), "exit_no_tp": wi[j], "R_no_tp": r2(Ri[j])}
             for j in range(len(R)) if why[j] == "tp"]
    mae_win = [{"trade": lab[j], "mae_R": r2(paths[j].worst[:idx[j] + 1].min(), 3)} for j in range(len(R)) if why[j] == "tp"]
    grid, res = [], {}
    for f in (1.0, 0.9, 0.8, 0.75, 0.7, 0.6, 0.5):
        ps = [scaled(p, f) for p in paths]
        for tp in (2.0, 2.5, 3.0, 3.5, 4.0, 5.0, "same"):
            x, w, _ = sim(ps, {**V1, "tp": 2.5 / f if tp == "same" else tp})
            res[(f, tp)] = x
            diff = x - R
            bs = rng.choice(diff, (20000, len(diff))).mean(1)
            grid.append({"sl": f, "tp": f"giữ giá ({2.5 / f:.2f})" if tp == "same" else tp, "total_R": r2(x.sum()),
                         "avg_R": r2(x.mean(), 3), "win_rate": r2((x > 0.05).mean(), 2), "tp_hits": w.count("tp"),
                         "full_losses": int((x <= -0.95).sum()), "max_dd_R": r2(max_dd(x)),
                         "open_end": w.count("open_end"), "p_better_than_v1": r2((bs > 0).mean(), 3)})
    cliff = []
    for f in (1.0, 0.95, 0.92, 0.9, 0.899, 0.89, 0.88, 0.85, 0.83, 0.8):
        ps = [scaled(p, f) for p in paths]
        cliff.append({"sl": f, "tp_2.5": r2(sim(ps, {**V1, "tp": 2.5})[0].sum()),
                      "tp_same_price": r2(sim(ps, {**V1, "tp": 2.5 / f})[0].sum()),
                      "tp_3.5": r2(sim(ps, {**V1, "tp": 3.5})[0].sum())})
    month = d["open_vn"].dt.strftime("%m").to_numpy()

    def cv(keys):
        M = np.array([res[k] for k in keys])
        oos = np.empty(len(R))
        for m in np.unique(month):
            tr = month != m
            oos[~tr] = M[int(np.argmax(M[:, tr].sum(1))), ~tr]
        return r2(oos.sum())
    keys = list(res)
    return {"tp_runup": runup, "winner_mae": mae_win, "grid": grid, "cliff": cliff,
            "cv_month": {"tp_only": cv([k for k in keys if k[0] == 1.0 and k[1] != "same"]),
                         "sl_only": cv([k for k in keys if k[1] in (2.5, "same")]), "all": cv(keys)}}


# --------------------------------------------------------------------------- #
def main():
    rng = np.random.default_rng(2026)
    d, paths = prepare()
    R, why, idx = sim(paths, V1)
    conc, hold = concurrency(d, paths, R, idx)
    months = d["open_vn"].dt.to_period("M").nunique()
    res = {
        "n_trades": len(d), "period": [str(d["open_vn"].min())[:10], str(d["open_vn"].max())[:10]],
        "trades_per_month": r2(len(d) / months, 1), "R_per_month": r2(R.sum() / months, 2),
        "metrics": metrics(R), "significance": significance(R, rng), "runs": runs_test(R),
        "monte_carlo": monte_carlo(R, rng), "ftmo": ftmo(R, rng),
        # kich ban xau: ky vong that chi 0.3R/lenh (tru deu moi lenh)
        "ftmo_if_0.3R": ftmo(R - (R.mean() - 0.3), rng),
        "monte_carlo_if_0.3R": monte_carlo(R - (R.mean() - 0.3), rng, 5000),
        "leave_top_out": leave_top_out(R), "breakdown": breakdown(d, R, why, hold),
        "one_at_a_time": one_at_a_time(paths), "be_tp_grid": be_tp_grid(paths), "ablation": ablation(paths, R),
        "overfit": overfit(paths, d, R, rng), "execution": execution(paths, d, R, why, idx),
        "concurrency": conc, "compare": compare(paths, d, R, rng),
        "random_entries": random_entries(d, R.sum(), rng),
        "vs_actual": vs_actual(d, paths, R, why, idx, rng),
        "sl_tp": sl_tp(paths, d, R, why, idx, rng),
        "trades": [{"date": str(r.open_vn)[:16], "symbol": r.symbol, "dir": "Buy" if r.sign > 0 else "Sell",
                    "R_v1": r2(R[j]), "why": why[j], "hold_h": r2(hold[j], 1), "R_actual": r2(r.R)}
                   for j, r in enumerate(d.itertuples())],
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    res = main()
    for k, v in res.items():
        if k == "trades":
            continue
        print(f"\n== {k}")
        if isinstance(v, list):
            print(pd.DataFrame(v).to_string(index=False))
        elif isinstance(v, dict) and any(isinstance(x, list) for x in v.values()):
            for kk, vv in v.items():
                print(f"-- {kk}")
                print(pd.DataFrame(vv).to_string(index=False) if isinstance(vv, list) else vv)
        else:
            print(json.dumps(v, ensure_ascii=False, indent=1) if isinstance(v, dict) else v)
    print(f"\nDa ghi {OUT}")
