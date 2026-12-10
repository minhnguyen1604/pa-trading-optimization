# Báo cáo đánh giá bộ quy tắc v1 (07/12/2026)

Chạy lại: `python evaluate.py`. Số liệu gốc ở `output/v1_evaluation.json`. Mọi con số tính bằng R, không dùng tiền.

> **Cập nhật 10/12/2026:** v1 thêm quy tắc "giá chạm +2R thì dời SL lên +0.9R" (mục 16). Trên 35 lệnh quy tắc này không làm đổi kết quả lệnh nào, nên mọi con số ở mục 1–14 vẫn đúng. Các bảng có TP xa hơn 2.5R ở mục 6 và 15 được tính trước khi có quy tắc này; mục 16 ghi lại phần thay đổi.

## 0. Vì sao chỉ có 35 lệnh

| Bước | Số lệnh |
|---|---|
| Lệnh unique trong dữ liệu (16/02 → 30/11/2026) | 103 |
| Vào từ 01/05/2026 (ngày bắt đầu có rules) | 49 |
| Bỏ GBPUSD (9 lệnh) và US100 (2 lệnh): v1 chỉ cho trade XAUUSD, BTCUSD, USDJPY | 38 |
| Bỏ 3 lệnh BTCUSD không đặt SL (12/06, 23/06, 01/10; vào nhầm, đóng sau vài giây): không có rủi ro ban đầu nên không tính được R | **35** |

Lệnh mới nhất trong dữ liệu là 30/11/2026. Các lệnh sau đó chưa có, vì muốn lấy thì phải crawl lại với token mới. Con số "36 lệnh" trước đây tính nhầm lệnh BTCUSD 01/10 không có SL; lỗi này đã sửa ở C11.

35 lệnh gồm USDJPY 15, BTCUSD 11, XAUUSD 9. Chúng trải trên 7 tháng (14/05 → 30/11), trung bình 5 lệnh mỗi tháng.

## 1. Tóm tắt

| Câu hỏi | Trả lời |
|---|---|
| v1 có lãi thật không, hay do may? | **Có lãi thật** trên mẫu này: t = 2.96, xác suất do may khoảng 0.3%. Kỳ vọng nằm trong khoảng 0.23 đến 1.02R/lệnh (độ tin cậy 95%). |
| Lãi đến từ đâu? | **Từ điểm vào của anh.** Vào ngẫu nhiên với cùng SL và cùng cách quản lý v1 chỉ được 0.07R/lệnh (chiều ngẫu nhiên) hoặc 0.23R/lệnh (đúng chiều anh, sai thời điểm). Lệnh thật được 0.61R/lệnh, cao hơn cả 200 lần thử ngẫu nhiên. |
| Kỳ vọng thực tế khi áp dụng? | **Khoảng 0.45 đến 0.55R/lệnh**, thấp hơn con số 0.61R trên giấy vì tham số đã được chọn trên chính dữ liệu này. Kịch bản xấu là 0.3R/lệnh. |
| Rủi ro lớn nhất? | Toàn bộ lợi nhuận nằm ở 9 lệnh chạm TP (+22.5R); 26 lệnh còn lại cộng lại là **−1.2R**. Lệnh thua đến theo cụm, ví dụ tháng 10 có 12 lệnh, tổng −1.4R. |
| Có bị overfit nặng không? | Không nặng. Cả 108 biến thể quanh v1 đều lãi, biến thể ở giữa được +17.7R. Kiểm định chéo cho 0.44 đến 0.56R/lệnh. |
| Thực thi ngoài đời có làm hỏng không? | Ít. Trễ 30 phút, ngủ đêm 0h–6h và trượt SL chỉ làm mất 0.1–0.6R mỗi yếu tố. Gộp tất cả các yếu tố bi quan vẫn còn +18.9R. |

**Kết luận:** v1 đủ tốt để áp dụng. Hãy kỳ vọng khoảng 0.5R/lệnh và chuẩn bị tinh thần cho mức sụt giảm 5–7R. Giữ nguyên v1 ít nhất 30–50 lệnh nữa rồi mới xét lại, như mục V.5 của bộ quy tắc.

## 2. Hiệu suất cơ bản

| Chỉ số | Giá trị | Ý nghĩa |
|---|---|---|
| Tổng | **+21.29R** | Bằng đúng kết quả anh quản lý tay trên cùng 35 lệnh (+21.29R) |
| Kỳ vọng (trung bình mỗi lệnh) | **+0.61R** | |
| Trung vị | 0.00R | Một nửa số lệnh không lãi |
| Thắng / hòa / thua | 40% / 26% / 34% | Hòa là trong khoảng ±0.05R |
| Lệnh thắng trung bình | +1.87R | |
| Lệnh thua trung bình | −0.41R | Phần lớn lệnh thua bị cắt sớm, không mất đủ 1R |
| Tỷ lệ thắng/thua (payoff) | 4.6 | |
| PF (tổng lãi ÷ tổng lỗ) | 5.4 | |
| SQN | 2.96 | Thang của Van Tharp: 2.5–3 là "tốt". Với chỉ 35 lệnh, con số này dễ phóng đại. |
| Sụt giảm tối đa | **−3.16R** | |
| Lệnh mất đủ −1R | 1 lệnh | |
| Chuỗi thua dài nhất | 6 lệnh | |
| Chuỗi không thắng dài nhất | 12 lệnh | Thua hoặc hòa liên tiếp |
| Lâu nhất chưa lập đỉnh mới | 13 lệnh | |
| Thời gian giữ lệnh | trung vị 21.5 giờ, 90% dưới 58 giờ, lâu nhất 67 giờ | |
| Mức độ phụ thuộc lệnh lớn | 1 lệnh lớn nhất chiếm 12% tổng lãi, 3 lệnh 35%, 5 lệnh 59% | |

**Theo cách thoát lệnh:**

| Cách thoát | Số lệnh | Tổng R | TB/lệnh |
|---|---|---|---|
| Chạm TP 2.5R | 9 | +22.50 | +2.50 |
| Đóng tối thứ Sáu | 5 | +3.74 | +0.75 |
| Phá vỡ giả | 1 | +0.01 | +0.01 |
| Quay về entry | 8 | −0.72 | −0.09 |
| SL (gốc hoặc ở entry) | 6 | −1.33 | −0.22 |
| Gãy cấu trúc | 6 | −2.92 | −0.49 |

## 3. Ý nghĩa thống kê

| Phép thử | Kết quả | Đọc thế nào |
|---|---|---|
| t-test (kỳ vọng > 0) | t = 2.96, p = 0.003 | Kỳ vọng dương rõ ràng |
| Bootstrap 20,000 lần | khoảng tin cậy 90%: 0.28–0.95R; 95%: 0.23–1.02R; xác suất kỳ vọng ≤ 0 là 0.04% | Như trên, không cần giả định phân phối chuẩn |
| Wilcoxon (trung vị > 0) | p = 0.07 | Chưa rõ: lệnh "điển hình" chỉ quanh hòa vốn |
| Đếm thắng/thua (sign test) | 14 thắng vs 12 thua, p = 0.42 | **Số lệnh thắng không nhiều hơn số lệnh thua một cách có ý nghĩa** |
| Runs test (thắng/thua có theo cụm?) | 9 chuỗi, nếu ngẫu nhiên thì khoảng 14; p = 0.047 | **Thắng và thua đến theo cụm** |

**Đọc kết quả:** lợi thế của v1 **không nằm ở tỷ lệ thắng**. Nó nằm ở chỗ thắng thì lớn (2.5R) còn thua thì nhỏ (−0.41R). Vì vậy hệ thống sống nhờ hai việc:
- cắt lỗ sớm đúng quy tắc;
- **không chốt non trước TP**.

Chỉ cần chốt non vài lệnh lẽ ra chạm TP là mất phần lớn lợi thế.

**Cần bao nhiêu lệnh để chắc chắn?** Đây là số lệnh để cận dưới của khoảng tin cậy 95% vẫn lớn hơn 0:
- kỳ vọng thật 0.6R/lệnh: 12 lệnh (đã đủ);
- 0.4R/lệnh: 26 lệnh;
- 0.3R/lệnh: 45 lệnh;
- 0.2R/lệnh: 101 lệnh.

## 4. Monte Carlo: sụt giảm và chuỗi thua

Có 2 cách mô phỏng:
- **Xáo thứ tự** 35 lệnh 20,000 lần: cùng các lệnh, khác thứ tự xuất hiện.
- **Lấy mẫu lại** có hoàn lại: tạo các chuỗi 35 lệnh và 100 lệnh mới từ 35 kết quả đã có.

| | Trung vị | 95% trường hợp không tệ hơn | 99% |
|---|---|---|---|
| Sụt giảm, xáo thứ tự 35 lệnh | −1.6R | −2.7R | −3.2R |
| Chuỗi thua, xáo thứ tự | 3 | 5 | 6 |
| Sụt giảm, chuỗi 100 lệnh | −2.3R | −4.1R | −5.1R |
| Tổng R, chuỗi 100 lệnh | +60R | (5% tệ nhất: dưới +41.5R) | |

**Điểm đáng chú ý:** sụt giảm thật (−3.16R) và chuỗi thua thật (6 lệnh) đều rơi vào **nhóm 1% tệ nhất** của các lần xáo thứ tự. Lý do là lệnh thua dồn cục: toàn bộ đợt sụt giảm nằm trong 9 lệnh liên tiếp không thắng từ 30/09 đến 16/10. 7 trong 9 lệnh đó là USDJPY, và cả 3 lệnh vào lúc 0h–6h của mẫu (09/10 01:09, 09/10 01:11, 15/10 01:14) đều nằm trong đợt này (xem thêm mục 3, runs test). Vì vậy Monte Carlo kiểu xáo thứ tự **đánh giá thấp rủi ro thật**.

**Kịch bản xấu:** kỳ vọng thật chỉ 0.3R/lệnh, tức lấy mọi lệnh trừ đều 0.31R.

| | Trung vị | 95% | 99% |
|---|---|---|---|
| Sụt giảm, 35 lệnh | −3.5R | −7.2R | −9.3R |
| Sụt giảm, 100 lệnh | −5.4R | −9.9R | −12.5R |
| Xác suất tổng 35 lệnh ≤ 0 | 6% | | |
| Xác suất sụt giảm chạm −10R trong 100 lệnh | 5% | | |

→ **Nên chuẩn bị tinh thần cho mức sụt giảm 5–7R** và một chuỗi khoảng 10 lệnh không thắng. Gặp những chuyện đó không có nghĩa là v1 hỏng.

## 5. Mô phỏng theo luật FTMO

Giả định: 1R = 1% vốn ban đầu (Phần VI). Giới hạn lỗ tối đa của FTMO là 10%, tức −10R. Mỗi kịch bản lấy mẫu lại 20,000 lần.

| | Theo số liệu hiện tại (0.61R/lệnh) | Kịch bản xấu (0.3R/lệnh) |
|---|---|---|
| Đạt +10R (challenge) trước khi mất −10R | gần 100%, trung vị 16 lệnh (90%: ≤ 29) | 99.4%, trung vị 30 lệnh (90%: ≤ 66) |
| Đạt +5R (verification) | gần 100%, trung vị 9 lệnh | 99.5%, trung vị 14 lệnh |
| Tài khoản funded chạm −10R trong 100 lệnh | ~0% | 0.5% |

Với 5 lệnh/tháng, 16 lệnh là khoảng 3 tháng và 30 lệnh là khoảng 6 tháng.

Lỗ trong 1 ngày tệ nhất là −1.2R, còn xa giới hạn ngày của FTMO (−5R). Không lúc nào có quá 2 lệnh mở cùng lúc.

Lưu ý: các xác suất này giả định lệnh độc lập với nhau. Vì thua đến theo cụm, rủi ro thật cao hơn một chút.

## 6. Độ bền: đổi từng tham số một

| Tham số | Các giá trị thử → tổng R | Nhận xét |
|---|---|---|
| Hòa vốn ở | 0.5→19.1 · 0.6→18.8 · **0.75→21.3** · 0.9→21.3 · 1.0→21.3 · 1.25→21.1 · không dời→21.1 | Từ 0.75 trở lên gần như phẳng. **Ổn định.** |
| TP | 1.5→12.3 · 2.0→16.8 · 2.25→19.0 · **2.5→21.3** · 2.75→20.8 · 3.0→22.8 · 3.5→23.5 · không TP→31.1 | **Nhạy nhất.** Xem giải thích bên dưới. |
| Quay về entry khi đã lãi | không có→21.4 · 0.2→19.8 · 0.25→21.9 · **0.3→21.3** · 0.35→21.2 · 0.4→20.0 · 0.5→19.0 | Khoảng 0.25–0.35 ổn định. Bỏ quy tắc này thì tổng gần như không đổi, nhưng sụt giảm tăng từ −3.2 lên −5.3R và số lệnh mất đủ 1R tăng từ 1 lên 3. |
| Fractal | **3 nến→21.3** · 5 nến→20.3 · 7 nến→20.3 | 3 nến tốt hơn một chút và sụt giảm nhỏ hơn |

**Về TP:**
- **TP 3R** được +22.8R, hơn TP 2.5R là 1.5R. Có 8 lệnh được thêm 0.5R, nhưng USDJPY 29/06 đang chạm 2.5R thì quay về entry và thành 0R. Chênh lệch dựa trên rất ít lệnh.
- **Bỏ TP** được +31.1R, nhưng gần như toàn bộ phần hơn đến từ **2 lệnh BTCUSD**:
  - BTCUSD 01/06 được +10.65R, nhưng con số này là giá ở nến cuối cùng có dữ liệu, không phải giá đóng lệnh thật. Lệnh đó vẫn đang mở ở thời điểm dữ liệu kết thúc.
  - BTCUSD 18/08 được +6.45R.

  7 lệnh chạm TP còn lại, nếu bỏ TP, chỉ được khoảng 2.2–2.9R hoặc về 0. Đây là đặc tính riêng của BTC trong mẫu nhỏ, chưa đủ để đổi quy tắc.

**Lưới hòa vốn × TP (tổng R):**

| Hòa vốn \ TP | 2.0 | 2.25 | 2.5 | 2.75 | 3.0 |
|---|---|---|---|---|---|
| 0.5 | 15.1 | 17.1 | 19.1 | 18.4 | 20.1 |
| 0.75 | 16.8 | 19.0 | **21.3** | 20.8 | 22.8 |
| 1.0 | 16.8 | 19.0 | 21.3 | 20.8 | 22.8 |
| 1.25 | 16.6 | 18.9 | 21.1 | 20.6 | 22.6 |

## 7. Mỗi thành phần đóng góp bao nhiêu

Bỏ từng thành phần khỏi v1, giữ nguyên phần còn lại:

| Bỏ đi | Tổng R | v1 hơn | Sụt giảm | Lệnh mất đủ −1R |
|---|---|---|---|---|
| (v1 đầy đủ) | 21.29 | | −3.16 | 1 |
| Đóng tối thứ Sáu | 19.78 | +1.51 | −3.16 | 1 |
| Cắt gãy cấu trúc | 19.94 | +1.34 | −4.58 | 5 |
| Thoát phá vỡ giả | 20.78 | +0.51 | −3.66 | 1 |
| Dời hòa vốn | 21.13 | +0.16 | −3.21 | 1 |
| Thoát quay về entry | 21.39 | −0.10 | −5.32 | 3 |
| **Cả 3 kiểu thoát sớm** | 19.89 | +1.40 | **−6.40** | **8** |

**Đọc kết quả:** 3 kiểu thoát sớm gần như không làm tăng tổng R. Tác dụng của chúng là **giảm sụt giảm đi một nửa** (−6.4R xuống −3.2R) và **giảm số lệnh mất đủ 1R** (8 xuống 1). Đó chính là mục đích của chúng.

## 8. Kiểm tra overfit (chọn tham số trên chính dữ liệu này)

| Phép thử | Kết quả |
|---|---|
| Thử 108 biến thể quanh v1 (hòa vốn 0.5/0.75/1 × TP 2/2.5/3 × quay về entry không/0.3/0.5 × fractal 3/5 nến × có/không gãy cấu trúc) | **Cả 108 biến thể đều lãi.** Tệ nhất +11.4R, ở giữa +17.7R, tốt nhất +22.8R. v1 xếp thứ 11/108. |
| Kiểm định chéo bỏ từng tháng: chọn tham số tốt nhất trên 6 tháng, áp lên tháng còn lại, lặp lại cho cả 7 tháng | **+15.5R, tức 0.44R/lệnh** |
| Kiểm định chéo bỏ từng lệnh (35 lần) | +19.7R, tức 0.56R/lệnh |
| Bootstrap: chọn tham số tốt nhất trên mẫu ngẫu nhiên, đo trên các lệnh không nằm trong mẫu | trung bình 0.50R/lệnh; 10% tệ nhất 0.11R/lệnh |

**Đọc kết quả:** việc chọn tham số trên chính dữ liệu này thổi phồng kết quả khoảng 0.05–0.17R/lệnh. Vì vậy **kỳ vọng thực tế hợp lý là khoảng 0.45–0.55R/lệnh**. Phép bỏ từng tháng thường chọn TP 3R và hòa vốn 1R, nghĩa là v1 không phải "đỉnh nhọn" may mắn mà nằm trên một vùng rộng cho kết quả tốt.

## 9. Điểm vào có lợi thế thật không?

Với mỗi lệnh, em giữ nguyên mã, khoảng SL và cách quản lý v1, nhưng **vào lệnh ở một phút ngẫu nhiên** trong khoảng nến có sẵn: từ 1 giờ trước khi vào lệnh thật đến khi còn ít nhất 48 giờ dữ liệu. Lệnh Buy vào ở giá ASK, lệnh Sell vào ở giá BID, nên đã tính spread. Mỗi lệnh thử 200 lần.

| | TB/lệnh | Tổng 35 lệnh (trung vị) | Tổng cao nhất trong 200 lần | Tỷ lệ ≥ 21.29R |
|---|---|---|---|---|
| **Lệnh thật của anh** | **0.61** | **21.3** | | |
| Đúng chiều anh, thời điểm ngẫu nhiên | 0.23 | 7.9 | 19.5 | 0/200 |
| Chiều ngẫu nhiên, thời điểm ngẫu nhiên | 0.07 | 2.0 | 14.8 | 0/200 |

**Đọc kết quả:**
- Cách quản lý v1 tự nó gần như không tạo ra lãi (0.07R/lệnh khi vào bừa).
- Chọn đúng chiều đóng góp khoảng 0.15R/lệnh.
- **Chọn đúng thời điểm vào lệnh đóng góp khoảng 0.4R/lệnh**, phần lớn nhất.

Lợi thế nằm ở 3 setup của anh. v1 có nhiệm vụ giữ lợi thế đó và cắt lỗ nhỏ.

## 10. Thực thi ngoài đời

| Tình huống | Tổng R | Kỳ vọng |
|---|---|---|
| v1 lý tưởng | 21.29 | 0.61 |
| Thoát sớm và đóng thứ Sáu trễ 1 / 5 / 15 / 30 phút | 21.15 / 20.72 / 21.16 / 20.86 | ~0.60 |
| Ngủ 0h–6h, không xử lý nến H1 đóng trong giờ ngủ (đổi 3 lệnh) | 20.93 | 0.60 |
| Trượt giá: SL gốc thêm −0.1R, SL ở entry thêm −0.05R | 20.99 | 0.60 |
| Chi phí 0.02 / 0.05 / 0.1R mỗi lệnh | 20.59 / 19.54 / 17.79 | |
| **Gộp bi quan:** ngủ đêm + trễ 5 phút + trượt SL + chi phí 0.03R | **18.90** | **0.54** (sụt giảm −4.2R) |

Chi phí phải lên tới **0.61R mỗi lệnh** thì v1 mới hết lãi, nên v1 chịu được thực thi không hoàn hảo.

Còn 2 thứ chưa mô phỏng:
- tin đỏ (chưa có lịch tin);
- giãn spread lúc mở phiên.

## 11. Chia theo nhóm (mẫu nhỏ, chỉ để tham khảo)

| Nhóm | Số lệnh | Tổng R | TB/lệnh |
|---|---|---|---|
| USDJPY | 15 | +11.08 | 0.74 |
| BTCUSD | 11 | +6.72 | 0.61 |
| XAUUSD | 9 | +3.49 | 0.39 |
| **Buy** | 18 | +16.58 | **0.92** |
| **Sell** | 17 | +4.71 | **0.28** |
| Vào lệnh 0h–6h | 3 | −1.86 | −0.62 |
| Vào lệnh 6h–14h | 14 | +8.78 | 0.63 |
| Vào lệnh 14h–19h | 7 | +5.64 | 0.81 |
| Vào lệnh 19h–24h | 11 | +8.73 | 0.79 |
| Vào lệnh thứ Sáu | 5 | −0.54 | −0.11 |

**Theo tháng:**

| Tháng | 05 | 06 | 07 | 08 | 09 | 10 | 11 |
|---|---|---|---|---|---|---|---|
| Số lệnh | 3 | 4 | 6 | 5 | 2 | **12** | 3 |
| Tổng R | +2.7 | +5.2 | +6.3 | +4.7 | −0.1 | **−1.4** | +4.0 |

**Đọc kết quả:**
- Tháng 10 là tháng vào nhiều lệnh nhất và cũng là tháng duy nhất lỗ đáng kể.
- Lệnh Sell yếu hơn rõ rệt so với lệnh Buy.
- Mỗi nhóm chỉ có 3–18 lệnh, nên **đây là giả thuyết để theo dõi, không phải lý do để đổi quy tắc**. Em ghi vào mục "đang mở" của QUESTIONS.md.

## 12. So với các cách quản lý khác (cùng 35 điểm vào)

| Cách quản lý | Tổng R | Sụt giảm | Lệnh mất đủ −1R | v1 hơn | Xác suất v1 tốt hơn |
|---|---|---|---|---|---|
| **v1** | **21.29** | −3.16 | 1 | | |
| Thực tế (anh quản lý tay) | 21.29 | −2.86 | 0 | 0.00 | 50% |
| Hòa vốn +0.75R, TP 2.5R, không thoát sớm | 19.89 | −6.40 | 8 | +1.40 | 69% |
| Chỉ SL 1R / TP 2.5R, không quản lý | 16.75 | −8.56 | 12 | +4.54 | 85% |
| Chỉ SL 1R / TP 2R, không quản lý | 12.78 | −8.56 | 12 | +8.51 | 97% |
| Phần V nguyên văn (bản 04/11) | 11.76 | −6.07 | 7 | +9.53 | 100% |

v1 đạt đúng mức của anh khi quản lý bằng tay, nhưng bằng quy tắc cơ học, đúng với quyết định ngày 05/12.

## 13. Những gì cần theo dõi khi áp dụng

1. **Không chốt trước TP 2.5R.** 9 lệnh chạm TP tạo ra toàn bộ lợi nhuận.
2. **Đợt sụt giảm 5–7R hoặc chuỗi khoảng 10 lệnh không thắng là bình thường.** Chỉ xét lại v1 khi sụt giảm vượt khoảng −10R, hoặc sau 30–50 lệnh mà kỳ vọng dưới 0.2R/lệnh.
3. Ghi lý do đóng của từng lệnh (mục V.5) để so với tỷ lệ trong backtest:
   - TP khoảng 26%;
   - quay về entry khoảng 23%;
   - gãy cấu trúc khoảng 17%;
   - SL khoảng 17%;
   - thứ Sáu khoảng 14%.
4. Theo dõi riêng lệnh Sell và tháng có nhiều lệnh (như tháng 10). Đây là hai điểm yếu đang nghi ngờ.

## 14. So v1 với cách anh quản lý thật, từng lệnh (08/12/2026)

Cùng 35 điểm vào và cùng SL ban đầu. Chỉ khác cách quản lý: tay (thực tế) hoặc v1. Số liệu ở `output/v1_evaluation.json`, mục `vs_actual`.

### 14.1 Tổng quan

| Chỉ số | Anh (thực tế) | v1 |
|---|---|---|
| Tổng | +21.29R | +21.29R |
| Kỳ vọng | 0.61R | 0.61R |
| Thắng / hòa / thua | **51%** / 26% / 23% | 40% / 26% / 34% |
| Lệnh thắng trung bình | +1.34R | **+1.87R** |
| Lệnh thua trung bình | −0.38R | −0.41R |
| PF | **8.0** | 5.4 |
| Sụt giảm tối đa | **−2.86R** | −3.16R |
| Lệnh mất đủ −1R | **0** (tệ nhất −0.77R) | 1 |
| Chuỗi thua dài nhất | **4** | 6 |
| Thời gian giữ lệnh (trung vị) | 16.2 giờ | 21.5 giờ |
| Tổng giờ giữ lệnh | 714 giờ | 866 giờ (+21%) |

- **Tổng bằng nhau nhưng từng lệnh khác nhau nhiều:** chỉ 9/35 lệnh lệch không quá 0.1R.
  - 13 lệnh v1 tốt hơn, tổng +7.03R.
  - 13 lệnh anh tốt hơn, tổng +6.77R.
- Xác suất v1 tốt hơn là 49%. Khoảng tin cậy 90% của phần chênh là −6.3R đến +6.4R. Nói cách khác, **về thống kê hai cách là như nhau**.
- Cách lãi khác nhau:
  - Anh thắng **thường xuyên hơn**, mỗi lần ít hơn, và giữ rủi ro tốt hơn (sụt giảm nhỏ hơn, không lệnh nào mất đủ 1R).
  - v1 thắng **ít lần hơn nhưng lớn hơn**, phải chịu nhiều lệnh thua nhỏ hơn và giữ lệnh lâu hơn.
- Đường vốn: có lúc anh dẫn trước v1 tới 2.46R (trước lệnh 30/11). v1 dẫn trước nhiều nhất chỉ 0.83R.

### 14.2 Chênh lệch đến từ đâu

| Nguyên nhân | Số lệnh | Anh | v1 | v1 − anh |
|---|---|---|---|---|
| **Do đổi thông số** (v1 khác bộ quy tắc 04/11 anh đang dùng) | | | | |
| Anh chốt quanh 2R (TP cũ), v1 chạy tới TP 2.5R | 7 | 14.22 | 17.50 | **+3.28** |
| Anh dời hòa vốn ở +0.5R (quy tắc cũ) rồi bị quét, v1 dời ở +0.75R và giữ tới TP | 1 | 0.04 | 2.50 | **+2.46** |
| **Do phán đoán tay của anh** | | | | |
| Trước hòa vốn: anh cắt tay, v1 cắt theo quy tắc | 9 | −1.31 | −3.09 | **−1.78** |
| v1 thoát "quay về entry", anh giữ và lệnh chạm TP | 1 | 2.14 | −0.01 | **−2.15** |
| v1 bị quét ở hòa vốn, anh đã chốt lời tay trước đó | 3 | 1.21 | −0.33 | **−1.54** |
| Anh giữ quá 2.5R | 1 | 2.78 | 2.50 | −0.28 |
| v1 đóng tối thứ Sáu, anh đóng lúc khác | 4 | 2.83 | 3.10 | +0.27 |
| Giống nhau (lệch ≤ 0.1R) | 9 | −0.62 | −0.88 | −0.26 |
| **Tổng** | 35 | 21.29 | 21.29 | 0.00 |

**Đọc kết quả:**
- **v1 hơn khoảng +5.7R nhờ 2 thông số mới**: TP 2.5R thay cho 2R, và dời hòa vốn ở +0.75R thay cho +0.5R. Phần này không phải do v1 "khôn" hơn anh, mà do bộ quy tắc cũ đặt TP và mức hòa vốn chưa tối ưu.
- **Anh hơn khoảng +5.7R nhờ phán đoán**, chủ yếu ở **giai đoạn trước khi dời hòa vốn** (+3.9R) và **chốt lời nhỏ khi lệnh chững lại** (+1.5R).
- Hai phần bù trừ nhau nên tổng bằng nhau.

### 14.3 Chi tiết từng nhóm

**a) TP 2.5R thay cho chốt quanh 2R (+3.28R cho v1, 7 lệnh)**

Đó là các lệnh XAUUSD 14/05, BTCUSD 01/06, USDJPY 29/06, USDJPY 20/07 (2 lệnh), XAUUSD 05/08, BTCUSD 18/08.
- Anh chốt ở khoảng 1.8–2.15R, đúng theo TP 2R của quy tắc cũ.
- Cả 7 lệnh sau đó đều chạy tiếp tới 2.5R.
- Riêng XAUUSD 05/08 anh chốt ở 1.78R, sớm hơn TP, nên chênh nhiều nhất (+0.72R).

**b) Dời hòa vốn sớm (+2.46R cho v1, 1 lệnh)**

USDJPY 30/11: lệnh lên tới +0.61R thì anh dời SL về entry, giá quay lại quét ở +0.04R, rồi chạy thẳng lên TP. Lệnh chưa chạm +0.75R nên v1 chưa dời SL và giữ được lệnh tới TP. Đây là lệnh lớn nhất trong cả mẫu.

**c) Giai đoạn trước hòa vốn: anh cắt tay tốt hơn (−1.78R cho v1, 9 lệnh: anh hơn ở 7 lệnh, v1 hơn ở 2)**

| Lệnh | Anh | v1 | v1 thoát vì |
|---|---|---|---|
| XAUUSD 27/10 | +0.02 (cắt sau 1.6 giờ) | −0.80 | gãy cấu trúc |
| BTCUSD 03/08 | +0.11 | −0.29 | quay về entry |
| USDJPY 05/10 | +0.01 (cắt sau 18 phút) | −0.38 | gãy cấu trúc |
| USDJPY 16/07 | −0.05 | −0.31 | gãy cấu trúc |
| USDJPY 15/10 | −0.77 | −1.00 | SL gốc (v1 không có tín hiệu thoát) |
| USDJPY 12/10 | +0.01 | −0.20 | quay về entry (sau 59 giờ) |
| BTCUSD 10/08 | +0.08 | −0.04 | quay về entry |
| **USDJPY 16/10** | −0.33 | **−0.07** | quay về entry |
| **BTCUSD 19/10** | −0.39 | **+0.01** | phá vỡ giả |

Lý do: anh thoát **ngay quanh entry**, còn v1 phải **chờ nến H1 đóng cửa** dưới entry hoặc dưới đáy fractal, nên thường thoát thấp hơn. Tính trên 9 lệnh, mỗi lệnh v1 thoát kém anh trung bình 0.2R.

Em đã thử cho v1 thoát ngay khi giá chạm entry thay vì chờ nến H1 đóng: tổng giảm còn 19.5R, vì nhiều lệnh bị quét rồi chạy tiếp tới TP. Vậy **chưa có cách cơ học đơn giản nào bắt chước được cái anh làm ở giai đoạn này**.

**d) v1 thoát "quay về entry" đúng lệnh sẽ thắng (−2.15R cho v1, 1 lệnh)**

XAUUSD 26/05: lệnh lên +0.56R, rồi nến H1 lúc 06:00 sáng 27/05 đóng cửa ở entry, nên v1 đóng ở −0.01R. Anh giữ và lệnh chạm TP +2.14R. Đây là cái giá của quy tắc "quay về entry". Ở mục 7, quy tắc này gần như không thay đổi tổng R nhưng giảm sụt giảm từ −5.3R xuống −3.2R và giảm lệnh mất đủ 1R từ 3 xuống 1.

**e) v1 bị quét ở hòa vốn, anh chốt lời tay trước đó (−1.54R cho v1, 3 lệnh)**

| Lệnh | Anh | v1 |
|---|---|---|
| XAUUSD 23/09 | chốt +0.67 | lên +0.96 rồi quét ở entry (0) |
| XAUUSD 13/07 | chốt +0.34 | quét ở entry nhưng **trượt tới −0.33**, vì tin CPI lúc 19:30 ngày 14/07 |
| USDJPY 19/11 | chốt +0.20 | lên +1.17 rồi quét ở entry (0) |

Đây là chỗ v1 không cho đóng tay sau khi đã dời hòa vốn. Lệnh 13/07 cho thấy **quy tắc tin đỏ (V.3) có thể quan trọng**: SL ở entry vẫn có thể trượt khi ra tin.

**f) Các nhóm nhỏ**
- USDJPY 21/10: anh giữ tới 2.78R, v1 chốt ở 2.5R.
- USDJPY 11/11: anh chốt +1.81R trước cuối tuần, v1 đóng tối thứ Sáu ở +1.46R.
- XAUUSD 22/05: anh cắt −0.16R, v1 giữ tới tối thứ Sáu được +0.23R.

### 14.4 Theo tháng

| Tháng | 05 | 06 | 07 | 08 | 09 | 10 | 11 |
|---|---|---|---|---|---|---|---|
| Số lệnh | 3 | 4 | 6 | 5 | 2 | 12 | 3 |
| Anh | +4.05 | +4.23 | +6.10 | +4.16 | +0.72 | **−0.01** | +2.05 |
| v1 | +2.72 | +5.16 | +6.25 | +4.66 | −0.05 | **−1.40** | +3.96 |

- v1 kém anh rõ nhất ở tháng 5 (lệnh 26/05) và tháng 10.
  - Tháng 10 có nhiều lệnh thua ở giai đoạn trước hòa vốn. Anh cắt quanh entry, còn v1 chờ nến H1 đóng.
- v1 hơn anh rõ nhất ở tháng 11 (lệnh 30/11).

### 14.5 Lưu ý khi đọc

Các thông số của v1 (TP 2.5R, hòa vốn +0.75R, quay về entry +0.3R) được chọn trên chính 35 lệnh này. Vì vậy con số "v1 bằng anh" hơi thiên về phía v1. Theo mục 8, áp dụng ra ngoài mẫu thì v1 có thể thấp hơn khoảng 0.05–0.17R/lệnh.

### 14.6 Điều rút ra khi áp dụng v1

1. **Phần v1 cải thiện là thông số TP và mức dời hòa vốn.** Đó là hai thứ dễ làm đúng nhất, chỉ cần đặt lệnh đúng ngay từ đầu:
   - đặt TP ở 2.5R;
   - chỉ dời SL về entry khi giá chạm +0.75R, không dời ở +0.5R.
2. **Phần v1 trả giá là giai đoạn trước hòa vốn.** Thoát theo nến H1 đóng cửa thường kém hơn anh cắt tay khoảng 0.2R/lệnh. Đây là cái giá của việc làm cơ học, đổi lại không phải phán đoán.
3. **Sau hòa vốn v1 không cho chốt tay.** Trong mẫu, điều này mất 1.54R ở 3 lệnh, nhưng lại được 3.28R nhờ để lệnh chạy tới TP 2.5R.
4. Câu hỏi để mở: có quy tắc cơ học nào cho giai đoạn trước hòa vốn tốt bằng anh cắt tay không? Ví dụ: thoát khi giá chạm entry sau một số giờ, hoặc dùng nến M15 thay H1. Cần thêm lệnh mới để thử, tránh tiếp tục tối ưu trên cùng 35 lệnh.

## 15. Có đẩy TP xa hơn 2.5R, hoặc rút ngắn SL được không? (08/12/2026)

Số liệu ở `output/v1_evaluation.json`, mục `sl_tp`.

Cách tính khi rút ngắn SL:
- SL mới = f × khoảng SL gốc (ví dụ f = 0.8 nghĩa là SL ngắn hơn 20%).
- 1R mới vẫn là 1% tài khoản, vì lot sẽ tăng lên tương ứng. Vì vậy tổng R các phương án so được trực tiếp với nhau.
- Mọi ngưỡng của v1 (hòa vốn +0.75R, quay về entry +0.3R, gãy cấu trúc −0.5R, TP) tính theo R mới.
- "Giữ giá" nghĩa là TP vẫn đặt ở đúng mức giá của TP 2.5R cũ, nên tính theo R mới thì TP xa hơn (2.5/f).

### 15.1 Lệnh chạm TP 2.5R còn chạy tiếp được bao xa?

Nếu không có TP, 9 lệnh chạm TP 2.5R lên được tới mức sau, trước khi bị quét ở entry, bị đóng tối thứ Sáu hoặc hết dữ liệu:

| Lệnh | Lên cao nhất | Nếu không có TP thì kết thúc ở |
|---|---|---|
| USDJPY 29/06 | 2.63R | 0 (quét ở entry) |
| XAUUSD 05/08 | 3.07R | +2.73 (thứ Sáu) |
| XAUUSD 14/05 | 3.31R | +2.27 (thứ Sáu) |
| USDJPY 20/07 (2 lệnh) | 3.34R / 3.39R | +2.81 / +2.85 (thứ Sáu) |
| USDJPY 30/11 | 3.60R | dữ liệu dừng ở +2.34 |
| USDJPY 21/10 | 3.63R | +2.24 (thứ Sáu) |
| BTCUSD 18/08 | 7.55R | +6.45 (thứ Sáu) |
| BTCUSD 01/06 | 13.39R | dữ liệu dừng ở +10.65 (lệnh vẫn đang mở) |

Tóm lại:
- 8/9 lệnh lên được ≥ 3R.
- 4/9 lệnh lên được ≥ 3.5R.
- Chỉ 2/9 lệnh lên được ≥ 4R, cả 2 đều là BTCUSD.

Phần lớn lệnh dừng ở khoảng 3–3.6R rồi quay đầu.

### 15.2 Đẩy TP xa hơn (giữ nguyên SL)

| TP | Tổng R | Số lệnh chạm TP | v1 hơn hay kém | Xác suất tốt hơn v1 |
|---|---|---|---|---|
| 2.0R | 16.79 | 9 | −4.50 | 0% |
| **2.5R (v1)** | **21.29** | 9 | | |
| 3.0R | 22.79 | 8 | +1.50 | 70% |
| 3.5R | 23.45 | 4 | +2.16 | 76% |
| 4.0R | 22.03 | 2 | +0.74 | 60% |
| 5.0R | 24.03 | 2 | +2.74 | 74% |

Trên giấy, TP xa hơn có cộng thêm một chút, nhưng **không đáng tin**:
- **TP 3R:** 8 lệnh được thêm +0.5R. Nhưng chỉ cần 1 lệnh như USDJPY 29/06 (lên 2.63R rồi quay về entry) là mất 2.5R. Lợi thế chỉ dựa vào đúng 1 lệnh.
- **TP 3.5–5R:** phần lớn lệnh không chạm tới TP. Chúng bị đóng tối thứ Sáu ở khoảng 2.2–2.9R, có khi thấp hơn TP 2.5R. Phần hơn chủ yếu đến từ 2 lệnh BTCUSD.
- **Kiểm định chéo** (chọn TP tốt nhất trên 6 tháng, áp lên tháng còn lại): ra **+21.03R, không hơn v1 (+21.29R)**. Nghĩa là áp dụng ra ngoài mẫu thì đẩy TP không mang lại gì thêm.

### 15.3 Rút ngắn SL

**Lệnh thắng từng âm sâu tới đâu?** Đây là 9 lệnh chạm TP:
- 3 lệnh âm rất sâu rồi mới thắng: XAUUSD 14/05 (−0.90R), USDJPY 21/10 (−0.84R), BTCUSD 01/06 (−0.77R). Riêng 3 lệnh này mang về **+7.5R**.
- 6 lệnh còn lại chỉ âm tối đa −0.03 đến −0.44R.

Rút SL ngắn hơn khoảng 0.77R là mất cả 3 lệnh này.

| SL so với gốc | TP 2.5R | TP giữ giá cũ | TP 3.5R | Lệnh mất đủ −1R | Sụt giảm tối đa |
|---|---|---|---|---|---|
| **100% (v1)** | **21.29** | 21.29 | 23.45 | 1 | −3.16 |
| 90% | 20.84 | 23.34 | 25.86 | 2 | −3.72 |
| 80% | 12.49 | 16.24 | 14.99 | 3 | −4.83 |
| 75% | 10.03 | 13.64 | 14.47 | 4 | −4.55 |
| 70% | 10.34 | 15.28 | 14.92 | 5 | −5.19 |
| 60% | 9.75 | 18.01 | 14.67 | 6 | −5.72 |
| 50% | 6.75 | 17.17 | 11.76 | 7 | −7.42 |

- **Từ 80% trở xuống: kém hơn rõ rệt**, kể cả khi đẩy TP ra xa. Số lệnh mất đủ 1R tăng từ 1 lên 3–7 lệnh, sụt giảm tăng lên −4.8 đến −7.4R.
- **SL 90% trông có vẻ tốt hơn** (+23.3R nếu giữ giá TP cũ, +25.9R nếu TP 3.5R), **nhưng đây là ảo giác.** Lệnh XAUUSD 14/05 âm sâu nhất đúng −0.8997R. Với SL 90% (−0.9R), nó **sống sót chỉ nhờ 0.0003R**, tức 0.017 USD trên giá vàng (chưa tới 2 point), nhỏ hơn cả spread. Rút SL thêm một chút nữa là mất lệnh đó:

| SL so với gốc | 100% | 95% | 92% | 90% | **89.9%** | 89% | 85% | 80% |
|---|---|---|---|---|---|---|---|---|
| TP giữ giá cũ | 21.29 | 22.02 | 22.80 | 23.34 | **19.58** | 19.80 | 22.09 | 16.24 |
| TP 3.5R | 23.45 | 24.60 | 25.81 | 25.86 | **21.37** | 21.39 | 23.06 | 14.99 |

  Kết quả nhảy lên xuống vài R chỉ vì một lệnh, nên không có mức SL ngắn hơn nào ổn định. Bootstrap và kiểm định chéo đều không thấy được kiểu "vách đá" này, vì nó nằm trong đúng 1 lệnh.
- **SL ngắn còn tốn chi phí hơn.** Lot lớn hơn nên phí và spread, tính bằng R, tăng theo tỷ lệ 1/f. Ví dụ SL 50% thì chi phí tính bằng R gấp đôi.

### 15.4 Kết luận

- **Không nên rút ngắn SL.** Khoảng SL hiện tại vừa đủ để giữ được 3 lệnh lớn từng âm tới −0.77 đến −0.90R. Mọi phương án SL ngắn hơn hoặc kém rõ, hoặc chỉ tốt hơn nhờ may ở đúng 1 lệnh.
- **Chưa nên đẩy TP xa hơn 2.5R.** TP 3R là ứng viên đáng theo dõi nhất (8/9 lệnh lên được 3R). Nhưng lợi thế chỉ +1.5R, dựa trên 1 lệnh, và kiểm định chéo không thấy cải thiện.
- **Cách kiểm tra lại sau này:** không cần anh ghi chép thêm gì. Mỗi lần crawl lệnh mới, `python evaluate.py` sẽ tự đo xem lệnh chạm 2.5R có lên tiếp được 3R hay 3.5R không (mục `tp_runup`). Sau 30–50 lệnh mới, nếu tỷ lệ lên được 3R vẫn khoảng 8/9 thì có cơ sở để đổi TP lên 3R.

## 16. Thêm quy tắc "lãi +2R thì dời SL lên +0.9R" (10/12/2026)

**Quy tắc:** giá chạm +2R (chỉ cần chạm) thì dời SL lên +0.9R. Áp dụng từ nến M1 kế tiếp, giống cách dời hòa vốn. Trong code là `lock_at=2.0`, `lock_to=0.9` trong `V1`.

**Vì sao thêm:** anh hỏi các lệnh thắng 2.5R có lệnh nào chạm 2R rồi quay về 1R không. Kiểm tra trên nến M1:
- 9 lệnh chạm 2R thì cả 9 đều đi tiếp tới TP 2.5R.
- Sau khi chạm 2R, lệnh lùi sâu nhất là USDJPY 21/10, về **+1.10R**. Các lệnh khác đều giữ trên +1.3R.
- Không có lệnh nào chạm 2R mà không tới TP.

**Kết quả trên 35 lệnh:** vẫn **+21.29R**, không lệnh nào đổi kết quả. Đã đối chiếu với bản mô phỏng độc lập (tính bằng giá) ở ngưỡng 2R, 1.2R và 1R: khớp từng lệnh.

**Đổi ngưỡng thì sao:**

| Ngưỡng dời | SL dời lên | Tổng R | Số lệnh bị đóng ở mức dời |
|---|---|---|---|
| +1.5R | +0.9R | 15.93 | 4 |
| +1.8R | +0.9R | 21.29 | 0 |
| **+2R (v1)** | **+0.9R** | **21.29** | 0 |
| +2.2R | +0.9R | 21.29 | 0 |
| +2R | +0.5R / +1.0R | 21.29 | 0 |
| +2R | +1.5R | 16.29 | 5 |

- Dời từ +1.8R trở lên, hoặc dời SL lên tối đa +1R: không đổi gì trên mẫu này.
- Dời sớm (ở +1.5R) hoặc dời SL lên quá cao (+1.5R): mất 5–5.4R, vì các lệnh thắng thường lùi về khoảng +1.3–1.75R trước khi lên TP.
- Mức +2R → +0.9R nằm giữa vùng an toàn, cách mức lùi sâu nhất (+1.10R) khoảng 0.2R.

**Khi TP xa hơn 2.5R** (bổ sung cho mục 15.2):

| TP | Không có quy tắc | Có quy tắc +2R → +0.9R |
|---|---|---|
| 2.5R (v1) | 21.29 | 21.29 |
| 3.0R | 22.79 | 23.69 |
| 3.5R | 23.45 | 24.35 |
| 4.0R | 22.03 | 22.93 |
| 5.0R | 24.03 | 24.93 |

Với TP từ 3R trở lên, quy tắc cứu được đúng 1 lệnh: USDJPY 29/06 lên +2.63R rồi quay về entry, nay đóng ở +0.9R thay vì 0R. Quy tắc này làm việc đẩy TP lên 3R bớt rủi ro hơn, nhưng kết luận ở mục 15.4 vẫn giữ: chờ thêm 30–50 lệnh rồi mới xét.

**Lưu ý:** trên mẫu này quy tắc chưa kích hoạt lần nào, nên chưa có bằng chứng nó làm tăng R. Tác dụng của nó là chặn trường hợp lệnh đã lãi 2R quay ngược về hòa vốn.
