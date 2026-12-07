"""
Phan tich y tuong giao dich tu output/ftmo_unique_trades.xlsx (don vi R, khong dung tien).

  python analyze.py            -> in tom tat + ghi output/analysis.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
XLSX = ROOT / "output" / "ftmo_unique_trades.xlsx"
OUT = ROOT / "output" / "analysis.json"
VN_OFFSET = pd.Timedelta(hours=7)


# Tu thang 5/2026 nguoi dung moi co trading rules that su -> mac dinh bo lenh truoc do.
DEFAULT_START = "2026-05-01"


def load(start: str | None = DEFAULT_START) -> pd.DataFrame:
    u = pd.read_excel(XLSX, sheet_name="unique_trades")
    u["sign"] = np.where(u["orderType"] == "buy", 1, -1)
    risk_px = u["sign"] * (u["openPrice"] - u["initial_sl"])               # rui ro ban dau theo gia
    # SL = 0 nghia la khong dat SL (3 lenh BTCUSD vao nham, dong sau vai giay) -> khong tinh duoc R, loai ra
    u["risk_px"] = risk_px.where((risk_px > 0) & (u["initial_sl"] > 0))
    u["R"] = u["sign"] * (u["closePrice"] - u["openPrice"]) / u["risk_px"]
    u["mfe_R"] = u["sign"] * (u["mfe_price"] - u["openPrice"]) / u["risk_px"]
    u["mae_R"] = u["sign"] * (u["mae_price"] - u["openPrice"]) / u["risk_px"]
    u["tp_R"] = u["sign"] * (u["initial_tp"] - u["openPrice"]) / u["risk_px"]
    u["open_vn"] = pd.to_datetime(u["opened_utc"]).dt.tz_convert(None) + VN_OFFSET
    u["hour_vn"] = u["open_vn"].dt.hour
    u["weekday"] = u["open_vn"].dt.day_name()
    u["month"] = u["open_vn"].dt.to_period("M").astype(str)
    u["hold_h"] = u["duration"] / 3600
    u["mfe_at_utc"] = pd.to_datetime(u["mfe_at"], utc=True)
    u["mae_at_utc"] = pd.to_datetime(u["mae_at"], utc=True)
    if start:
        u = u[u["open_vn"] >= pd.Timestamp(start)]
    return u.sort_values("open_vn").reset_index(drop=True)


def stats(r: pd.Series) -> dict:
    r = r.dropna()
    if r.empty:
        return {"n": 0}
    wins, losses = r[r > 0.05], r[r < -0.05]
    gross_loss = -losses.sum()
    return {
        "n": int(len(r)),
        "win_rate": round(len(wins) / len(r), 3),
        "be_rate": round(((r >= -0.05) & (r <= 0.05)).mean(), 3),
        "loss_rate": round(len(losses) / len(r), 3),
        "avg_R": round(r.mean(), 3),
        "median_R": round(r.median(), 3),
        "total_R": round(r.sum(), 2),
        "avg_win_R": round(wins.mean(), 2) if len(wins) else None,
        "avg_loss_R": round(losses.mean(), 2) if len(losses) else None,
        "profit_factor": round(wins.sum() / gross_loss, 2) if gross_loss > 0 else None,
    }


def max_streak(r: pd.Series, losing=True) -> int:
    best = cur = 0
    for x in r.dropna():
        hit = x < -0.05 if losing else x > 0.05
        cur = cur + 1 if hit else 0
        best = max(best, cur)
    return best


def max_drawdown_R(r: pd.Series) -> float:
    eq = r.fillna(0).cumsum()
    return round((eq - eq.cummax()).min(), 2)


def group(u: pd.DataFrame, col: str) -> list[dict]:
    rows = []
    for k, g in u.groupby(col, sort=True, observed=True):
        rows.append({col: str(k), **stats(g["R"])})
    return rows


def deep(d: pd.DataFrame) -> dict:
    """Phan tich sau: duong di SL/TP, thoi diem MAE/MFE, tan suat giao dich, do tin cay, Monte Carlo."""
    out: dict = {}
    d = d.reset_index(drop=True)
    s = pd.read_excel(XLSX, sheet_name="sltp_changes")
    s = s.merge(d[["trade_id", "source_account", "source_ticket", "risk_px", "sign"]],
                left_on=["trade_id", "account", "ticket"], right_on=["trade_id", "source_account", "source_ticket"])
    s["slR"] = s["sign"] * (s["openPrice"] - s["stopLoss"]) / s["risk_px"]     # 1 = SL goc, 0 = BE, <0 = khoa lai
    s["tpR"] = s["sign"] * (s["takeProfit"] - s["openPrice"]) / s["risk_px"]
    g = s.groupby("trade_id")
    first = lambda x: x.dropna().iloc[0] if x.notna().any() else np.nan
    last = lambda x: x.dropna().iloc[-1] if x.notna().any() else np.nan
    f = pd.DataFrame({"min_sl": g["slR"].min(), "tp_first": g["tpR"].apply(first), "tp_last": g["tpR"].apply(last)})
    d = d.merge(f, left_on="trade_id", right_index=True, how="left")

    d["sl_path"] = pd.cut(d["min_sl"], [-99, -0.01, 0.05, 0.95, 99],
                          labels=["Khóa lãi", "Về hòa vốn", "Thu hẹp SL", "Giữ SL gốc"])
    out["sl_path"] = group(d, "sl_path")
    d["tp_move"] = np.select([d["tp_last"] > d["tp_first"] + 0.05, d["tp_last"] < d["tp_first"] - 0.05],
                             ["Dời TP xa hơn", "Kéo TP gần lại"], "Giữ TP")
    out["tp_move"] = group(d, "tp_move")

    op = pd.to_datetime(d["opened_utc"], utc=True)
    d["t_mfe"] = (d["mfe_at_utc"] - op).dt.total_seconds() / 3600
    d["t_mae"] = (d["mae_at_utc"] - op).dt.total_seconds() / 3600
    d["res"] = np.where(d["R"] > 0.05, "Thắng", np.where(d["R"] < -0.05, "Thua", "Hòa"))
    tm = d.groupby("res").agg(n=("R", "size"), t_mae_h=("t_mae", "median"), t_mfe_h=("t_mfe", "median"),
                              hold_h=("hold_h", "median"), mfe_R=("mfe_R", "median"), mae_R=("mae_R", "median"),
                              mae_first=("mae_at_utc", lambda x: (x < d.loc[x.index, "mfe_at_utc"]).mean()))
    out["timing"] = [{"res": k, **{c: round(float(v), 2) for c, v in r.items()}} for k, r in tm.iterrows()]
    w, L = d[d["R"] > 0.05], d[d["R"] < -0.05]
    out["exit"] = {"win_capture_median": round((w["R"] / w["mfe_R"]).median(), 2),
                   "win_giveback_median": round((w["mfe_R"] - w["R"]).median(), 2),
                   "loss_near_worst": int(((L["R"] - L["mae_R"]) < 0.1).sum()), "loss_n": int(len(L))}
    e = d[(d["mae_R"] <= -0.5) & (d["t_mae"] <= 3)]
    out["early_heat"] = {"n": int(len(e)), "total_R": round(e["R"].sum(), 2), "wins": int((e["R"] > 0.05).sum())}

    # tan suat
    day = d["open_vn"].dt.date
    d["per_day"] = day.map(day.value_counts()).clip(upper=3).map({1: "1 lệnh", 2: "2 lệnh", 3: "3+ lệnh"})
    out["per_day"] = group(d, "per_day")
    wk = d["open_vn"].dt.strftime("%G-%V")
    d["per_week"] = wk.map(wk.value_counts()).map(lambda n: "1–2 lệnh" if n <= 2 else "3 lệnh" if n == 3 else "4+ lệnh")
    out["per_week"] = group(d, "per_week")
    prev = d["R"].shift()
    d["after"] = np.where(prev > 0.05, "Sau lệnh thắng", np.where(prev < -0.05, "Sau lệnh thua", "Sau lệnh hòa"))
    out["after"] = group(d.iloc[1:], "after")
    cl = pd.to_datetime(d["closed_utc"], utc=True)
    d["weekend"] = np.where([(c - o).days >= 2 or c.weekday() < o.weekday() for o, c in zip(op, cl)],
                            "Giữ qua cuối tuần", "Đóng trong tuần")
    out["weekend"] = group(d, "weekend")
    out["rolling10"] = [{"i": int(i) + 1, "date": str(d["open_vn"].iloc[i].date()), "v": round(v, 3)}
                        for i, v in d["R"].rolling(10).mean().items() if not np.isnan(v)]

    # do tin cay + Monte Carlo theo luat FTMO (muc tieu +10%, thua toi da -10% von goc)
    R0 = d["R"].values
    rng = np.random.default_rng(7)
    bs = rng.choice(R0, (20000, len(R0))).mean(1)
    out["confidence"] = {"mean": round(R0.mean(), 3), "ci90": [round(x, 3) for x in np.percentile(bs, [5, 95])],
                         "p_positive": round((bs > 0).mean(), 3),
                         "t": round(R0.mean() / (R0.std(ddof=1) / np.sqrt(len(R0))), 2)}
    months = max((d["open_vn"].max() - d["open_vn"].min()).days / 30.4, 1)
    tpm = len(R0) / months
    out["trades_per_month"] = round(tpm, 1)
    lo = out["confidence"]["ci90"][0]
    mc = []
    for scen, R in [("Cơ sở", R0), ("Thận trọng", R0 - (R0.mean() - lo))]:
        for risk in [0.5, 1, 1.5, 2]:
            c = np.cumsum(rng.choice(R, (20000, 400)) * risk, 1)
            ht = np.where((c >= 10).any(1), (c >= 10).argmax(1), 10**9)
            hl = np.where((c <= -10).any(1), (c <= -10).argmax(1), 10**9)
            ok = ht < hl
            m = int(round(tpm * 12))
            c12 = c[:, :m]
            dd = (c12 - np.maximum.accumulate(np.maximum(c12, 0), 1)).min(1)
            mc.append({"scenario": scen, "avg_R": round(R.mean(), 2), "risk": risk, "p_pass": round(ok.mean(), 3),
                       "trades_to_pass": int(np.median(ht[ok]) + 1) if ok.any() else None,
                       "year_pct": round(R.mean() * risk * m, 1),
                       "p_hit_minus10": round((c12.min(1) <= -10).mean(), 3),
                       "dd_median": round(np.median(dd), 1), "dd_worst5": round(np.percentile(dd, 5), 1)})
    out["monte_carlo"] = mc
    return out


def clean(o):
    """numpy -> python, NaN -> None de ghi JSON hop le."""
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, list):
        return [clean(v) for v in o]
    if hasattr(o, "item"):
        o = o.item()
    if isinstance(o, float) and np.isnan(o):
        return None
    return o


def main() -> None:
    import argparse
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--from", dest="start", default=DEFAULT_START,
                   help=f"chi phan tich lenh vao tu ngay nay (gio VN), mac dinh {DEFAULT_START}; 'all' = tat ca")
    a = p.parse_args()
    start = None if a.start == "all" else a.start
    u = load(start)
    d = u.dropna(subset=["R"])
    res: dict = {}
    res["overall"] = {**stats(d["R"]), "max_loss_streak": max_streak(d["R"]),
                      "max_win_streak": max_streak(d["R"], losing=False),
                      "max_dd_R": max_drawdown_R(d["R"]),
                      "n_total": int(len(u)), "n_no_sl": int(u["R"].isna().sum()), "start": start,
                      "first": str(u["open_vn"].min().date()), "last": str(u["open_vn"].max().date())}
    if start:  # giai doan truoc khi co trading rules, de so sanh
        b = load(None)
        b = b[b["open_vn"] < pd.Timestamp(start)].dropna(subset=["R"])
        res["before"] = {**stats(b["R"]), "first": str(b["open_vn"].min().date()) if len(b) else None,
                         "last": str(b["open_vn"].max().date()) if len(b) else None,
                         "max_dd_R": max_drawdown_R(b["R"])}
    res["by_symbol"] = group(d, "symbol")
    res["by_side"] = group(d, "orderType")
    res["by_hour_vn"] = group(d, "hour_vn")
    res["by_weekday"] = group(d, "weekday")
    res["by_month"] = group(d, "month")
    res["by_exit"] = group(d, "exit_type")
    d = d.assign(be=np.where(d["moved_to_be_after_min"].notna(), "moved_to_BE", "no_BE"))
    res["by_be"] = group(d, "be")
    d = d.assign(hold=pd.cut(d["hold_h"], [0, 1, 4, 12, 24, 72, 1e9],
                             labels=["<1h", "1-4h", "4-12h", "12-24h", "1-3d", ">3d"]))
    res["by_hold"] = group(d, "hold")
    d = d.assign(rr=pd.cut(d["tp_R"], [0, 1.5, 2.5, 3.5, 1e9], labels=["<1.5", "1.5-2.5", "2.5-3.5", ">3.5"]))
    res["by_planned_rr"] = group(d, "rr")

    # MFE/MAE
    m = d.dropna(subset=["mfe_R", "mae_R"])
    res["mfe"] = {f"reach_{k}R": round((m.mfe_R >= k).mean(), 3) for k in [0.5, 1, 1.5, 2, 3]}
    res["mfe"]["median_mfe_R"] = round(m.mfe_R.median(), 2)
    res["mfe"]["median_giveback_R_winners"] = round((m.mfe_R - m.R)[m.R > 0.05].median(), 2)
    res["mfe"]["losers_that_reached_1R"] = int(((m.R < -0.05) & (m.mfe_R >= 1)).sum())
    res["mfe"]["be_trades_that_reached_1R"] = int(((m.R.abs() <= 0.05) & (m.mfe_R >= 1)).sum())
    w = m[m.R > 0.05]
    res["mae_winners"] = {f"pct_mae_better_than_-{k}R": round((w.mae_R > -k).mean(), 3) for k in [0.25, 0.5, 0.75]}
    res["mae_winners"]["median_mae_R"] = round(w.mae_R.median(), 2)
    L = m[m.R < -0.05]
    res["losers"] = {"n": int(len(L)), "median_R": round(L.R.median(), 2),
                     "cut_manual": int((L.exit_type == "manual").sum()),
                     "cut_manual_avg_R": round(L[L.exit_type == "manual"].R.mean(), 2),
                     "mfe_ge_0.3R": int((L.mfe_R >= 0.3).sum()), "mfe_ge_0.5R": int((L.mfe_R >= 0.5).sum())}
    d = d.assign(session=pd.cut(d["hour_vn"], [-1, 5, 13, 19, 23],
                                labels=["0-5h", "6-13h", "14-19h", "20-23h"]))
    res["by_session"] = group(d, "session")
    res["by_symbol_side"] = [{"symbol": s, "side": t, **stats(g["R"])}
                             for (s, t), g in d.groupby(["symbol", "orderType"])]
    res["source_accounts"] = d["source_account"].value_counts().to_dict()
    res["deep"] = deep(d)
    import backtest  # backtest quan ly lenh tren nen M1 (can data/candles/, tai bang `python ftmo.py candles`)
    res["backtest"] = backtest.run(d)
    res["planned_rr_median"] = round(d["tp_R"].median(), 2)
    res["tp_hit_rate"] = round((d["mfe_R"] >= d["tp_R"]).mean(), 3)
    res["sl_set_after_min_median"] = round(d["sl_set_after_min"].median(), 1)
    res["be_after_min_median"] = round(d["moved_to_be_after_min"].median(), 1)
    res["hold_h_median"] = round(d["hold_h"].median(), 1)

    # chuoi cho bieu do
    res["series"] = {
        "trades": [
            {"date": str(r.open_vn.date()), "symbol": r.symbol, "side": r.orderType,
             "R": round(r.R, 2), "mfe_R": None if pd.isna(r.mfe_R) else round(r.mfe_R, 2),
             "mae_R": None if pd.isna(r.mae_R) else round(r.mae_R, 2),
             "tp_R": None if pd.isna(r.tp_R) else round(r.tp_R, 2),
             "exit": r.exit_type, "be": r.be, "hour_vn": int(r.hour_vn), "hold_h": round(r.hold_h, 1)}
            for r in d.itertuples()
        ],
    }
    res = clean(res)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    tpl = ROOT / "report_template.html"
    if tpl.exists():
        html = tpl.read_text(encoding="utf-8").replace("/*DATA*/null", json.dumps(res, ensure_ascii=False, default=str))
        (ROOT / "output" / "report.html").write_text(html, encoding="utf-8")
        print("[*] Ghi output/report.html")

    pd.set_option("display.width", 200)
    for k, v in res.items():
        if k in ("series", "backtest"):
            continue
        print(f"\n== {k}")
        print(pd.DataFrame(v).to_string(index=False) if isinstance(v, list) else v)
    print(f"\n[*] Ghi {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
