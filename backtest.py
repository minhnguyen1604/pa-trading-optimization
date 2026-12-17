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
    spread: float = 0.0  # spread trung vi (ASK - BID) tinh bang R, dung cho lenh nhoi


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
    spread = 0.0
    if d["candles"].get("ASK") and d["candles"].get("BID"):
        ask, bid = (pd.DataFrame(d["candles"][x], columns=d["columns"]) for x in ("ASK", "BID"))
        m = ask.merge(bid, on="timestamp", suffixes=("_a", "_b"))
        spread = float(np.median(m["close_a"] - m["close_b"])) / tr.risk_px if len(m) else 0.0
    return Path_(a["t"].dt.tz_convert(None).to_numpy(), o, best, worst, c, tr.openPrice, tr.risk_px, tr.sign,
                 spread)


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


# --------------------------------------------------------------------------- #
# Phan V (bo quy tac 04/11/2026) mo phong nguyen van, va cac phuong an thay the
# --------------------------------------------------------------------------- #
# Dinh nghia cu the (Phan V con mo ho, cac dinh nghia nay de nguoi dung duyet):
# - Moi kiem tra thoat som xet tren nen H1 dung tu M1 (moc gio tron UTC = moc gio tron cua server).
#   Lenh vao giua gio -> nen H1 dau tien chi gom cac phut sau khi vao lenh.
# - Khong gian R: "len" = co loi cho lenh (Sell da lat dau), nen 1 dinh nghia dung cho ca Buy lan Sell.
# - Nen nhan chim nguoc chieu: nen di nguoc chieu lenh, than bao trum than nen truoc (>= / <=).
#   engulf="strict": them dieu kien nen truoc phai cung chieu lenh (nhan chim kinh dien).
# - Dinh/day (fractal, k nen moi ben): dinh H1 cao hon k nen truoc va khong thap hon k nen sau; xac nhan khi nen thu k sau dong.
#   k=1 = fractal 3 nen (xac nhan khi nen thu 3 dong), k=2 = fractal 5 nen (Bill Williams).
# - Pha vo gia (chi khi SL chua o hoa von): nen "rau" co dinh >= +0.1R, vuot dinh gan nhat nhung dong cua
#   khong vuot qua; nen H1 ke tiep la nhan chim nguoc chieu -> dong o gia dong nen do.
#   fb_level="fractal": dinh gan nhat = fractal da xac nhan gan nhat; "runmax" = dinh cao nhat cac nen H1 truoc.
#   Chi co 1 gio nen truoc khi vao lenh, nen dinh hinh thanh TRUOC khi vao lenh gan nhu khong thay duoc.
# - Gay cau truc (chi khi SL chua o hoa von): tu luc vao lenh chua cham +0.1R, da bi day toi <= -0.5R,
#   da co nen nhan chim nguoc chieu, va nen H1 dong cua vuot day gan nhat hinh thanh sau khi vao lenh -> cat.
# - Dong moi lenh truoc 22h thu Sau gio VN (= 15:00 UTC thu Sau) -> dong o gia mo nen M1 dau tien tu 15:00 UTC.
# - Tin do: KHONG mo phong (chua co lich tin).
ALLOWED = ("XAUUSD", "BTCUSD", "USDJPY")   # Phan VI
# v1 (07/12/2026): hoa von +0.75R, TP 2.5R, dong toi thu Sau; cat gay cau truc xet tu luc vao lenh toi khi ve hoa von
# (bo dieu kien "chua tung lai +0.1R"), dinh/day = fractal 3 nen (k=1); da lai >= +0.3R ma nen H1 dong cua
# <= entry (truoc khi ve hoa von) thi dong. Bo quy tac Phan VI "lenh thu 2 trong ngay chi khi lenh 1 da hoa von".
# 10/12/2026: lai +2R thi doi SL len +0.9R (lock_at / lock_to).
V1_NAME = ("v1: hòa vốn +0.75R, lãi +2R dời SL lên +0.9R, TP 2.5R, cắt gãy cấu trúc (fractal 3 nến), "
           "lãi ≥+0.3R rồi H1 đóng dưới entry thì đóng")
V1 = {"be_at": 0.75, "tp": 2.5, "sb_peak": INF, "k": 1, "re_at": 0.3, "re_level": 0.0, "re_mode": "h1",
      "lock_at": 2.0, "lock_to": 0.9}
# v2 (16/12/2026) = v1 + nhoi 1 lenh: lenh dung cung chieu o +1.25R, khoi luong 0.5 lot goc, SL = entry goc,
# TP = TP goc; hai lenh dong cung luc theo luat v1 (cung doi SL len +0.9R khi cham +2R). v1 giu nguyen.
V2_NAME = "v2: v1 + nhồi 0.5 lot ở +1.25R (SL ở entry gốc, chung TP/SL với lệnh gốc)"
V2 = {**V1, "add_at": 1.25, "add_f": 0.5}
# v3 (17/12/2026) = v2 nhung lenh nhoi bang dung khoi luong lenh goc (1.0 lot goc). Rui ro lenh nhoi 1.25R:
# cham +1.25R roi quay ve entry thi ca vi the -1.25R (te hon cham SL goc).
V3_NAME = "v3: v1 + nhồi 1.0 lot ở +1.25R (SL ở entry gốc, chung TP/SL với lệnh gốc)"
V3 = {**V1, "add_at": 1.25, "add_f": 1.0}


def _h1(p: Path_):
    """Gom M1 -> H1. Tra ve (chi so M1 cuoi moi nen H1, o, h, l, c) trong khong gian R."""
    hr = p.t.astype("datetime64[h]")
    last = np.nonzero(np.r_[hr[1:] != hr[:-1], True])[0]
    first = np.r_[0, last[:-1] + 1]
    h = np.array([p.best[a:b + 1].max() for a, b in zip(first, last)])
    l = np.array([p.worst[a:b + 1].min() for a, b in zip(first, last)])
    return last, p.o[first], h, l, p.c[last]


def _friday_cutoff(t0: np.datetime64) -> np.datetime64:
    """Moc 15:00 UTC thu Sau dau tien sau t0 (= 22h thu Sau gio VN)."""
    ts = pd.Timestamp(t0)
    c = (ts.normalize() + pd.Timedelta(days=(4 - ts.weekday()) % 7) + pd.Timedelta(hours=15))
    if c <= ts:
        c += pd.Timedelta(days=7)
    return c.to_datetime64()


def simulate_v(p: Path_, *, tp: float = 2.0, be_at: float | None = 0.5, be_lock: float = 0.0,
               false_break: bool = True, struct_break: bool = True, friday: bool = True, sl: float = -1.0,
               k: int = 2, fb_level: str = "fractal", engulf: str = "body", sb_peak: float = 0.1,
               re_at: float | None = None, re_level: float = 0.0, re_mode: str = "h1",
               lock_at: float | None = None, lock_to: float = 0.0,
               add_at: float | None = None, add_f: float = 0.0,
               skip_vn_hours: frozenset | None = None, trace: list | None = None) -> dict:
    """Phan V: TP co dinh, SL goc -1R, doi SL ve be_lock khi cham be_at (hieu luc tu nen M1 ke tiep),
    2 kieu thoat som tren H1 khi SL chua doi, dong truoc 22h thu Sau gio VN.
    sb_peak: cat gay cau truc chi khi dinh tu luc vao lenh < sb_peak (Phan V: 0.1R; INF = toi khi doi SL).
    re_at: "lai roi quay ve entry thi dong" (chi khi SL chua ve hoa von): da lai >= re_at R ma gia quay ve <= re_level R.
      re_mode="h1": dong khi nen H1 DONG CUA <= re_level (dong o gia dong nen); "touch": cham la dong (= dat SL o re_level).
    lock_at: da lai >= lock_at R thi doi SL len lock_to R (hieu luc tu nen M1 ke tiep, giong doi hoa von).
    skip_vn_hours: gio VN (0-23) cua thoi diem dong nen H1 ma nguoi giao dich dang ngu -> khong xet thoat som o nen do.
    add_at: nhoi lenh dung cung chieu khi gia cham add_at R (khop o add_at, hoac o gia mo cua neu gap qua), khoi luong
      add_f x lenh goc, tinh them spread p.spread. Lenh nhoi dong cung luc, cung gia voi lenh goc. Trong 1 nen vua cham
      muc nhoi vua cham SL -> coi nhu da khop roi moi cham SL (than trong). Khi co add_at: "R" = tong 2 lenh,
      "R_base" = lenh goc, "R_add" = lenh nhoi (tinh theo R cua lenh goc).
    trace: truyen 1 list vao thi ghi lai su kien de phat lai (dashboard): moi nen H1 dong cua 1 dong "h1"
      (dinh/day, nhan chim, trang thai cac luat), cac moc cham R ("touch"), doi SL ("sl"), khop lenh nhoi ("add"),
      dong lenh ("exit"). Chi ghi, khong doi ket qua."""
    last, ho, hh, hl, hc = _h1(p)
    is_last = np.full(len(p.t), -1)
    is_last[last] = np.arange(len(last))
    cutoff = _friday_cutoff(p.t[0]) if friday else None
    s, peak, worst, moved = sl, -INF, INF, False
    eng_seen, fb_pending = False, False
    sw_hi, sw_lo = None, None              # dinh / day fractal da xac nhan gan nhat (R)
    amb = False
    add_px = None                          # gia khop lenh nhoi (R), None = chua khop

    def fin(d, trig_px=None):
        if add_at is not None:
            px = add_px if add_px is not None else trig_px
            d["R_base"] = d["R"]
            d["R_add"] = add_f * (d["R"] - px - p.spread) if px is not None else 0.0
            d["R"] = d["R_base"] + d["R_add"]
            if trace is not None and px is not None and add_px is None:
                trace.append({"ev": "add", "i": d["i"], "px": float(px)})
        if trace is not None:
            trace.append({"ev": "exit", "i": d["i"], "why": d["why"], "R": float(d["R"]), "sl": float(s),
                          "R_base": float(d.get("R_base", d["R"])), "R_add": float(d.get("R_add", 0.0))})
        return d

    levels = [x for x in (0.1, 0.3, 0.5, be_at, add_at, lock_at) if x is not None]
    hit = set()
    sw_hi_j = sw_lo_j = None

    def against_engulf(j):                 # nen j nhan chim nguoc chieu nen j-1
        if j < 1 or not (hc[j] < ho[j]):
            return False
        if engulf == "strict" and not (hc[j - 1] > ho[j - 1]):
            return False
        return ho[j] >= max(ho[j - 1], hc[j - 1]) and hc[j] <= min(ho[j - 1], hc[j - 1])

    for i in range(len(p.t)):
        if cutoff is not None and p.t[i] >= cutoff:
            return fin({"R": p.o[i], "i": i, "why": "friday", "amb": amb})
        o, b, w = p.o[i], p.best[i], p.worst[i]
        trig = max(add_at, o) if add_at is not None and add_px is None and b >= add_at else None
        if o <= s:
            return fin({"R": o, "i": i, "why": "sl", "amb": amb})
        if o >= tp:
            return fin({"R": o, "i": i, "why": "tp", "amb": amb}, trig)
        if w <= s:
            return fin({"R": s, "i": i, "why": "sl", "amb": amb or b >= tp}, trig)
        if b >= tp:
            return fin({"R": tp, "i": i, "why": "tp", "amb": amb}, trig)
        if trig is not None:
            add_px = trig
            if trace is not None:
                trace.append({"ev": "add", "i": i, "px": float(trig)})
        peak, worst = max(peak, b), min(worst, w)
        s_old = s
        if be_at is not None and peak >= be_at and not moved:
            s, moved = max(s, be_lock), True
        if lock_at is not None and peak >= lock_at:
            s, moved = max(s, lock_to), True
        if re_at is not None and re_mode == "touch" and peak >= re_at and not moved:
            s = max(s, re_level)
        if trace is not None:
            for lv in levels:
                if lv not in hit and peak >= lv:
                    hit.add(lv)
                    trace.append({"ev": "touch", "i": i, "lv": float(lv)})
            if "-0.5" not in hit and worst <= -0.5:
                hit.add("-0.5")
                trace.append({"ev": "touch", "i": i, "lv": -0.5})
            if s != s_old:
                trace.append({"ev": "sl", "i": i, "sl": float(s)})
        j = is_last[i]
        if j < 0:
            continue
        # ---- dong nen H1 thu j ----
        # cap nhat dinh/day fractal: nen j-k vua duoc xac nhan
        m = j - k
        if m >= 0:
            left_h, right_h = hh[max(0, m - k):m], hh[m + 1:j + 1]
            left_l, right_l = hl[max(0, m - k):m], hl[m + 1:j + 1]
            if m >= k and (left_h < hh[m]).all() and (right_h <= hh[m]).all():
                sw_hi, sw_hi_j = hh[m], m
            if m >= k and (left_l > hl[m]).all() and (right_l >= hl[m]).all():
                sw_lo, sw_lo_j = hl[m], m
        eng = against_engulf(j)
        eng_seen = eng_seen or eng
        snap = None
        if trace is not None:
            short = None
            if j >= 1 and hc[j] < ho[j]:
                short = float(max(0.0, max(ho[j - 1], hc[j - 1]) - ho[j]) + max(0.0, hc[j] - min(ho[j - 1], hc[j - 1])))
            snap = {"ev": "h1", "i": i, "j": int(j), "o": float(ho[j]), "h": float(hh[j]), "l": float(hl[j]),
                    "c": float(hc[j]), "peak": float(peak), "worst": float(worst), "sl": float(s), "moved": moved,
                    "sw_hi": None if sw_hi is None else float(sw_hi), "sw_hi_j": sw_hi_j,
                    "sw_lo": None if sw_lo is None else float(sw_lo), "sw_lo_j": sw_lo_j,
                    "eng": bool(eng), "eng_short": short, "eng_seen": bool(eng_seen),
                    "fb_prev": bool(fb_pending), "fb_new": False, "fb_level": None,
                    "add_px": None if add_px is None else float(add_px)}
            trace.append(snap)
        if moved:
            fb_pending = False
            continue
        # dang ngu: bo qua quyet dinh o nen H1 dong cua vao cac gio VN nay (gio dong nen = phut cuoi + 1 phut, UTC+7)
        if skip_vn_hours is not None and (int(p.t[i].astype("datetime64[h]").astype(int)) + 8) % 24 in skip_vn_hours:
            continue
        if false_break:
            if fb_pending and eng:
                return fin({"R": hc[j], "i": i, "why": "false_break", "amb": amb})
            level = sw_hi if fb_level == "fractal" else (hh[:j].max() if j > 0 else None)
            fb_pending = (level is not None and peak < 0.5 and hh[j] >= 0.1 and hh[j] > level and hc[j] <= level)
            if snap is not None:
                snap["fb_new"], snap["fb_level"] = bool(fb_pending), None if level is None else float(level)
        if re_at is not None and re_mode == "h1" and peak >= re_at and hc[j] <= re_level:
            return fin({"R": hc[j], "i": i, "why": "back_to_entry", "amb": amb})
        if struct_break and peak < sb_peak and worst <= -0.5 and eng_seen and sw_lo is not None and hc[j] < sw_lo:
            return fin({"R": hc[j], "i": i, "why": "struct_break", "amb": amb})
    return fin({"R": p.c[-1], "i": len(p.t) - 1, "why": "open_end", "amb": amb})


def part5_variants() -> list[tuple[str, dict]]:
    return [
        ("Phần V nguyên văn", {}),
        ("Phần V, bỏ 2 kiểu thoát sớm", {"false_break": False, "struct_break": False}),
        ("Phần V, chỉ cắt gãy cấu trúc", {"false_break": False}),
        ("Phần V, chỉ thoát phá vỡ giả", {"struct_break": False}),
        ("Phần V, không đóng tối thứ Sáu", {"friday": False}),
        ("Phần V, cắt gãy cấu trúc kể cả đã chạm +0.1R", {"sb_peak": 0.5}),
        ("Không dời hòa vốn (giữ thoát sớm)", {"be_at": None}),
        ("Hòa vốn ở +0.75R", {"be_at": 0.75}),
        ("Hòa vốn ở +1R", {"be_at": 1.0}),
        ("Ở +0.5R dời SL lên −0.5R", {"be_lock": -0.5}),
        ("Ở +0.75R dời SL lên −0.5R", {"be_at": 0.75, "be_lock": -0.5}),
        ("Không dời, không thoát sớm (chỉ TP 2R / SL)", {"be_at": None, "false_break": False,
                                                          "struct_break": False}),
        ("Hòa vốn +0.75R, TP 2.5R", {"be_at": 0.75, "tp": 2.5}),
        # Ban de xuat cho v1 (nguoi dung chot 07/12/2026): bo dieu kien "chua tung lai +0.1R" cua gay cau truc
        (V1_NAME, V1),
        (V2_NAME, V2),
    ]


def part5_sensitivity() -> list[tuple[str, dict]]:
    """Doi dinh nghia cac cho mo ho -> xem ket qua Phan V nhay bao nhieu."""
    return [(f"fractal {2 * k + 1} nến, đỉnh={lv}, nhấn chìm={e}", {"k": k, "fb_level": lv, "engulf": e})
            for k in (1, 2, 3) for lv in ("fractal", "runmax") for e in ("body", "strict")]


def run_part5(d: pd.DataFrame) -> dict | None:
    d = d.dropna(subset=["R", "risk_px"]).reset_index(drop=True)
    paths = {r.trade_id: load_path(r) for r in d.itertuples()}
    d = d[d["trade_id"].map(lambda k: paths[k] is not None)].reset_index(drop=True)
    if d.empty:
        return None
    rng = np.random.default_rng(7)
    act = d["R"].to_numpy()
    allowed = d["symbol"].isin(ALLOWED).to_numpy()

    def apply(prm):
        res = [simulate_v(paths[r.trade_id], **prm) for r in d.itertuples()]
        return np.array([x["R"] for x in res], float), [x["why"] for x in res]

    base, base_why = apply({})
    out, per = [], {}
    for name, prm in part5_variants():
        R, why = apply(prm)
        per[name] = (R, why)
        diff = R - base
        bs = rng.choice(diff, (5000, len(diff))).mean(1)
        top = int(np.argmax(np.abs(diff)))
        out.append({"name": name, **_stats(R),
                    "allowed_R": round(float(R[allowed].sum()), 2),
                    "vs_part5": round(float(diff.sum()), 2),
                    "vs_part5_wo_top": round(float(diff.sum() - diff[top]), 2),
                    "p_better": round(float((bs > 0).mean()), 3) if np.abs(diff).sum() > 0 else None,
                    "exits": pd.Series(why).value_counts().to_dict()})
    sens = []
    for name, prm in part5_sensitivity():
        R, why = apply(prm)
        sens.append({"name": name, "total_R": round(float(R.sum()), 2),
                     "allowed_R": round(float(R[allowed].sum()), 2),
                     "false_break": why.count("false_break"), "struct_break": why.count("struct_break")})
    # tung lenh bi thoat som: neu khong thoat som thi ra sao
    noearly, _ = per["Phần V, bỏ 2 kiểu thoát sớm"]
    early = [{"date": str(r.open_vn)[:16], "symbol": r.symbol, "side": r.orderType, "why": base_why[i],
              "R_part5": round(float(base[i]), 2), "R_no_early": round(float(noearly[i]), 2),
              "R_actual": round(float(r.R), 2)}
             for i, r in enumerate(d.itertuples()) if base_why[i] in ("false_break", "struct_break")]
    return {"n": int(len(d)), "n_allowed": int(allowed.sum()), "actual_R": round(float(act.sum()), 2),
            "actual_allowed_R": round(float(act[allowed].sum()), 2), "variants": out,
            "sensitivity": sens, "early_exits": early,
            "trades": [{"date": str(r.open_vn)[:16], "symbol": r.symbol, "side": r.orderType,
                        "R_actual": round(float(r.R), 2), "R_part5": round(float(base[i]), 2), "why": base_why[i]}
                       for i, r in enumerate(d.itertuples())]}


if __name__ == "__main__":
    import sys

    import analyze

    sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 240)
    pd.set_option("display.max_colwidth", 60)
    if "--part5" in sys.argv:
        r5 = run_part5(analyze.load())
        print(f"== Phan V: {r5['n']} lenh ({r5['n_allowed']} lenh ma duoc phep). "
              f"Thuc te: {r5['actual_R']}R (ma duoc phep {r5['actual_allowed_R']}R)")
        v = pd.DataFrame(r5["variants"])
        print(v[["name", "total_R", "avg_R", "win_rate", "be_rate", "loss_rate", "max_dd_R", "allowed_R",
                 "vs_part5", "vs_part5_wo_top", "p_better"]].to_string(index=False))
        print("\n== Cach thoat:")
        for x in r5["variants"]:
            print(f"  {x['name']}: {x['exits']}")
        print("\n== Do nhay theo dinh nghia (Phan V nguyen van):")
        print(pd.DataFrame(r5["sensitivity"]).to_string(index=False))
        print("\n== Lenh bi thoat som theo Phan V:")
        print(pd.DataFrame(r5["early_exits"]).to_string(index=False))
        print("\n== Tung lenh:")
        print(pd.DataFrame(r5["trades"]).to_string(index=False))
        sys.exit()

    res = run(analyze.load())
    pd.set_option("display.width", 220)
    print("== Kiem chung (phat lai quan ly that):", res["validation"])
    cols = ["group", "name", "n", "total_R", "avg_R", "win_rate", "be_rate", "profit_factor", "max_dd_R",
            "diff_total_R", "better", "worse", "p_better", "ambiguous", "open_end", "hold_h_median"]
    print(pd.DataFrame(res["rules"])[cols].to_string(index=False))
    g = pd.DataFrame(res["grid"]).pivot(index="be_at", columns="tp", values="total_R")
    print("\n== Luoi tong R (hang: hoa von o +xR, cot: TP)\n", g.to_string())
    print("\n== Tiem nang diem vao (dinh cao nhat truoc khi cham SL goc):", res["potential"])
