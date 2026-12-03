"""
FTMO trade-history crawler + unique-trade merger (read-only).

Cach dung:
  1. Dien 'login' (so tai khoan MT) cua tung tai khoan vao accounts.json (lam 1 lan).
  2. Dan cURL (bash) cua request 'trading-journal' vao token_curl.txt
     ngay truoc khi chay (token FTMO chi song ~5 phut).
  3. python ftmo.py            -> crawl + details + merge
     python ftmo.py crawl      -> tai lich su lenh ve data/raw/
     python ftmo.py details    -> tai deals + lich su doi SL/TP ve data/details/ (co resume)
     python ftmo.py merge      -> gop lenh unique -> output/ (khong can token)
Xem README.md va CLAUDE.md.
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import shlex
import sys
import time
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent
ACCOUNTS_FILE = ROOT / "accounts.json"
CURL_FILE = ROOT / "token_curl.txt"
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "output"
TRADES_URL = "https://gw2.ftmo.com/api/v1/trading-journal/{login}"
DETAIL_URL = "https://gw2.ftmo.com/trading/v2/accounts/{server}/{login}/positions/{ticket}/"
DETAILS_DIR = ROOT / "data" / "details"
# Body bo loc trang Trading Journal gui (khong loc gi, sap xep theo gio dong lenh)
DEFAULT_BODY = '{"filters":[],"sort":[{"key":"closeAt","direction":"desc"}]}'

# Header khong gui lai (requests tu tinh, hoac gay loi)
SKIP_HEADERS = {"host", "content-length", "accept-encoding", "connection"}

# Cot tien bi bo khi phan tich y tuong
MONEY_FIELDS = {
    "realizedProfit", "netProfit", "realizedCommission", "realizedSwap",
    "volume", "hasFiles",
}


# --------------------------------------------------------------------------- #
# Token tu cURL
# --------------------------------------------------------------------------- #
def load_curl(curl_path: Path = CURL_FILE) -> tuple[dict[str, str], str | None]:
    """Doc headers + body tu cURL (bash) dan vao token_curl.txt."""
    if not curl_path.exists() or not curl_path.read_text(encoding="utf-8-sig").strip():
        sys.exit(f"[!] Chua co {curl_path.name} (hoac file rong). F12 > Network > bam 1 request gw2.ftmo.com > "
                 f"copy gia tri Authorization (Bearer eyJ...) hoac Copy as cURL (bash), dan vao file nay va LUU. "
                 f"Xem README.md muc 4.")
    text = curl_path.read_text(encoding="utf-8-sig").strip()
    if not text.lower().startswith("curl"):
        # Chi dan moi token (gia tri Authorization) cung duoc
        token = re.sub(r"^(authorization:\s*)?(bearer\s+)?", "", text, flags=re.I).strip()
        headers = {"authorization": f"Bearer {token}", "content-type": "application/json",
                   "origin": "https://trader.ftmo.com", "referer": "https://trader.ftmo.com/"}
        check_token_expiry(headers)
        return headers, DEFAULT_BODY
    text = re.sub(r"\\\r?\n", " ", text)          # bo dau noi dong '\'
    text = text.replace("$'", "'")                 # Chrome doi khi dung $'...'
    try:
        tokens = shlex.split(text)
    except ValueError as e:
        sys.exit(f"[!] Khong doc duoc cURL ({e}). Nho chon 'Copy as cURL (bash)', khong phai (cmd).")

    headers: dict[str, str] = {}
    body: str | None = None
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t in ("--data-raw", "--data", "--data-binary", "-d") and i + 1 < len(tokens):
            body = tokens[i + 1]
            i += 2
            continue
        if t in ("-H", "--header") and i + 1 < len(tokens):
            name, _, value = tokens[i + 1].partition(":")
            if name.strip().lower() not in SKIP_HEADERS:
                headers[name.strip()] = value.strip()
            i += 2
            continue
        if t in ("-b", "--cookie") and i + 1 < len(tokens):
            headers["cookie"] = tokens[i + 1]
            i += 2
            continue
        i += 1

    if not any(k.lower() in ("authorization", "cookie") for k in headers):
        sys.exit("[!] cURL khong co header 'authorization' hay 'cookie'. Hay copy lai tu request "
                 "'trading-journal' sau khi da dang nhap.")
    check_token_expiry(headers)
    return headers, body or DEFAULT_BODY


def check_token_expiry(headers: dict[str, str]) -> None:
    """Token FTMO la JWT song ~5 phut: bao truoc neu da het han (chi doc local, khong gui di dau)."""
    auth = next((v for k, v in headers.items() if k.lower() == "authorization"), "")
    parts = auth.removeprefix("Bearer ").split(".")
    if len(parts) != 3:
        return
    try:
        pad = parts[1] + "=" * (-len(parts[1]) % 4)
        exp = json.loads(base64.urlsafe_b64decode(pad))["exp"]
    except Exception:
        return
    left = exp - time.time()
    if left <= 0:
        sys.exit(f"[!] Token da het han {int(-left // 60)} phut truoc (token FTMO chi song ~5 phut). "
                 f"F5 trang FTMO, copy cURL moi vao {CURL_FILE.name} roi chay lai ngay.")
    print(f"[*] Token con han {int(left)} giay")


# --------------------------------------------------------------------------- #
# Crawl
# --------------------------------------------------------------------------- #
def load_accounts() -> list[dict]:
    accounts = json.loads(ACCOUNTS_FILE.read_text(encoding="utf-8-sig"))
    active = [a for a in accounts if a.get("enabled", True)]
    for a in active:
        if not a.get("trades_url"):
            if not a.get("login"):
                sys.exit(f"[!] Tai khoan '{a['name']}' chua co 'login' (so tai khoan MT) trong accounts.json.")
            a["trades_url"] = TRADES_URL.format(login=a["login"])
    return active


def with_page(url: str, page: int, size: int) -> str:
    parts = urlsplit(url)
    q = dict(parse_qsl(parts.query, keep_blank_values=True))
    q["page"], q["size"] = str(page), str(size)
    return urlunsplit(parts._replace(query=urlencode(q)))


def fetch_json(session, url: str, body: str | None) -> dict:
    # Chi doc du lieu. POST duy nhat duoc phep la truy van loc cua trading-journal.
    if body is not None:
        if "/trading-journal/" not in urlsplit(url).path:
            sys.exit(f"[!] Tu choi POST toi {url}: chi cho phep endpoint trading-journal.")
        r = session.post(url, data=body.encode("utf-8"), timeout=30)
    else:
        r = session.get(url, timeout=30)
    if r.status_code in (401, 403):
        sys.exit(f"[!] HTTP {r.status_code}: token het han hoac sai. "
                 f"Dan cURL moi vao {CURL_FILE.name} roi chay lai.")
    r.raise_for_status()
    return r.json()


def crawl_account(session, acc: dict, body: str | None, page_size: int, delay: float) -> list[dict]:
    items: list[dict] = []
    page, total = 1, None
    while True:
        data = fetch_json(session, with_page(acc["trades_url"], page, page_size), body)
        batch = data.get("items", [])
        items.extend(batch)
        total = data.get("pageInfo", {}).get("total", total)
        print(f"    trang {page}: +{len(batch)} lenh ({len(items)}/{total})")
        if not batch or (total is not None and len(items) >= total):
            break
        page += 1
        time.sleep(delay)
    return items


def cmd_crawl(args) -> None:
    import requests

    accounts = load_accounts()
    headers, body = load_curl()
    headers.setdefault("accept", "application/json")
    session = requests.Session()
    session.headers.update(headers)

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for acc in accounts:
        print(f"[*] {acc['name']}")
        try:
            items = crawl_account(session, acc, body, args.page_size, args.delay)
        except requests.HTTPError as e:
            if args.page_size != 10:
                print(f"    size={args.page_size} bi tu choi ({e}), thu lai voi size=10")
                items = crawl_account(session, acc, body, 10, args.delay)
            else:
                raise
        out = RAW_DIR / f"{acc['name']}.json"
        out.write_text(json.dumps({"account": acc["name"], "items": items},
                                  ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"    -> {out.relative_to(ROOT)} ({len(items)} lenh)")
        time.sleep(args.delay)


# --------------------------------------------------------------------------- #
# Chi tiet tung lenh: deals + lich su doi SL/TP (quan ly lenh)
# --------------------------------------------------------------------------- #
def cmd_details(args) -> None:
    """Tai chi tiet tung lenh. Da tai roi thi bo qua -> token het han giua chung thi chay lai tiep."""
    import requests

    accounts = load_accounts()
    headers, _ = load_curl()
    headers.pop("content-type", None)
    session = requests.Session()
    session.headers.update(headers)

    for acc in accounts:
        if not acc.get("server"):
            sys.exit(f"[!] Tai khoan '{acc['name']}' chua co 'server' (vd mt5_live4) trong accounts.json.")
        raw = RAW_DIR / f"{acc['name']}.json"
        if not raw.exists():
            sys.exit(f"[!] Chua co {raw.name}. Chay 'python ftmo.py crawl' truoc.")
        items = json.loads(raw.read_text(encoding="utf-8-sig"))["items"]
        out_dir = DETAILS_DIR / acc["name"]
        out_dir.mkdir(parents=True, exist_ok=True)
        new = 0
        for it in items:
            f = out_dir / f"{it['ticket']}.json"
            if f.exists():
                continue
            url = DETAIL_URL.format(server=acc["server"], login=acc["login"], ticket=it["ticket"])
            f.write_text(json.dumps(fetch_json(session, url, None)), encoding="utf-8")
            new += 1
            time.sleep(args.delay / 2)
        done = len(list(out_dir.glob("*.json")))
        print(f"[*] {acc['name']}: chi tiet {done}/{len(items)} lenh (moi tai {new})")


# --------------------------------------------------------------------------- #
# Merge -> unique trades
# --------------------------------------------------------------------------- #
def flatten(trade: dict, account: str) -> dict:
    row: dict = {"account": account}
    for k, v in trade.items():
        if k in MONEY_FIELDS:
            continue
        if isinstance(v, dict) and "value" in v:                  # openPrice, ...
            row[k] = v["value"]
        elif k in ("maxAdverseExcursionDetail", "maxFavorableExcursionDetail"):
            p = "mae" if "Adverse" in k else "mfe"
            v = v or {}
            row[f"{p}_pips"] = v.get("pips")
            row[f"{p}_price"] = v.get("price")
            row[f"{p}_at"] = v.get("at")
        elif isinstance(v, list):
            row[k] = ", ".join(map(str, v))
        else:
            row[k] = v
    return row


CRYPTO_METALS = {"XAUUSD", "XAGUSD", "BTCUSD", "ETHUSD", "XPTUSD", "XPDUSD"}


def pip_size(row) -> float:
    """Pip theo quy uoc FTMO (khop voi pipProfit trong du lieu): cap JPY 0.01, FX 0.0001,
    vang/chi so/crypto 1.0."""
    s = str(row["symbol"]).upper().split(".")[0]
    if "JPY" in s:
        return 0.01
    if len(s) == 6 and s.isalpha() and s not in CRYPTO_METALS:
        return 0.0001
    return 1.0


def add_trade_management(df, details_dir: Path):
    """Them cot quan ly lenh (SL/TP ban dau, so lan doi, R...) + bang lich su doi SL/TP."""
    import pandas as pd

    feats, changes = [], []
    for _, r in df.iterrows():
        f = details_dir / r["account"] / f"{r['ticket']}.json"
        if not f.exists():
            feats.append({})
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        sign = 1 if r["orderType"] == "buy" else -1
        entry, pip = r["openPrice"], pip_size(r)
        open_utc = pd.to_datetime(d["openedAt"])
        risk = lambda sl: sign * (entry - sl) / pip if sl is not None else None      # >0: con rui ro
        reward = lambda tp: sign * (tp - entry) / pip if tp is not None else None

        sl_hist = d.get("sltpChanges") or []
        first_sl = next((c for c in sl_hist if c["stopLoss"] is not None), None)
        first_tp = next((c for c in sl_hist if c["takeProfit"] is not None), None)
        be = next((c for c in sl_hist if c["stopLoss"] is not None and risk(c["stopLoss"]) <= 0), None)
        init_sl = first_sl["stopLoss"] if first_sl else r["stopLoss"]
        init_sl_pips = risk(init_sl) if init_sl else None
        final_sl, final_tp = r["stopLoss"], r["profitTarget"]
        tol = 2 * pip
        exit_type = ("sl" if final_sl and abs(r["closePrice"] - final_sl) <= tol else
                     "tp" if final_tp and abs(r["closePrice"] - final_tp) <= tol else "manual")
        mins = lambda c: round((pd.to_datetime(c["changedAt"]) - open_utc).total_seconds() / 60, 1)

        feats.append({
            "opened_utc": d["openedAt"], "closed_utc": d["closedAt"], "pip_size": pip,
            "initial_sl": init_sl, "initial_tp": first_tp["takeProfit"] if first_tp else r["profitTarget"],
            "initial_sl_pips": round(init_sl_pips, 1) if init_sl_pips else None,
            "initial_tp_pips": round(reward(first_tp["takeProfit"]), 1) if first_tp else None,
            "sl_set_after_min": mins(first_sl) if first_sl else None,
            "n_sltp_changes": len(sl_hist),
            "n_sl_changes": sum(1 for a, b in zip(sl_hist, sl_hist[1:]) if a["stopLoss"] != b["stopLoss"]),
            "n_tp_changes": sum(1 for a, b in zip(sl_hist, sl_hist[1:]) if a["takeProfit"] != b["takeProfit"]),
            "moved_to_be_after_min": mins(be) if be else None,
            "final_sl_pips": round(risk(final_sl), 1) if final_sl else None,
            "exit_type": exit_type,
            "pips_result": round(sign * (r["closePrice"] - entry) / pip, 1),
            "r_multiple": (round(sign * (r["closePrice"] - entry) / pip / init_sl_pips, 2)
                           if init_sl_pips and init_sl_pips > 0 else None),
        })
        for i, c in enumerate(sl_hist, 1):
            changes.append({
                "account": r["account"], "ticket": r["ticket"], "symbol": r["symbol"],
                "orderType": r["orderType"], "openPrice": entry, "change_no": i,
                "changed_at_utc": c["changedAt"], "min_after_open": mins(c),
                "stopLoss": c["stopLoss"], "takeProfit": c["takeProfit"],
                "sl_risk_pips": round(risk(c["stopLoss"]), 1) if c["stopLoss"] is not None else None,
                "tp_pips": round(reward(c["takeProfit"]), 1) if c["takeProfit"] is not None else None,
            })
    df = pd.concat([df.reset_index(drop=True), pd.DataFrame(feats)], axis=1)
    return df, pd.DataFrame(changes)


def cluster_trades(df, tolerance_sec: float, match_exit: bool = False):
    """Gan trade_id: cung symbol + chieu, lech gio vao lenh <= tolerance, khac tai khoan.
    match_exit=True thi bat buoc ca gio dong lenh cung lech <= tolerance."""
    import pandas as pd

    df = df.sort_values(["openedAt", "account_rank"]).reset_index(drop=True)
    clusters: list[dict] = []          # {symbol, side, open, close, accounts:set}
    ids = []
    for row in df.itertuples(index=False):
        best, best_score = None, None
        for cid in range(len(clusters) - 1, -1, -1):
            c = clusters[cid]
            if (row.openedAt - c["open"]).total_seconds() > tolerance_sec:
                break  # sorted by open time -> older clusters can't match
            if c["symbol"] != row.symbol or c["side"] != row.orderType or row.account in c["accounts"]:
                continue
            d_open = abs((row.openedAt - c["open"]).total_seconds())
            d_close = abs((row.closedAt - c["close"]).total_seconds()) if pd.notna(row.closedAt) else 0
            if d_open <= tolerance_sec and (not match_exit or d_close <= tolerance_sec):
                score = d_open + (d_close if match_exit else 0)
                if best_score is None or score < best_score:
                    best, best_score = cid, score
        if best is None:
            clusters.append({"symbol": row.symbol, "side": row.orderType, "open": row.openedAt,
                             "close": row.closedAt, "accounts": {row.account}})
            best = len(clusters) - 1
        else:
            clusters[best]["accounts"].add(row.account)
        ids.append(best + 1)
    df["trade_id"] = ids
    return df


def build_unique(raw_dir: Path, account_order: list[str], tolerance_min: float, match_exit: bool = False):
    import pandas as pd

    rows = []
    for f in sorted(raw_dir.glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8-sig"))
        acc = data.get("account", f.stem)
        if account_order and acc not in account_order:
            continue
        rows += [flatten(t, acc) for t in data.get("items", [])]
    if not rows:
        sys.exit(f"[!] Khong co du lieu trong {raw_dir}. Chay 'python ftmo.py crawl' truoc.")

    df = pd.DataFrame(rows)
    df["openedAt"] = pd.to_datetime(df["openedAt"])
    df["closedAt"] = pd.to_datetime(df["closedAt"])
    rank = {a: i for i, a in enumerate(account_order)} if account_order else {}
    df["account_rank"] = df["account"].map(lambda a: rank.get(a, 99))
    df, sltp = add_trade_management(df, raw_dir.parent / "details")
    df = cluster_trades(df, tolerance_min * 60, match_exit)
    if not sltp.empty:
        sltp = sltp.merge(df[["account", "ticket", "trade_id"]], on=["account", "ticket"])
        sltp = sltp[["trade_id"] + [c for c in sltp.columns if c != "trade_id"]]

    g = df.groupby("trade_id")
    meta = pd.DataFrame({
        "accounts": g["account"].agg(lambda s: ", ".join(sorted(s))),
        "n_accounts": g["account"].nunique(),
        "tickets": g.apply(lambda x: ", ".join(f"{a}:{t}" for a, t in zip(x["account"], x["ticket"])),
                           include_groups=False),
        "max_open_diff_sec": g["openedAt"].agg(lambda s: (s.max() - s.min()).total_seconds()),
        "max_close_diff_min": g["closedAt"].agg(lambda s: round((s.max() - s.min()).total_seconds() / 60, 1)),
    })
    # Cung diem vao nhung moi tai khoan thoat lenh khac gio -> danh dau de xem rieng
    meta["exit_differs"] = meta["max_close_diff_min"] > tolerance_min
    canon = (df.sort_values(["trade_id", "account_rank"])
               .drop_duplicates("trade_id")
               .set_index("trade_id")
               .drop(columns=["account_rank"])
               .rename(columns={"account": "source_account", "ticket": "source_ticket"}))
    unique = canon.join(meta).reset_index().sort_values("openedAt")
    all_trades = df.drop(columns=["account_rank"]).sort_values(["trade_id", "account"])
    return unique, all_trades, sltp


def cmd_merge(args) -> None:
    import pandas as pd

    order = [a["name"] for a in json.loads(ACCOUNTS_FILE.read_text(encoding="utf-8-sig"))
             if a.get("enabled", True)] if ACCOUNTS_FILE.exists() else []
    unique, all_trades, sltp = build_unique(Path(args.raw_dir), order, args.tolerance_min, args.match_exit)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    xlsx = out_dir / "ftmo_unique_trades.xlsx"
    with pd.ExcelWriter(xlsx) as w:
        unique.to_excel(w, sheet_name="unique_trades", index=False)
        all_trades.to_excel(w, sheet_name="all_trades", index=False)
        if not sltp.empty:
            sltp.to_excel(w, sheet_name="sltp_changes", index=False)
    if not sltp.empty:
        print(f"[*] Quan ly lenh: {len(sltp)} lan doi SL/TP")
    unique.to_csv(out_dir / "ftmo_unique_trades.csv", index=False, encoding="utf-8-sig")

    print(f"[*] {len(all_trades)} lenh tu {all_trades['account'].nunique()} tai khoan "
          f"-> {len(unique)} lenh unique "
          f"({unique['openedAt'].min():%Y-%m-%d} -> {unique['openedAt'].max():%Y-%m-%d})")
    print(unique.groupby("accounts").size().rename("so_lenh").to_string())
    print(f"[*] Da ghi {xlsx} va ftmo_unique_trades.csv")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", nargs="?", default="all", choices=["all", "crawl", "details", "merge"])
    p.add_argument("--page-size", type=int, default=100, help="so lenh moi trang khi crawl")
    p.add_argument("--delay", type=float, default=0.7, help="nghi giua cac request (giay)")
    p.add_argument("--tolerance-min", type=float, default=10,
                   help="lech gio vao lenh toi da (phut) de coi la cung 1 lenh")
    p.add_argument("--match-exit", action="store_true",
                   help="chi ghep khi ca gio dong lenh cung lech <= tolerance (mac dinh: ghep theo diem vao)")
    p.add_argument("--raw-dir", default=str(RAW_DIR))
    p.add_argument("--out-dir", default=str(OUT_DIR))
    args = p.parse_args()

    if args.command in ("all", "crawl"):
        cmd_crawl(args)
    if args.command in ("all", "details"):
        cmd_details(args)
    if args.command in ("all", "merge"):
        cmd_merge(args)


if __name__ == "__main__":
    main()
