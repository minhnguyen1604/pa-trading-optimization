# pa-trading-optimization: FTMO trade crawler

Công cụ tải toàn bộ lịch sử lệnh và dữ liệu quản lý lệnh (lịch sử dời SL/TP) từ các tài khoản FTMO.
Sau đó gộp các lệnh trùng nhau giữa nhiều tài khoản thành **một danh sách lệnh unique**, dùng để **phân tích ý tưởng giao dịch**.
Kết quả **không chứa cột tiền**: không có profit, commission, swap hay volume.

> Phạm vi hiện tại: chỉ phân tích ý tưởng, trên 3 tài khoản trong `accounts.json`.
> Theo dõi lãi/lỗ là một dự án riêng, chưa làm.

---

## 1. Cách hoạt động

FTMO không có API công khai. Trang `trader.ftmo.com` lấy dữ liệu từ API nội bộ `gw2.ftmo.com`, dùng một token đăng nhập (JWT, dạng `Bearer eyJ...`).
Script mượn chính token đó: anh copy token từ F12 của trình duyệt và dán vào file `token_curl.txt`.
Cách này giống công cụ The5er làm trước đây.

- Token gắn với **hồ sơ đăng nhập FTMO**, không gắn với từng tài khoản giao dịch. Một token đọc được mọi tài khoản trong hồ sơ.
- Token **chỉ sống khoảng 5 phút**, nên lấy token xong phải chạy ngay.
- Script **chỉ đọc**. Chỉ có 1 request POST là truy vấn tìm kiếm lịch sử lệnh, và script tự chặn mọi POST tới địa chỉ khác.

```
token_curl.txt ──► crawl   ──► data/raw/<tài khoản>.json        (lịch sử lệnh)
               └─► details ──► data/details/<tài khoản>/<ticket>.json  (deals + dời SL/TP)
                   merge   ──► output/ftmo_unique_trades.xlsx / .csv
               └─► candles ──► data/candles/<tài khoản>/<ticket>.json  (nến M1 BID + ASK quanh mỗi lệnh unique)

analyze.py (+ backtest.py) ──► output/analysis.json + output/report.html   (không cần token)
```

---

## 2. Cài đặt trên máy mới

Cần **Python ≥ 3.10** và **git**.

```powershell
git clone <URL-repo> pa-trading-optimization
cd pa-trading-optimization
python -m pip install -r requirements.txt
```

Các thư viện cần có: `requests`, `pandas` (≥ 2.2), `openpyxl`.

Repo **có sẵn** dữ liệu đã tải (`data/`) và kết quả (`output/`) tính đến 03/12/2026. Sau khi clone, anh mở ngay được `output/ftmo_unique_trades.xlsx`, hoặc chạy `python ftmo.py merge` mà **không cần token**.
Chỉ cần token khi muốn tải dữ liệu mới từ FTMO (mục 4).
Repo **không chứa** token: `token_curl.txt` nằm trong `.gitignore`.

---

## 3. Cấu hình tài khoản: `accounts.json`

```json
[
  { "name": "10k_passed", "login": 541144114, "server": "mt5_live4", "enabled": true },
  { "name": "100k",       "login": 541341662, "server": "mt5_live4", "enabled": true },
  { "name": "10k_live",   "login": 521120983, "server": "mt5_live2", "enabled": true }
]
```

| Trường | Ý nghĩa |
|---|---|
| `name` | Tên tự đặt. Dùng làm tên file dữ liệu và hiện trong kết quả. |
| `login` | Số tài khoản MetaTrader, hiện trên trader.ftmo.com ở mục "Account MetriX <login>". |
| `server` | Server MT5 của tài khoản, ví dụ `mt5_live4`. Cách tìm xem bên dưới. |
| `enabled` | Đặt `false` để bỏ tài khoản khỏi lần chạy và khỏi phân tích. |

**Thứ tự trong file có ý nghĩa.** Khi một lệnh có ở nhiều tài khoản, dữ liệu của tài khoản **đứng trước** được chọn làm bản chính, gồm giá vào/ra, SL/TP và cách thoát lệnh.

**Thêm tài khoản mới:**
1. Trên trader.ftmo.com, mở MetriX của tài khoản, vào "Giao dịch đã đóng", rồi bấm vào một lệnh để mở biểu đồ lệnh.
2. F12 → Network, tìm request `.../trading/v2/accounts/<server>/<login>/positions/...`. Đoạn `<server>` trong URL chính là `server` cần điền.
3. Thêm một dòng mới vào `accounts.json`.

---

## 4. Chạy

### Bước 1: lấy token (làm mỗi lần chạy)

1. Đăng nhập trader.ftmo.com, mở **Account MetriX** của một tài khoản bất kỳ.
2. Nhấn F12, vào tab **Network**, chọn lọc **Fetch/XHR**, rồi nhấn **F5**.
3. Bấm vào một request bất kỳ tới `gw2.ftmo.com`, ví dụ `521120983?page=1&size=10` hoặc `balance-curve?limit=100`.
4. Lấy token theo **một trong hai cách**:
   - Tab **Headers** → *Request Headers*: copy giá trị **Authorization** (`Bearer eyJ...`).
   - Hoặc chuột phải vào request → **Copy → Copy as cURL (bash)**. Không chọn bản *cmd*.
5. Dán vào file `token_curl.txt` ở thư mục gốc dự án rồi lưu lại:
   ```powershell
   notepad token_curl.txt
   ```

> ⚠️ `token_curl.txt` chứa token, họ tên và email trong hồ sơ FTMO. **Không commit, không gửi cho ai, không dán vào chat.**

### Bước 2: chạy ngay, trong vòng 5 phút

```powershell
python ftmo.py
```

Nếu chạy đúng, kết quả in ra sẽ giống thế này:

```
[*] Token con han 248 giay
[*] 10k_passed
    trang 1: +85 lenh (85/85)
...
[*] 10k_passed: chi tiet 85/85 lenh (moi tai 85)
...
[*] Quan ly lenh: 479 lan doi SL/TP
[*] 133 lenh tu 3 tai khoan -> 103 lenh unique (2026-02-16 -> 2026-11-30)
```

### Các lệnh con

| Lệnh | Cần token? | Việc làm |
|---|---|---|
| `python ftmo.py` | có | Chạy cả 4 bước `crawl` → `details` → `merge` → `candles` |
| `python ftmo.py crawl` | có | Tải lịch sử lệnh của từng tài khoản vào `data/raw/`. Lần nào cũng tải lại toàn bộ. |
| `python ftmo.py details` | có | Tải chi tiết từng lệnh vào `data/details/`. **Lệnh nào đã có thì bỏ qua**, nên nếu token hết hạn giữa chừng thì dán token mới và chạy lại để làm tiếp. |
| `python ftmo.py merge` | không | Gộp và xuất Excel/CSV từ dữ liệu đã tải |
| `python ftmo.py candles` | có | Tải nến 1 phút (giá BID và ASK) cho từng lệnh unique, từ 1 giờ trước khi vào lệnh tới 72 giờ sau khi đóng. Mặc định chỉ tải lệnh từ 01/05/2026. **Lệnh nào đã đủ thì bỏ qua; file cũ ngắn hơn (ví dụ tải trước với 24 giờ) thì chỉ tải thêm phần còn thiếu rồi nối vào.** 49 lệnh cần khoảng 290 request, nên thường phải dán token 2 lần. Cần chạy `merge` trước. |
| `python analyze.py` | không | Phân tích + backtest quản lý lệnh trên nến M1 → `output/analysis.json` và `output/report.html` |

Các tham số:

| Tham số | Mặc định | Ý nghĩa |
|---|---|---|
| `--tolerance-min N` | 10 | Giờ vào lệnh lệch nhau tối đa N phút thì coi là cùng 1 lệnh |
| `--match-exit` | tắt | Chỉ ghép khi **cả giờ đóng lệnh** cũng lệch không quá N phút |
| `--page-size N` | 100 | Số lệnh mỗi trang khi crawl. Nếu bị từ chối, script tự hạ xuống 10. |
| `--delay S` | 0.7 | Thời gian nghỉ giữa các request, tính bằng giây (`details`/`candles` nghỉ một nửa) |
| `--candles-from D` | 2026-05-01 | `candles`: chỉ tải cho lệnh vào từ ngày D (giờ VN). `all` = mọi lệnh |
| `--after-hours H` | 72 | `candles`: tải tới H giờ sau giờ đóng lệnh, để thử các quy tắc giữ lệnh lâu hơn |
| `--before-min N` | 60 | `candles`: tải từ N phút trước giờ vào lệnh |
| `--sides` | `BID,ASK` | `candles`: Buy chạm SL/TP theo BID, Sell theo ASK, nên cần cả hai |
| `--htf` | (trống) | `candles`: tải thêm khung lớn để xem bối cảnh trước điểm vào, ví dụ `H1:14,H4:60,D:365` (khung:số ngày nhìn lại). Giá trị `bucketSize` của khung lớn chưa được kiểm chứng; script tự dò. |

### Lỗi thường gặp

| Thông báo | Cách xử lý |
|---|---|
| `Chua co token_curl.txt` | File chưa có hoặc rỗng. Dán token vào và **nhớ lưu file**. |
| `Token da het han ...` | Token quá 5 phút. F5 trang FTMO, copy token mới rồi chạy lại ngay. |
| `HTTP 401/403` | Token sai hoặc hết hạn, xử lý như trên. |
| `Khong doc duoc cURL` | Đã chọn "Copy as cURL (**cmd**)". Phải chọn bản **bash**, hoặc chỉ dán mỗi `Bearer eyJ...`. |
| `chua co 'server'` | Thiếu `server` trong `accounts.json`. Xem mục 3. |
| 404 ở bước details | Sai `server` của tài khoản đó. |

---

## 5. Kết quả: `output/ftmo_unique_trades.xlsx`

### Sheet `unique_trades`: mỗi lệnh unique 1 dòng

**Thông tin lệnh** (lấy từ tài khoản ưu tiên, xem mục 3):

| Cột | Ý nghĩa |
|---|---|
| `trade_id` | Mã lệnh sau khi gộp |
| `source_account`, `source_ticket` | Tài khoản và ticket được chọn làm bản chính |
| `openedAt`, `closedAt` | Giờ mở/đóng theo **giờ server FTMO** (UTC+2 mùa đông, UTC+3 mùa hè) |
| `opened_utc`, `closed_utc` | Giờ mở/đóng theo **UTC**, chính xác đến mili giây |
| `orderType`, `symbol` | Chiều lệnh (buy/sell) và mã giao dịch |
| `openPrice`, `closePrice` | Giá vào, giá ra |
| `stopLoss`, `profitTarget` | SL/TP **cuối cùng**, tức lúc đóng lệnh. Không phải SL ban đầu. |
| `duration` | Thời gian giữ lệnh, tính bằng giây |
| `pipProfit`, `stopLossPip`, `takeProfitPip` | Số pip do FTMO tính. ⚠️ `pipProfit` **sai với nhiều lệnh FX cũ**, nên dùng `pips_result`. |
| `mae_*`, `mfe_*` | Lệnh từng âm sâu nhất (MAE) và dương cao nhất (MFE): số pip, giá, thời điểm |
| `notes`, `tags` | Ghi chú và nhãn trên FTMO |

**Quản lý lệnh** (tính từ lịch sử dời SL/TP):

| Cột | Ý nghĩa |
|---|---|
| `pip_size` | Kích thước 1 pip: JPY 0.01, FX 0.0001, vàng/chỉ số/crypto 1.0. Theo đúng quy ước FTMO. |
| `initial_sl`, `initial_tp` | Giá SL/TP lúc **mới đặt** |
| `initial_sl_pips`, `initial_tp_pips` | Khoảng cách SL/TP ban đầu so với giá vào, tính bằng pip. Đây là rủi ro ban đầu (1R). |
| `sl_set_after_min` | Số phút sau khi vào lệnh thì đặt SL |
| `n_sltp_changes`, `n_sl_changes`, `n_tp_changes` | Số lần sửa SL/TP, số lần dời SL, số lần dời TP |
| `moved_to_be_after_min` | Số phút đến khi SL về hòa vốn hoặc tốt hơn. Trống nghĩa là không dời. |
| `final_sl_pips` | Rủi ro còn lại lúc đóng lệnh. **≤ 0 nghĩa là SL đã khóa lãi.** |
| `exit_type` | `sl`, `tp` hoặc `manual`. Ước lượng bằng cách so giá đóng với SL/TP cuối, sai lệch tối đa 2 pip. |
| `pips_result` | Kết quả tính bằng pip, theo `pip_size` |
| `r_multiple` | Kết quả tính theo bội số rủi ro ban đầu: `pips_result / initial_sl_pips` |

**Thông tin về việc gộp lệnh:**

| Cột | Ý nghĩa |
|---|---|
| `accounts`, `n_accounts`, `tickets` | Lệnh có ở những tài khoản nào, và ticket tương ứng ở từng tài khoản |
| `max_open_diff_sec` | Giờ vào lệnh giữa các tài khoản lệch nhau bao nhiêu giây |
| `max_close_diff_min` | Giờ đóng lệnh giữa các tài khoản lệch nhau bao nhiêu phút |
| `exit_differs` | TRUE nếu các tài khoản đóng lệnh lệch nhau hơn `--tolerance-min` phút |

### Sheet `all_trades`

Toàn bộ lệnh của mọi tài khoản, mỗi lệnh gốc 1 dòng, kèm `trade_id`. Dùng để kiểm tra cách gộp, hoặc xem tài khoản khác thoát lệnh thế nào.

### Sheet `sltp_changes`

Mỗi lần sửa SL/TP là 1 dòng: `trade_id`, `account`, `ticket`, `change_no`, `changed_at_utc`, `min_after_open`, `stopLoss`, `takeProfit`, `sl_risk_pips` (> 0 là còn rủi ro, ≤ 0 là đã khóa lãi), `tp_pips`.

### `output/ftmo_unique_trades.csv`

Bản CSV của sheet `unique_trades`, mã hóa UTF-8 có BOM để mở bằng Excel không lỗi font.

---

## 6. Quy tắc gộp lệnh

Các tài khoản chạy cùng một ý tưởng nên cùng một lệnh xuất hiện ở nhiều tài khoản. Mỗi tài khoản lại cho lệnh đó một ticket khác, và giờ khớp lệch nhau vài giây đến vài phút.

Hai lệnh được coi là **cùng một lệnh** khi:
- ở **hai tài khoản khác nhau** (các lệnh trong cùng một tài khoản không bao giờ bị gộp, kể cả khi vào lệnh cách nhau vài phút),
- cùng `symbol` và cùng chiều buy/sell,
- giờ vào lệnh lệch nhau không quá `--tolerance-min` phút (mặc định 10),
- nếu có nhiều ứng viên, chọn lệnh có giờ vào gần nhất.

Mặc định chỉ cần **điểm vào** khớp. Nếu các tài khoản thoát lệnh khác giờ, lệnh vẫn được gộp và gắn `exit_differs = TRUE`.

---

## 7. Cấu trúc thư mục

```
ftmo.py            script chính (crawl, details, merge, candles)
analyze.py         phân tích theo R -> output/analysis.json + report.html
backtest.py        backtest cách quản lý lệnh trên nến M1 (analyze.py gọi)
report_template.html  khung báo cáo HTML, analyze.py chèn dữ liệu vào
accounts.json      danh sách tài khoản (login, server)
requirements.txt   thư viện Python cần cài
README.md          tài liệu này
CLAUDE.md          hướng dẫn cho Claude Code khi làm việc với repo
token_curl.txt     (không commit) token FTMO
data/raw/          lịch sử lệnh thô từ FTMO (bản gốc, có cả cột tiền)
data/details/      chi tiết từng lệnh: deals + lịch sử dời SL/TP
data/candles/      nến M1 BID/ASK quanh mỗi lệnh unique (dữ liệu thị trường)
output/            Excel/CSV kết quả (không có cột tiền), analysis.json, report.html
```

---

## 8. Backtest quản lý lệnh (`backtest.py`)

Giữ nguyên **điểm vào và SL ban đầu thật** của từng lệnh, chỉ thay **cách quản lý** (dời hòa vốn, TP cố định, trailing stop, thoát theo giờ), rồi chạy lại từng phút trên nến M1. Mọi kết quả tính bằng R.

- Buy đóng theo giá BID, Sell đóng theo ASK, nên đã tính spread.
- Bắt đầu từ nến **sau** phút vào lệnh. Nếu trong cùng một nến chạm cả SL lẫn TP, tính là chạm SL. Dời SL chỉ có hiệu lực từ nến kế tiếp.
- Kiểm chứng: phát lại đúng lịch sử dời SL/TP và giờ đóng tay thật thì ra **+18.1R**, so với thực tế **+17.9R** (46/47 lệnh lệch dưới 0.1R).
- Chạy riêng `python backtest.py` để in bảng kết quả ra màn hình.
- `python backtest.py --part5`: mô phỏng nguyên văn Phần V của bộ quy tắc (dời hòa vốn, 2 kiểu thoát sớm trên H1, đóng tối thứ Sáu) và các phương án thay thế.
- `python evaluate.py`: đánh giá toàn diện bộ quy tắc v1 (thống kê, Monte Carlo, FTMO, độ bền, overfit, vào lệnh ngẫu nhiên, thực thi) → `output/v1_evaluation.json`. Báo cáo: `BAO_CAO_V1.md`.
- `python entry_sheet.py`: tạo bảng chấm tiêu chí vào lệnh `tradingrules&journal/tieu_chi_vao_lenh_v1.xlsx` (Phần I–IV, mỗi tiêu chí 1 cột). Không ghi đè nếu file đã có.
