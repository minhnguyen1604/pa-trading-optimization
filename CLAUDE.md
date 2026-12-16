# CLAUDE.md

Hướng dẫn cho Claude Code khi làm việc với repo này. Đọc README.md để biết cách dùng. File này ghi những điều **không thấy được khi chỉ đọc code**.

## Người dùng và cách làm việc

- Người dùng nói tiếng Việt, xưng **anh**, gọi Claude là **em**. Trả lời bằng tiếng Việt.
- Người dùng là trader, không phải lập trình viên chuyên nghiệp. Hướng dẫn F12/DevTools phải chỉ rõ từng bước: bấm vào đâu, copy cái gì.
- Người dùng từng tự làm công cụ tương tự cho The5er: lấy token từ F12, dán vào là dữ liệu tự cập nhật. Họ **chủ động chọn cách lấy token qua F12**, không chọn MT5 investor password. Đừng thuyết phục đổi cách.

## Quy tắc bắt buộc

1. **Chỉ đọc tài khoản FTMO.** Người dùng đã nói rõ là cấm làm bất cứ việc gì khác trên tài khoản. Script chỉ được gửi GET. Ngoại lệ duy nhất là POST tới `/trading-journal/`, vì body chỉ là bộ lọc tìm kiếm. `fetch_json()` tự chặn mọi POST khác. **Không gỡ cơ chế chặn này.** Không gọi endpoint có thể thay đổi dữ liệu (settings, payout, orders, profile...).
2. **Token là dữ liệu nhạy cảm.** JWT của FTMO chứa họ tên và email của người dùng. Không in token, không lặp lại token trong câu trả lời, không ghi token vào file nào khác ngoài `token_curl.txt` (đã có trong `.gitignore`).
   - Hãy hướng dẫn người dùng tự dán token vào file.
   - Nếu họ dán token vào chat và **nhờ chạy giúp**, có thể ghi vào `token_curl.txt` rồi chạy ngay, vì token chỉ sống khoảng 5 phút. Nhắc họ lần sau đừng dán vào chat.
3. **Phạm vi:** chỉ **phân tích ý tưởng giao dịch** trên các tài khoản trong `accounts.json`. Người dùng nói **theo dõi lãi/lỗ là dự án khác**, làm sau. Không thêm cột tiền (profit, commission, swap, volume, grossProfit) vào kết quả phân tích.
   - Hồ sơ còn tài khoản `510345825`, nhưng nằm ngoài phạm vi. Chỉ đụng tới khi người dùng yêu cầu.
4. Không bao giờ commit `token_curl.txt`. Người dùng **muốn** commit `data/` và `output/`, nên sau mỗi lần crawl hoặc merge có thể commit cả hai. Trước khi commit, quét các file đó xem có token, email hay họ tên không.
5. **Commit chỉ dùng tên `minhnguyen1604`, KHÔNG gắn email.** Nếu email để trống, git sẽ tự điền email của máy (thường là email công ty), nên phải ép cả author lẫn committer về email rỗng. Chạy trong Git Bash:
   `GIT_COMMITTER_NAME=minhnguyen1604 GIT_COMMITTER_EMAIL= git commit --author="minhnguyen1604 <>" -m "..."`
   PowerShell xóa biến môi trường khi gán chuỗi rỗng, nên lệnh trên không chạy đúng trong PowerShell. Kiểm tra lại bằng `git log --format="%an <%ae> | %cn <%ce>"`.
6. Repo GitHub `minhnguyen1604/pa-trading-optimization` là **Public**. Người dùng đã biết `accounts.json` và CLAUDE.md có login/server thật mà vẫn chọn để public. Người dùng cũng chủ động chọn đưa `data/` và `output/` lên, dù dữ liệu thô có cột tiền. Vì repo công khai, tuyệt đối không commit token, email hay họ tên.

## Các tài khoản (tính đến 03/12/2026)

| name | login | server | ghi chú |
|---|---|---|---|
| 10k_passed | 541144114 | mt5_live4 | challenge 10k đã pass. 85 lệnh, 16/02 → 23/09/2026 |
| 100k | 541341662 | mt5_live4 | đã hoàn thành. 30 lệnh, 29/06 → 11/11/2026 |
| 10k_live | 521120983 | mt5_live2 | tài khoản funded, vẫn đang giao dịch. Bắt đầu 28/09/2026 |

Cả 3 tài khoản chạy cùng một ý tưởng, nên lệnh trùng nhau, chỉ khác khối lượng (100K ≈ 10 lần khối lượng của 10k).

## FTMO internal API (không có tài liệu, tự dò qua DevTools)

Base: `https://gw2.ftmo.com`. Header `Authorization: Bearer <JWT>`. JWT do Keycloak `sso.ftmo.com` (realm `FTMO-Global`) cấp, **sống khoảng 300 giây**.
Token gắn với hồ sơ người dùng, nên một token đọc được mọi tài khoản trong hồ sơ.

| Mục đích | Method + URL | Ghi chú |
|---|---|---|
| Lịch sử lệnh đã đóng | `POST /api/v1/trading-journal/{login}?page=1&size=100` | Body `{"filters":[],"sort":[{"key":"closeAt","direction":"desc"}]}`. Response `{"items":[...], "pageInfo":{"page","size","total"}}`. Nhận `size=100`. |
| Chi tiết 1 lệnh | `GET /trading/v2/accounts/{server}/{login}/positions/{ticket}/` | Gồm `deals` (open/close) và `sltpChanges` (`changedAt`, `stopLoss`, `takeProfit`). `ticket` trong trading-journal **chính là** positionId. |
| ticket → positionId | `GET /trading/v2/accounts/{server}/{login}/positions/by-ticket-id/{ticket}/` | Chỉ trả `{"positionId": ...}`. Hiện không cần dùng. |
| Đường balance | `GET /api/v1/account/{login}/balance-curve?limit=100` | Không dùng trong phân tích |
| Nến | `GET /market/v3/candles/?limit=1000&symbol=XAUUSD&source=mt5_live4&side=BID&bucketSize=1M&from=<ISO>&to=<ISO>` | Dữ liệu thị trường, không gắn tài khoản. `source` = server. `side` nhận `BID` và `ASK`. Response `{"items":[{"timestamp","open","high","low","close","count"}]}`, `timestamp` là giờ mở nến (UTC). Trả nến có `from < timestamp <= to`. Trang biểu đồ chia theo khúc 999 phút, script cũng làm vậy. Mới thấy `bucketSize=1M`, các khung lớn chưa kiểm chứng. |
| Danh sách mã | `GET /market/v2/symbols/?limit=1000&source=mt5_live4` | Có `pipSize`, `digits`, `contractSize`. `pipSize` khớp quy tắc pip của script. |

- Sai `server` → 404 `Position ... not found`. Muốn dò server của tài khoản mới, thử `mt5_live1..5` với GET chi tiết một ticket đã biết.
- Đoán bừa các path con như `/deals/`, `/orders/`, `/candles/` → 405 `NOT_ALLOWED_TRADING_ACCOUNT_IDENTITY_MS`. Cần endpoint mới thì nhờ người dùng tìm trong DevTools (Ctrl+F trong tab Network với một giá trị đang hiện trên trang) và gửi URL, Method, Payload, mẫu Response. **Không cần token.**
- Trang biểu đồ của một lệnh: `trader.ftmo.com/metrix/{login}/trade-chart/{ticket}`.

## Những điểm dễ sai trong dữ liệu

- **Múi giờ:** trong trading-journal, `openedAt`/`closedAt` là **giờ server, không ghi offset** (UTC+2 mùa đông, UTC+3 mùa hè). Trong dữ liệu chi tiết và MAE/MFE, thời gian là UTC hoặc có offset. Ví dụ: journal ghi `16:02:03`, chi tiết ghi `13:02:03.700Z`.
- **`stopLoss`/`profitTarget` trong journal là giá trị CUỐI CÙNG**, thường đã dời về hòa vốn. Rủi ro ban đầu phải lấy từ `sltpChanges` đầu tiên có `stopLoss`.
- **`pipProfit` của FTMO sai với nhiều lệnh FX cũ.** Ví dụ USDJPY lỗ 39.6 pip nhưng FTMO ghi -0.4; khoảng 51/103 lệnh bị lệch. Hãy dùng `pips_result`, cột tự tính với `pip_size` cố định theo symbol: JPY 0.01, FX 0.0001, XAU/BTC/chỉ số 1.0. Quy ước này khớp với FTMO ở các lệnh mới.
- Mọi lệnh hiện có đúng 2 deal (open + close), không có lệnh chốt từng phần. Nếu sau này có, `add_trade_management()` cần xử lý thêm.
- Khoảng 4 lệnh không có `sltpChanges` (SL/TP đặt ngay lúc mở lệnh, hoặc không có). Khi đó dùng SL/TP trong journal.

## Quy tắc gộp lệnh (người dùng đã chọn)

- Gộp theo **điểm vào**: khác tài khoản, cùng symbol, cùng chiều, giờ vào lệch ≤ 10 phút, chọn ứng viên gần nhất. **Không** gộp các lệnh trong cùng một tài khoản: người dùng hay vào 2 lệnh cách nhau vài phút.
- Thoát lệnh khác giờ vẫn gộp, gắn `exit_differs = TRUE`, và lấy dữ liệu của tài khoản đứng trước trong `accounts.json`.
- `--match-exit` để quay lại cách cũ (bắt khớp cả giờ đóng). Kết quả hiện tại: 133 lệnh → **103 unique** (bắt khớp cả giờ đóng thì ra 106).

## Phân tích (`analyze.py`)

- Người dùng **bắt đầu có trading rules thật sự từ 01/05/2026** và vẫn đang tối ưu rules liên tục. Vì vậy `analyze.py` mặc định chỉ phân tích các lệnh vào lệnh từ ngày 01/05/2026 (giờ VN, `DEFAULT_START`), còn giai đoạn trước đó chỉ dùng để so sánh (`before`). Muốn tính tất cả lệnh thì chạy `python analyze.py --from all`.
- Mọi số liệu tính bằng **R**: R = giá đóng so với giá vào, chia cho rủi ro ban đầu tính bằng giá (khoảng cách tới SL đầu tiên trong `sltpChanges`). Không dùng tiền.
- `python analyze.py` ghi ra `output/analysis.json` và `output/report.html` (dựng từ `report_template.html`, dữ liệu chèn vào chỗ `/*DATA*/null`). Các câu chữ trong báo cáo được tính từ dữ liệu, nên khi dữ liệu thay đổi thì kết luận cũng tự cập nhật. Đừng viết cứng con số nào vào template.

## Nến và backtest (`ftmo.py candles`, `backtest.py`)

- Người dùng **chọn chỉ lấy M1** (họ không giao dịch trên M1, nhưng M1 cần để mô phỏng chính xác thứ tự chạm SL/TP). Không tự tải thêm khung lớn. `--htf` có sẵn nhưng mặc định tắt.
- `data/candles/<account>/<ticket>.json`: `{"candles":{"BID":[[ts,o,h,l,c],...],"ASK":[...]}, "complete":...}`. Khung thời gian: 1 giờ trước khi vào lệnh → 72 giờ sau khi đóng (`--after-hours`, mặc định 72 từ 12/2026; trước đó là 24). Chạy lại với `--after-hours` lớn hơn thì script chỉ tải thêm phần cuối và nối vào file cũ (khóa theo timestamp, ghi cả file một lần). Một file cho mỗi lệnh unique (theo `source_account`/`source_ticket`).
- Nếu cần tìm request mới trên trang mà người dùng khó dò: nhờ họ xuất **HAR (sanitized)** vào thư mục dự án (`*.har` đã gitignore), rồi lọc URL bằng script, **không in header hay body chứa token**. Response `refresh-tokens` trong HAR có token. Xong việc thì nhắc họ xóa file HAR.
- `backtest.py` giữ điểm vào + SL ban đầu, chỉ đổi cách quản lý. `analyze.py` gọi `backtest.run(d)` → `res["backtest"]`. Kiểm chứng sau khi sửa engine: phát lại (`validation.total_R_replay`) phải ≈ thực tế (hiện 18.08 vs 17.93, 45/46 lệnh lệch ≤ 0.1R, 10/10 lệnh SL/TP khớp giờ).
- Kết luận hiện tại (12/2026, nến 72 giờ): không quy tắc cơ học nào vượt cách người dùng quản lý bằng tay. Đóng tay đóng góp khoảng +10.4R (cắt sớm đúng 14/15 lệnh có kết quả rõ). Từ 08/05/2026 không lệnh nào lỗ đủ 1R. Người dùng có quy tắc dời SL về entry khi lãi +0.5R; chỉ 3 lần bị quét ở hòa vốn, 2 lần sau đó giá chạy tới TP (ví dụ USDJPY 30/11). Mẫu còn quá nhỏ để đổi quy tắc.
- Khi thử quy tắc chồng lên cách quản lý thật (phát lại `sltp_changes`): chỉ ép đóng ở giờ đóng thật với lệnh `exit_type == manual`. Ép cả lệnh thoát bằng SL/TP sẽ che mất tác động của việc đổi SL (lỗi này từng làm em kết luận sai rằng hoãn dời hòa vốn không có tác dụng). Ước lượng cũ bằng MAE/MFE (dời hòa vốn ở +0.5R → +20R) **sai** và đã bị bỏ. Đừng dùng MAE/MFE để mô phỏng nữa.

## Đánh giá v1 (`evaluate.py`, `BAO_CAO_V1.md`)

- Phạm vi (08/12/2026): quản lý lệnh **tạm chốt theo v1**, không tối ưu tiếp. Cùng ngày người dùng bắt đầu **đánh giá tiêu chí vào lệnh** (Phần I–IV), chỉ trên 35 lệnh XAUUSD/BTCUSD/USDJPY (đã bỏ GBPUSD, US100).
- `python entry_sheet.py` tạo `tradingrules&journal/tieu_chi_vao_lenh_v1.xlsx`: mỗi lệnh 1 dòng, 70 cột. Cột vàng người dùng điền từ biểu đồ, cột xám em điền từ dữ liệu, cột trắng là công thức tự chấm Đạt/Trượt. Sheet "Kết quả" (ẩn) có R thực tế và R theo v1. **Không chạy `--force` khi file đã có dữ liệu người dùng điền.** Định nghĩa cột (kèm câu chữ quy tắc) nằm trong `COLS` của script. Công thức đã kiểm bằng Excel COM trên máy (không có LibreOffice): 910/910 ô khớp với bản Python. Excel trên máy không có TEXTJOIN, nên đừng dùng hàm Excel 365.
- Việc tiếp theo: người dùng điền thử 5 lệnh. Cần tải nến H1/H4/D1 (`python ftmo.py candles --htf ...`, cần token) rồi viết `--update` để điền giá đóng nến phá vỡ và các cột EMA25 (dương = EMA nằm phía sau theo hướng lệnh). EMA khung lớn hơn khung mô hình tính theo giá hiện tại của nến đang chạy.

- `python evaluate.py` chạy mọi phép đánh giá v1 (thống kê, Monte Carlo, FTMO, độ nhạy, bỏ từng thành phần, 108 biến thể + kiểm định chéo, vào lệnh ngẫu nhiên, trễ/ngủ đêm/chi phí) và ghi ra `output/v1_evaluation.json`. Báo cáo viết tay ở `BAO_CAO_V1.md` (tóm tắt ở QUESTIONS.md C12). Khi dữ liệu thay đổi, chạy lại rồi cập nhật báo cáo.
- `simulate_v(skip_vn_hours=...)` bỏ qua quyết định thoát sớm ở nến H1 đóng cửa trong giờ ngủ, dùng để mô phỏng ngủ đêm. Mặc định `None` nên không đổi kết quả cũ.
- Kết luận (07/12/2026): lợi thế đến từ điểm vào (vào ngẫu nhiên + v1 ≈ 0.07R/lệnh). Kỳ vọng thực tế khoảng 0.45–0.55R/lệnh. Toàn bộ lãi nằm ở các lệnh chạm TP. 08/12: rút ngắn SL không được (3 lệnh thắng lớn âm tới −0.77…−0.90R; SL 90% chỉ đẹp nhờ XAUUSD 14/05 sống sót cách 0.0003R). TP > 2.5R chưa chắc hơn (kiểm định chéo +21.03R so với v1 +21.29R); theo dõi TP 3R bằng `sl_tp.tp_runup`. So với quản lý tay: tổng bằng nhau, v1 hơn nhờ TP 2.5R/hòa vốn +0.75R, anh hơn ở giai đoạn trước hòa vốn (BAO_CAO_V1.md mục 14–15).

## Câu hỏi nghiên cứu (`QUESTIONS.md`)

Người dùng muốn **lưu lại mọi câu hỏi phân tích của họ** (thực thi lệnh, dời SL, cắt sớm, cỡ mẫu, tư duy) vào `QUESTIONS.md` để đối chiếu với bộ quy tắc trong `tradingrules&journal/`. Mỗi khi trả lời một câu hỏi phân tích mới, hãy thêm vào đúng phần, ghi ngày và số liệu. Nếu dữ liệu thay đổi làm câu trả lời cũ sai, hãy cập nhật lại. Câu hỏi chưa tính thì để ở mục "đang mở".

## Bộ quy tắc và journal (`tradingrules&journal/`)

- `BỘ QUY TẮC GIAO DỊCH NGOẠI HỐI - CFD v1.docx` (07/12/2026) là **bản quy tắc mới nhất (v1)**: chỉ khác bản 04/11 ở Phần V (quản lý lệnh theo `V1` trong `backtest.py`) và Phần VI (bỏ hẳn mục giới hạn số lệnh trong ngày; mục 8 cũ thành mục 7). 16/12/2026: thêm `BỘ QUY TẮC GIAO DỊCH NGOẠI HỐI - CFD v2.docx` = v1 + nhồi lệnh (Phần V mục 2 mới, các mục sau đánh số lại 3–6, Phần VI mục 6 thêm ghi chú lệnh nhồi); **file v1 giữ nguyên, không sửa**. Bản cũ `BỘ QUY TẮC GIAO DỊCH NGOẠI HỐI - CFD.docx` (04/11/2026) giữ lại để đối chiếu: 3 setup, chỉ H1/H4, Phần V quản lý lệnh. `TRADING RULES AND JOURNAL.pptx` (08/09/2026): slide 2–9 là rule cũ, slide 10–70 là journal 16/02 → 08/09/2026. Đọc chữ bằng cách giải nén XML (`python -I -X utf8`), không cần thư viện.
- Metadata của file Office có họ tên người dùng (`dc:creator`, `cp:lastModifiedBy`). Mỗi lần người dùng lưu lại file thì tên quay lại. **Trước khi commit, xóa trống 2 trường này trong `docProps/core.xml`** (repo public). File `.xlsx` cũng vậy: sau khi người dùng lưu bằng Excel thì tên quay lại.

## Quyết định 05/12/2026: quản lý lệnh hoàn toàn cơ học

- Người dùng **quyết định quản lý lệnh hoàn toàn theo quy tắc, không phán đoán theo từng lệnh nữa** (lý do: về lâu dài rối trí, không chắc chắn). Đừng thuyết phục quay lại phán đoán tay. Cái giá (khoảng −7R trên 47 lệnh so với thực tế) đã được nói rõ, không cần nhắc lại.
- 07/12/2026: người dùng **bỏ quy tắc Phần VI "lệnh thứ 2 trong ngày chỉ khi lệnh 1 đã hòa vốn"**. Tính v1 trên đủ 36 lệnh mã được phép, không lọc theo ngày. Sau đó người dùng **bỏ luôn giới hạn tối đa 2 lệnh/ngày**: v1 không có giới hạn số lệnh trong ngày (trong dữ liệu chưa ngày nào quá 2 lệnh, nên kết quả không đổi). Cùng ngày người dùng **bỏ điều kiện "chưa từng lãi +0.1R"** của gãy cấu trúc. Bản đề xuất v1 là `V1` trong `backtest.py`: hòa vốn +0.75R, TP 2.5R, đóng tối thứ Sáu, cắt gãy cấu trúc tới khi hòa vốn, đỉnh/đáy = fractal 3 nến (`k=1`, xác nhận khi nến thứ 3 đóng). Thêm quy tắc "đã lãi ≥ +0.3R, nến H1 đóng cửa ≤ entry (trước khi hòa vốn) thì đóng" (`re_at`, C9). Kết quả v1: +21.29R trên 35 lệnh, 1 lệnh mất −1R, sụt giảm tối đa −3.2R. Đã kiểm chứng bằng một bản viết lại độc lập (khớp 36/36 lệnh trước khi loại lệnh không SL, QUESTIONS.md C11). `analyze.load()` loại các lệnh SL = 0 (3 lệnh BTCUSD vào nhầm). Toàn văn v1 ở cuối QUESTIONS.md C9. Gọi "fractal 3 nến / 5 nến", đừng gọi "1 nến / 2 nến". 10/12/2026: người dùng **thêm "lãi +2R thì dời SL lên +0.9R"** (`lock_at`/`lock_to` trong `V1`); trên 35 lệnh không đổi kết quả lệnh nào (9 lệnh chạm 2R đều lên TP, lùi sâu nhất +1.10R). Người dùng không muốn báo kết quả theo kiểu chia đôi mẫu (nửa đầu/nửa sau). 16/12/2026: người dùng tạo **v2 = v1 + nhồi 1 lệnh** (`V2` trong `backtest.py`: `add_at=1.25`, `add_f=0.5`): lệnh dừng cùng chiều ở +1.25R, 0.5 lot gốc, SL ở entry gốc, chung TP 2.5R và chung dời SL +0.9R khi chạm +2R, đóng cùng lệnh gốc; tính spread khi khớp (`Path_.spread`). v2: +26.99R trên 35 lệnh, sụt giảm không đổi (QUESTIONS.md C16). V1 giữ nguyên +21.29R.
- Đã mô phỏng Phần V (07/12/2026, `python backtest.py --part5`, hàm `simulate_v`; kết quả ở `QUESTIONS.md` C5). Định nghĩa các chỗ mơ hồ ghi ở đầu khối Phần V trong `backtest.py` và trong C5. 2 kiểu thoát sớm gần như không bao giờ xảy ra; đổi định nghĩa không đổi kết quả. Với mã được phép, dời hòa vốn ở +0.7–1.1R ổn định hơn +0.5R. Việc tiếp theo: người dùng viết lại thành **v1** có số phiên bản. Kiểm chứng engine mới: tắt thoát sớm và đóng thứ Sáu thì `simulate_v` phải cho đúng kết quả của `simulate` (TP 2R, cùng mức hòa vốn).

## Kiểm tra sau khi sửa code

`merge` không cần token. Sau khi sửa logic, chạy `python ftmo.py merge` trên dữ liệu có sẵn và đối chiếu: 133 lệnh, 103 unique, 479 lần dời SL/TP.
**Cẩn thận:** `merge --match-exit` ghi đè file output. Chạy thử xong thì chạy lại `merge` mặc định.
Nếu chưa có `data/` (máy mới), phải chạy `python ftmo.py` với token mới trước.
