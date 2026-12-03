"""
Backtest quan ly lenh tren nen M1 that (data/candles/, tai bang `python ftmo.py candles`).

Moi lenh giu nguyen DIEM VAO + SL ban dau that; chi thay CACH QUAN LY (BE, TP, trailing, thoat theo gio)
roi chay lai tung phut. Don vi R (rui ro ban dau), khong dung tien.

Quy uoc mo phong (than trong):
- Gia thoat theo dung phia: lenh Buy dong theo BID, lenh Sell dong theo ASK -> da tinh spread.
- Bat dau tu nen M1 SAU phut vao lenh (khong biet gia trong phut vao di truoc hay sau luc khop).
- Trong 1 nen ma cham ca SL lan TP -> tinh la cham SL truoc (bi dem vao 'ambiguous').
- Nen mo cua vuot qua SL/TP (gap, cuoi tuan) -> khop o gia mo cua.
- Doi SL (BE, trailing) chi co hieu luc tu nen KE TIEP sau nen kich hoat.
- Het du lieu (--after-hours, mac dinh 72h sau gio dong lenh that) ma chua cham gi -> dong o gia cuoi ('open_end').

  python backtest.py            -> in bang ket qua (analyze.py goi run() va dua vao bao cao)
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
CANDLES_DIR = ROOT / "data" / "candles"
XLSX = ROOT / "output" / "ftmo_unique_trades.xlsx"
INF = float("inf")


# --------------------------------------------------------------------------- #
# Du lieu: nen M1 cua 1 lenh, doi sang "khong gian R" (1 = +1R loi, -1 = cham SL goc)
# --------------------------------------------------------------------------- #
@dataclass
class Path_:
    t: np.ndarray        # thoi diem dau nen (UTC, datetime64)
    o: np.ndarray        # gia mo cua, tinh bang R
    best: np.ndarray     # diem co loi nhat trong nen (R)
    worst: np.ndarray    # diem bat loi nhat trong nen (R)
    c: np.ndarray        # gia dong cua (R)
    entry: float
    risk: float
    sign: int


def load_path(tr) -> Path_ | None:
    f = CANDLES_DIR / tr.source_account / f"{tr.source_ticket}.json"
    if not f.exists() or not (tr.risk_px > 0):
        return None
    d = json.loads(f.read_text(encoding="utf-8"))
    side = "BID" if tr.sign > 0 else "ASK"            # Buy dong o BID, Sell dong o ASK
    rows = d["candles"].get(side) or d["candles"]["BID"]
    a = pd.DataFrame(rows, columns=d["columns"])
    a["t"] = pd.to_datetime(a["timestamp"], utc=True)
    a = a[a["t"] > pd.Timestamp(tr.opened_utc).floor("min")]   # tu nen sau phut vao lenh
    if a.empty:
        return None
    k = tr.sign / tr.risk_px
    o, h, l, c = (k * (a[x].to_numpy() - tr.openPrice) for x in ("open", "high", "low", "close"))
    best, worst = (h, l) if tr.sign > 0 else (l, h)
    return Path_(a["t"].dt.tz_convert(None).to_numpy(), o, best, worst, c, tr.openPrice, tr.risk_px, tr.sign)


def utc64(x) -> np.datetime64:
    """Moc thoi gian bat ky -> datetime64 UTC khong mui gio (de so voi Path_.t)."""
    return pd.Timestamp(x).tz_convert("UTC").tz_localize(None).to_datetime64()


def to_R(tr, price):
    return np.nan if pd.isna(price) else tr.sign * (price - tr.openPrice) / tr.risk_px


# --------------------------------------------------------------------------- #
# Dong co mo phong
# --------------------------------------------------------------------------- #
def simulate(p: Path_, *, tp: float = INF, sl: float = -1.0, be_at: float | None = None, be_lock: float = 0.0,
             trail: tuple[float, float] | None = None, time_stop: tuple[float, float] | None = None,
             schedule: list[tuple[np.datetime64, float, float]] | None = None,
             force_exit: np.datetime64 | None = None) -> dict:
    """Chay lenh qua tung nen M1 trong khong gian R.
    tp/sl: muc TP/SL (R). be_at: dat +x R thi doi SL ve be_lock. trail=(bat dau, khoang cach).
    time_stop=(so gio, R toi thieu): het so gio ma dinh cao nhat chua toi R toi thieu -> dong.
    schedule: [(thoi diem, sl_R, tp_R)] = phat lai lich su doi SL/TP that. force_exit: dong o thoi diem nay."""
    s, t = sl, tp
    peak = -INF
    ambiguous = False
    t0 = p.t[0]
    j = 0
    for i in range(len(p.t)):
        if force_exit is not None and p.t[i] > force_exit:
            return {"R": p.o[i], "i": i, "why": "manual", "amb": ambiguous}
        if schedule is not None:
            while j < len(schedule) and schedule[j][0] < p.t[i]:
                s = schedule[j][1] if not np.isnan(schedule[j][1]) else -INF
                t = schedule[j][2] if not np.isnan(schedule[j][2]) else INF
                j += 1
        o, b, w = p.o[i], p.best[i], p.worst[i]
        if o <= s:
            return {"R": o, "i": i, "why": "sl", "amb": ambiguous}
        if o >= t:
            return {"R": o, "i": i, "why": "tp", "amb": ambiguous}
        hit_sl, hit_tp = w <= s, b >= t
        if hit_sl:
            return {"R": s, "i": i, "why": "sl", "amb": ambiguous or hit_tp}
        if hit_tp:
            return {"R": t, "i": i, "why": "tp", "amb": ambiguous}
        peak = max(peak, b)
        if be_at is not None and peak >= be_at:
            s = max(s, be_lock)
        if trail is not None and peak >= trail[0]:
            s = max(s, peak - trail[1])
        if time_stop is not None and peak < time_stop[1] and \
                (p.t[i] - t0) / np.timedelta64(1, "h") >= time_stop[0]:
            return {"R": p.c[i], "i": i, "why": "time", "amb": ambiguous}
    return {"R": p.c[-1], "i": len(p.t) - 1, "why": "open_end", "amb": ambiguous}


# --------------------------------------------------------------------------- #
# Bo quy tac can thu
# --------------------------------------------------------------------------- #
def rules() -> list[tuple[str, str, dict]]:
    """(nhom, ten, tham so). 'tp': 'plan' = TP ban dau anh dat."""
    out = [("Đối chứng", "Đặt SL/TP ban đầu rồi để yên", {"tp": "plan"})]
    for x in [0.5, 0.75, 1.0, 1.5]:
        out.append(("Dời SL về hòa vốn", f"Hòa vốn khi đạt +{x:g}R, giữ TP ban đầu", {"tp": "plan", "be_at": x}))
    for k in [1, 1.5, 2, 2.5, 3, 4]:
        out.append(("TP cố định", f"TP {k:g}R, không dời SL", {"tp": k}))
    for x in [0.5, 1.0]:
        for k in [2, 3, 4]:
            out.append(("TP cố định + hòa vốn", f"TP {k:g}R, hòa vốn ở +{x:g}R", {"tp": k, "be_at": x}))
    for st, ds in [(1, 1), (1, 0.5), (1.5, 1), (2, 1)]:
        out.append(("Trailing stop", f"Từ +{st:g}R kéo SL cách đỉnh {ds:g}R, không TP", {"trail": (st, ds)}))
    for h, m in [(2, 0.5), (4, 0.5), (8, 0.5), (4, 1.0)]:
        out.append(("Thoát theo thời gian", f"Sau {h}h chưa chạm +{m:g}R thì đóng, giữ TP ban đầu",
                    {"tp": "plan", "time_stop": (h, m)}))
    return out


def grid_axes():
    return [None, 0.5, 0.75, 1.0, 1.5], ["plan", 1.5, 2, 3, 4, INF]


def _stats(r: np.ndarray) -> dict:
    r = r[~np.isnan(r)]
    w, l = r[r > 0.05], r[r < -0.05]
    return {"n": int(len(r)), "total_R": round(float(r.sum()), 2), "avg_R": round(float(r.mean()), 3),
            "win_rate": round(len(w) / len(r), 3), "be_rate": round(float(((r >= -0.05) & (r <= 0.05)).mean()), 3),
            "loss_rate": round(len(l) / len(r), 3),
            "profit_factor": round(float(w.sum() / -l.sum()), 2) if l.sum() < 0 else None,
            "max_dd_R": round(float((np.cumsum(r) - np.maximum.accumulate(np.maximum(np.cumsum(r), 0))).min()), 2)}


def _vs_actual(sim: np.ndarray, act: np.ndarray, rng) -> dict:
    diff = sim - act
    bs = rng.choice(diff, (5000, len(diff))).mean(1)
    return {"diff_total_R": round(float(diff.sum()), 2), "changed": int((np.abs(diff) > 0.05).sum()),
            "better": int((diff > 0.05).sum()), "worse": int((diff < -0.05).sum()),
            "p_better": round(float((bs > 0).mean()), 3)}


def run(d: pd.DataFrame) -> dict | None:
    """d: bang lenh tu analyze.load() (co sign, risk_px, R, initial_tp, opened_utc, closed_utc, ...)."""
    d = d.dropna(subset=["R", "risk_px"]).reset_index(drop=True)
    paths = {r.trade_id: load_path(r) for r in d.itertuples()}
    d = d[d["trade_id"].map(lambda k: paths[k] is not None)].reset_index(drop=True)
    if d.empty:
        return None
    act = d["R"].to_numpy()
    rng = np.random.default_rng(11)

    # ---- 1. Kiem chung: phat lai dung lich su doi SL/TP + gio dong tay that ----
    s = pd.read_excel(XLSX, sheet_name="sltp_changes")
    s["t"] = pd.to_datetime(s["changed_at_utc"], utc=True)
    rep, rows, no_manual, scheds = [], [], [], {}
    for r in d.itertuples():
        ch = s[(s["account"] == r.source_account) & (s["ticket"] == r.source_ticket)].sort_values("t")
        if ch.empty:  # SL/TP dat ngay luc vao lenh
            sched = [(utc64(r.opened_utc), to_R(r, r.initial_sl), to_R(r, r.initial_tp))]
        else:
            sched = [(utc64(c.t), to_R(r, c.stopLoss), to_R(r, c.takeProfit)) for c in ch.itertuples()]
        close = utc64(r.closed_utc)
        p = paths[r.trade_id]
        x = simulate(p, schedule=sched, force_exit=close)
        rep.append(x["R"])
        # neu khong dong tay: giu nguyen SL/TP dang dat luc dong, cho den khi cham
        y = simulate(p, schedule=sched) if r.exit_type == "manual" else x
        no_manual.append(y["R"] if r.exit_type == "manual" else r.R)
        scheds[r.trade_id] = y
        exit_t = p.t[x["i"]]
        rows.append({"actual_exit": r.exit_type, "sim_exit": x["why"],
                     "dt_min": float((exit_t - close) / np.timedelta64(1, "m")), "dR": x["R"] - r.R})
    v = pd.DataFrame(rows)
    auto = v[v["actual_exit"].isin(["sl", "tp"])]
    validation = {
        "n": int(len(v)), "total_R_actual": round(float(act.sum()), 2), "total_R_replay": round(float(np.sum(rep)), 2),
        "median_abs_dR": round(float(v["dR"].abs().median()), 3),
        "within_0_1R": int((v["dR"].abs() <= 0.1).sum()),
        "auto_exits": int(len(auto)),
        "auto_exits_matched": int(((auto["sim_exit"] == auto["actual_exit"]) & (auto["dt_min"].abs() <= 2)).sum()),
        "manual_exits": int((v["actual_exit"] == "manual").sum()),
        "early_stop": int(((v["actual_exit"] == "manual") & (v["sim_exit"] != "manual")).sum()),
    }

    # ---- 2. Cac quy tac ----
    def params_for(r, prm):
        prm = dict(prm)
        if prm.get("tp") == "plan":
            prm["tp"] = to_R(r, r.initial_tp) if not pd.isna(r.initial_tp) else INF
        return prm

    def apply(prm) -> tuple[np.ndarray, dict]:
        res = [simulate(paths[r.trade_id], **params_for(r, prm)) for r in d.itertuples()]
        R = np.array([x["R"] for x in res], dtype=float)
        why = pd.Series([x["why"] for x in res]).value_counts().to_dict()
        hold = np.array([(paths[r.trade_id].t[x["i"]] - paths[r.trade_id].t[0]) / np.timedelta64(1, "h")
                         for r, x in zip(d.itertuples(), res)])
        return R, {"exits": why, "ambiguous": int(sum(x["amb"] for x in res)),
                   "open_end": int(why.get("open_end", 0)), "hold_h_median": round(float(np.median(hold)), 1)}

    out_rules = [{"group": "Đối chứng", "name": "Thực tế (anh tự quản lý)", **_stats(act),
                  "diff_total_R": 0.0, "changed": 0, "better": 0, "worse": 0, "p_better": None,
                  "exits": d["exit_type"].value_counts().to_dict(), "ambiguous": 0, "open_end": 0,
                  "hold_h_median": round(float(d["hold_h"].median()), 1)}]
    per_trade = {}
    nm = np.array(no_manual, dtype=float)
    why = pd.Series([scheds[k]["why"] for k in d["trade_id"]]).where(d["exit_type"].eq("manual").values, "auto")
    out_rules.append({"group": "Đối chứng", "name": "Không đóng tay: giữ SL/TP đang đặt lúc đóng", **_stats(nm),
                      **_vs_actual(nm, act, rng), "exits": why.value_counts().to_dict(), "ambiguous": 0,
                      "open_end": int((why == "open_end").sum()), "hold_h_median": None})
    per_trade["Không đóng tay: giữ SL/TP đang đặt lúc đóng"] = nm
    for grp, name, prm in rules():
        R, meta = apply(prm)
        per_trade[name] = R
        out_rules.append({"group": grp, "name": name, **_stats(R), **_vs_actual(R, act, rng), **meta})

    # ---- 3. Luoi BE x TP ----
    bes, tps = grid_axes()
    grid = []
    for be in bes:
        for tp in tps:
            prm = {"tp": tp} | ({"be_at": be} if be is not None else {})
            R, meta = apply(prm)
            grid.append({"be_at": be, "tp": "plan" if tp == "plan" else (None if tp == INF else tp),
                         "total_R": round(float(R.sum()), 2), "avg_R": round(float(R.mean()), 3),
                         "win_rate": _stats(R)["win_rate"], "open_end": meta["open_end"]})

    # ---- 4. Tiem nang that cua diem vao (khong quan ly gi, chi SL goc) ----
    mx = []
    for r in d.itertuples():
        p = paths[r.trade_id]
        hit = np.nonzero(p.worst <= -1)[0]
        end = hit[0] if len(hit) else len(p.t)
        mx.append(float(p.best[:end].max()) if end > 0 else 0.0)  # dinh cao nhat truoc khi cham SL goc
    mx = np.array(mx)
    potential = {f"reach_{k:g}R": round(float((mx >= k).mean()), 3) for k in [0.5, 1, 1.5, 2, 3, 4, 5]}
    potential["median_R"] = round(float(np.median(mx)), 2)

    best = max(out_rules[1:], key=lambda x: x["total_R"])
    # nen sau gio dong that keo dai bao lau (gio) -> bao cao ghi dung khung du lieu
    post = [float((paths[r.trade_id].t[-1] - utc64(r.closed_utc)) / np.timedelta64(1, "h")) for r in d.itertuples()]
    return {"n": int(len(d)), "validation": validation, "rules": out_rules, "grid": grid,
            "potential": potential, "best_rule": best["name"],
            "post_close_h": {"median": round(float(np.median(post)), 1), "min": round(float(np.min(post)), 1)},
            "trades": [{"date": str(r.open_vn.date()), "symbol": r.symbol, "side": r.orderType,
                        "R": round(float(r.R), 2), "max_before_sl": round(float(m), 2),
                        **{k: round(float(v[i]), 2) for k, v in per_trade.items()
                           if k in (best["name"], "Đặt SL/TP ban đầu rồi để yên")}}
                       for i, (r, m) in enumerate(zip(d.itertuples(), mx))]}


if __name__ == "__main__":
    import sys

    import analyze

    sys.stdout.reconfigure(encoding="utf-8")

    res = run(analyze.load())
    pd.set_option("display.width", 220)
    print("== Kiem chung (phat lai quan ly that):", res["validation"])
    cols = ["group", "name", "n", "total_R", "avg_R", "win_rate", "be_rate", "profit_factor", "max_dd_R",
            "diff_total_R", "better", "worse", "p_better", "ambiguous", "open_end", "hold_h_median"]
    print(pd.DataFrame(res["rules"])[cols].to_string(index=False))
    g = pd.DataFrame(res["grid"]).pivot(index="be_at", columns="tp", values="total_R")
    print("\n== Luoi tong R (hang: hoa von o +xR, cot: TP)\n", g.to_string())
    print("\n== Tiem nang diem vao (dinh cao nhat truoc khi cham SL goc):", res["potential"])
