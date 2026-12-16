# Câu hỏi nghiên cứu về cách thực thi lệnh

File này ghi lại những câu anh hỏi khi phân tích dữ liệu, kèm câu trả lời theo dữ liệu tại thời điểm đó. Mục đích là đối chiếu với bộ quy tắc trong `tradingrules&journal/` (file Word là bản mới nhất, 04/11/2026).

- Mọi số liệu tính bằng **R**, cho các lệnh vào từ **01/05/2026**: 47 lệnh có SL, mỗi lệnh có nến M1 tới 72 giờ sau khi đóng. Lệnh Buy tính theo giá BID, lệnh Sell theo giá ASK.
- "SL gốc" là SL đầu tiên của lệnh, tức mốc −1R.
- Các con số dưới đây được tính bằng script tạm, chưa có trong `analyze.py`. Khi dữ liệu thay đổi thì phải tính lại.
- Mẫu còn nhỏ, nên mọi kết luận ở đây là **gợi ý để kiểm tra tiếp**, chưa phải quy tắc.

---

## Phần A. Giai đoạn mới vào lệnh (khó nhất, nhiễu nhất)

### A1. Lệnh từng âm từ 0.5R tới 0.95R, sau đó có lên được +2R không? (03/12/2026)

- Có 9 lệnh từng âm trong khoảng này, tính trước khi lệnh chạm +2R hoặc chạm SL gốc.
  - **3 lệnh lên được +2R**: XAUUSD Sell 14/05, BTCUSD Sell 01/06, USDJPY Sell 21/10. Cả 3 đi tiếp tới +3R.
  - 6 lệnh còn lại sau 72 giờ vẫn chưa chạm +2R, cũng chưa chạm SL gốc.
- Tính chung, có 30 lệnh từng âm quá 0.5R, kể cả các lệnh sau đó chạm SL gốc. Chỉ **3/30 lệnh (10%) lên được +2R**, còn 20 lệnh chạm SL gốc.

### A2. Có bao nhiêu lệnh chỉ âm dưới 0.5R trước khi lên +2R? (03/12/2026)

- Có **11/14 lệnh** lên được +2R chỉ âm dưới 0.5R trước đó (khoảng 80%).
- Nhìn từ phía ngược lại: có 17 lệnh chỉ âm dưới 0.5R, thì 11 lệnh lên được +2R (65%). Trong khi đó, lệnh âm quá 0.5R chỉ 10% lên được +2R.
- Có 3 lệnh anh ra ở hòa vốn trong khi giá sau đó vẫn lên +2R: GBPUSD 01/05, BTCUSD 12/06, USDJPY 30/11.

### A3. Có bao nhiêu lệnh anh giữ qua mức âm hơn 0.5R mà vẫn thắng? (04/12/2026)

Có 14 lệnh từng âm quá 0.5R trong lúc anh còn giữ:

| Kết quả | Số lệnh |
|---|---|
| Thắng khoảng +2R | 3 |
| Cắt tay, mất từ −0.05R tới −0.77R | 6 |
| Bị quét ở hòa vốn | 1 |
| Chạm SL gốc | còn lại, đều là GBPUSD trong tuần đầu tháng 5 |

3 lệnh thắng là:
- **XAUUSD Sell 14/05**: âm sâu nhất −0.90R, chạm đúng TP (+2.07R).
- **BTCUSD Sell 01/06**: âm sâu nhất −0.77R, đóng tay đúng mức TP (+2.10R).
- **USDJPY Sell 21/10**: âm sâu nhất −0.84R, đóng tay ở +2.78R, giá chưa tới TP 3.03R.

**Từ 08/05/2026 tới nay, không lệnh nào lỗ đủ 1R.**

### A4. Lệnh anh cắt sớm thì bao nhiêu phần trăm là cắt đúng? (04/12/2026)

"Đúng" nghĩa là sau khi anh cắt, giá chạy tới SL gốc (−1R). Khi đó việc cắt sớm tiết kiệm được phần chênh giữa mức cắt thực tế và −1R.

Em xét các lệnh đóng tay dưới +0.3R: 22 lệnh, bỏ 1 lệnh vì dữ liệu TP gốc bị lỗi.

| Sau khi anh cắt | Số lệnh | Phần R |
|---|---|---|
| Giá chạy tới SL gốc (cắt **đúng**) | 14 | tiết kiệm +11.3R |
| Giá chạy tới TP gốc (cắt **sai**) | 1 (BTCUSD 12/06) | mất −2.0R |
| Sau 72 giờ chưa chạm SL hay TP gốc | 7 | khoảng +1.2R, tính theo giá cuối |

- Trong các lệnh có kết quả rõ, anh **cắt đúng 14/15 lệnh (93%)**.
- Riêng các lệnh cắt khi đang lỗ: 8 đúng, 0 sai, 2 chưa rõ.
- Lệnh cắt đúng thường chạm SL gốc khoảng 9 giờ sau khi anh cắt (trung vị).
- Lưu ý: ở vài lệnh đóng quanh hòa vốn, SL lúc đó đã được dời về entry. Nếu không đóng tay, lệnh đó thường chỉ mất 0R, nên phần "tiết kiệm" thật ở nhóm này nhỏ hơn con số trong bảng.

### A5. Quy tắc "lãi +0.5R thì dời SL về entry, kể cả khi nến chưa đóng" có hợp lý không? (04/12/2026)

**Trong thực tế:** anh dời SL về entry ở 19 lệnh, và chỉ **3 lần bị quét**:
- GBPUSD 01/05 09:01: dời khi lãi +0.82R. Sau đó giá chạy về SL gốc, nên lần này dời hòa vốn **cứu được 1R**.
- GBPUSD 01/05 18:05: dời khi lãi +1.18R. Sau đó giá chạy tới TP, **mất khoảng 2R**.
- USDJPY Buy 30/11: dời khi lãi +0.61R, lúc 14:37 ngày 01/12. Tám phút sau giá chạm đúng SL hòa vốn (chỉ xuống tới +0.03R), rồi lên +2R lúc 01:16 ngày 02/12 và lên tới đỉnh +3.6R. **Mất khoảng 2.1R.**

**Thử thay đổi, giữ nguyên mọi thứ khác anh đã làm:**

| Thay đổi | Tổng | So với thực tế | Số lệnh bị ảnh hưởng |
|---|---|---|---|
| Thực tế | +17.9R | | |
| Chỉ dời SL về entry khi lãi từ +0.75R | +20.1R | +2.1R | 1 |
| Chỉ dời SL về entry khi lãi từ +1.5R | +21.1R | +3.2R | 3 |
| Lãi +0.5R thì dời SL lên −0.5R, chỉ về entry khi lãi +1.5R | +21.6R | +3.7R | 3 |

**Áp dụng quy tắc tự động cho cả 47 lệnh**, không tính đóng tay:

| Cách dời hòa vốn | Tổng |
|---|---|
| Dời ở +0.5R | +6.5R (tệ nhất) |
| Không dời | +10.5R |
| Dời ở +0.75R | +11.2R |
| Dời ở +1R | +8.6R |

**Gợi ý:** dời hòa vốn muộn hơn (khoảng +0.75R tới +1R), hoặc ở +0.5R chỉ dời SL lên một phần. Nhưng phần chênh chỉ đến từ 1–3 lệnh, nên chưa đủ để đổi quy tắc.

### A6. Lệnh đã lãi +0.5R có hay quay lại −0.5R hoặc −1R không? (04/12/2026)

Đây là lý do có quy tắc dời hòa vốn. Em chỉ nhìn đường giá, không tính việc anh dời SL hay đóng tay. Một lệnh được tính là "chạm TP" khi giá tới TP gốc (khoảng 2R) trước.

**Trong 29 lệnh từng lãi +0.5R trước khi chạm SL gốc:**

| Sau khi lãi +0.5R, trước khi chạm TP | Số lệnh |
|---|---|
| Quay về entry | 17 (59%) |
| Quay về −0.5R | 10 (34%) |
| Quay về tận SL gốc −1R | **7 (24%)** |
| Đi thẳng tới TP, không về entry | 8 (28%) |

Vậy anh nói đúng: **cứ khoảng 4 lệnh đã lãi +0.5R thì có 1 lệnh quay về lỗ đủ 1R.**

**Với 17 lệnh quay về entry**, nếu không dời hòa vốn thì sau đó:
- **7 lệnh chạm SL gốc.** Ở các lệnh này dời hòa vốn cứu được khoảng +7R.
- **5 lệnh chạm TP**: GBPUSD 01/05 18:05, GBPUSD 05/05, XAUUSD 26/05, BTCUSD 12/06, USDJPY 30/11. Ở các lệnh này dời hòa vốn làm mất khoảng −10.5R.
- 5 lệnh chưa rõ sau 72 giờ.

**So sánh theo mức lãi lúc dời hòa vốn:**

| Dời hòa vốn khi lãi | Số lệnh đạt mức đó | Quay về entry | Rồi chạm SL gốc (cứu được) | Rồi chạm TP (mất) | Ước tính |
|---|---|---|---|---|---|
| +0.5R | 29 | 17 | 7 → +7R | 5 → khoảng −10.5R | **khoảng −3.5R** |
| +0.75R | 26 | 12 | 6 → +6R | 2 → khoảng −4.2R | **khoảng +1.8R** |
| +1R | 21 | 6 | 2 → +2R | 2 → khoảng −4.2R | khoảng −2.2R |

**Phát hiện đáng chú ý:** cả 5 lệnh "quay về entry rồi vẫn chạm TP" đều **không xuống tới −0.5R**. Còn 7 lệnh về tận SL gốc thì đều đi qua −0.5R. Nếu ở +0.5R chỉ dời SL lên **−0.5R**, chứ không về thẳng entry, thì:
- 7 lệnh về SL gốc mỗi lệnh chỉ mất 0.5R, tiết kiệm khoảng +3.5R.
- 5 lệnh thắng vẫn giữ được.
- 3 lệnh "chưa rõ" (XAUUSD 13/07, BTCUSD 03/08, BTCUSD 19/10) sẽ bị cắt ở −0.5R. Thực tế anh đóng các lệnh này ở +0.34R, +0.11R và −0.39R.

Mẫu chỉ có 29 lệnh. Đây là ứng viên tốt để theo dõi, chưa phải quy tắc.

### A7. Lệnh âm quá 0.5R trước khi từng lãi được +0.5R thì xử lý thế nào? (04/12/2026)

Có **23 lệnh** âm tới −0.5R trước khi từng lãi được +0.5R. Đây là các lệnh xấu ngay từ đầu. Nếu chỉ nhìn đường giá, không tính việc anh làm gì:

| Diễn biến sau đó | Số lệnh |
|---|---|
| Đi thẳng về SL gốc | 10 |
| Hồi về entry, rồi vẫn về SL gốc | 5 |
| Hồi về entry, sau 72 giờ chưa rõ | 5 |
| **Chạm TP**: XAUUSD 14/05, BTCUSD 01/06, USDJPY 21/10 | **3 (13%)** |

13/23 lệnh có hồi về entry, nên nhìn thì giống "nhiều lệnh quay lên". Nhưng chỉ 3 lệnh đi tiếp tới TP, và chỉ 4 lệnh lên được +1R.

**Các cách xử lý cho riêng nhóm này** (tổng R của 23 lệnh; trong ngoặc là 18 lệnh từ 08/05):

| Cách xử lý | Tổng |
|---|---|
| **Anh thực tế (phán đoán tay)** | **−0.6R (+3.6R)** |
| Hồi lên +0.5R thì dời SL về entry | −6.4R (−3.4R) |
| Cắt khi nến H1 đóng cửa ≤ −0.75R | −7.8R (−2.8R) |
| Cắt khi nến H4 đóng cửa ≤ −0.75R | −8.1R (−3.1R) |
| Giữ nguyên SL/TP gốc | −9.2R (−4.2R) |
| Hồi về entry thì đóng | −10.3R (−7.3R) |
| Hồi về entry thì dời SL về entry | −10.5R (−7.4R) |
| Cắt khi nến H4 đóng cửa ≤ −0.5R | −10.6R (−6.1R) |
| Cắt ngay ở −0.5R | −11.5R (−9.0R) |
| Cắt khi nến H1 đóng cửa ≤ −0.5R | −14.8R (−10.3R) |
| Âm 0.5R thì kéo SL lên −0.75R | −15.9R (−12.1R) |

**Kết luận:**
- Nhóm lệnh này là nơi anh giỏi nhất: hơn cách giữ nguyên SL/TP khoảng **+8.6R**, và hơn mọi quy tắc dựa trên khoảng cách giá ít nhất +5.8R.
- Không quy tắc nào chỉ dựa vào khoảng cách giá tính bằng R, hay giá đóng nến H1/H4, tách được 3 lệnh thắng ra khỏi 20 lệnh còn lại.
- Thông tin anh dùng để quyết định nằm ở **cấu trúc biểu đồ**, không nằm ở mức R. Muốn biến nó thành quy tắc thì phải ghi lại lý do giữ hoặc cắt ở từng lệnh.
- Thời gian để chạm −0.5R không giúp phân biệt: cả 3 lệnh thắng đều chạm −0.5R trong vòng 5 giờ đầu, giống như các lệnh GBPUSD thua đầu tháng 5.

#### A7b. Nếu bỏ 2 lệnh thắng XAUUSD 14/05 và USDJPY 21/10 thì nên cắt cứng ở −0.5R hay giữ tới SL gốc? (04/12/2026)

Đây là 2 lệnh đã âm gần 1R rồi vẫn chạy tới TP. Hãy giả sử chúng không tồn tại.

| Nhóm 23 lệnh ở A7 | Anh thực tế | Giữ tới SL gốc | Cắt cứng ở −0.5R |
|---|---|---|---|
| Dữ liệu thật | **−0.6R** | −9.2R | −11.5R |
| Bỏ 2 lệnh đó (21 lệnh) | **−5.4R** | −14.3R | −10.5R |
| Toàn bộ lệnh, dữ liệu thật (47) | **+17.9R** | +9.3R | +7.0R |
| Toàn bộ lệnh, bỏ 2 lệnh đó (45) | **+13.1R** | +4.2R | +8.0R |

- **Chỉ cần 2 lệnh là kết luận đảo chiều.** Với dữ liệu thật thì giữ tới SL gốc tốt hơn cắt cứng. Bỏ 2 lệnh đó thì cắt cứng tốt hơn. Vậy với mẫu hiện tại, chọn giữa hai cách này gần như tung đồng xu.
- **Điểm hòa vốn:** từ −0.5R, giữ thêm thì có thể mất thêm 0.5R, hoặc được khoảng +2.9R nếu chạm TP (TP trung bình +2.4R, cộng 0.5R). Vì vậy giữ chỉ đáng khi xác suất chạm TP lớn hơn khoảng **15%**. Dữ liệu thật là 3/18 lệnh có kết quả (17%), tức là sát ngưỡng. Bỏ 2 lệnh kia thì còn 1/16 (6%), và khi đó cắt cứng tốt hơn.
- **Cách anh làm thực tế thắng cả hai cách cứng, trong cả hai trường hợp.** Lý do là anh cắt chọn lọc. Trong nhóm này có 15 lệnh anh cắt tay, trung bình chỉ mất **−0.22R**. Lỗ nhỏ không phải vấn đề. Cái làm tài khoản tụt là những lệnh lỗ đủ −1R.
- **Hướng xử lý:** giữ cách cắt chọn lọc, nhưng viết thành một điểm kiểm tra cố định ở −0.5R, có tiêu chí rõ ràng và có ghi chép. Có thể đóng một nửa khối lượng ở −0.5R để giảm dao động. Cách này không làm tăng lợi nhuận kỳ vọng, vì kết quả nằm giữa cắt hết và giữ hết.

#### A7c. "Anh toàn cắt sớm, có lúc sai, nhưng những lúc không cắt lại thắng." Đó là may hay là kỹ năng? (04/12/2026)

Xét 18 lệnh từ 08/05 trong nhóm A7 (đường giá chạm −0.5R trước khi chạm +0.5R):

| Anh đã làm | Số lệnh | Nếu giữ tới SL/TP gốc thì sau đó |
|---|---|---|
| **Giữ** | 3 | **3 chạm TP** |
| Cắt sau khi giá chạm −0.5R | 5 | 4 chạm SL gốc, 1 chưa rõ, **0 chạm TP** |
| Cắt trước khi giá kịp chạm −0.5R | 10 | 6 chạm SL gốc, 4 chưa rõ, **0 chạm TP** |

- Trong nhóm này anh **chưa cắt nhầm lệnh thắng nào**, và **cả 3 lệnh anh giữ đều thắng**.
- Nếu chọn ngẫu nhiên 3 lệnh để giữ trong 18 lệnh, xác suất chọn trúng đúng cả 3 lệnh thắng chỉ khoảng **1/816 (0.1%)**.
- Đây không phải chuyện "giá tự hồi trước khi anh kịp cắt". Trong lúc anh giữ, 3 lệnh đó nằm dưới −0.5R từ 1.3 tới 4.6 giờ và xuống tới −0.77R, −0.84R, −0.90R. Anh đã chủ động giữ qua giai đoạn đó.
- Lần cắt sai duy nhất trong các lệnh có kết quả rõ (BTCUSD 12/06) thuộc nhóm khác: lệnh đó đã lãi +0.5R trước, rồi anh đóng quanh hòa vốn.
- **Lưu ý:**
  - Mới có 3 lần giữ. Lần giữ tiếp theo có thể thua.
  - Cảm giác "hay cắt sai" có thể do mình nhớ rõ những lần sai hơn những lần đúng.
  - Cần ghi riêng mỗi lần **quyết định giữ** ở −0.5R. Sau 10–15 lần, kiểm tra tỉ lệ thắng của các lần giữ, so với ngưỡng hòa vốn khoảng 15% ở A7b.

#### A7d. Nếu 3 lệnh anh giữ qua mức âm hơn 0.5R mà cũng bị cắt ở −0.5R thì mất bao nhiêu? (04/12/2026)

3 lệnh đó là XAUUSD 14/05 (+2.07R), BTCUSD 01/06 (+2.10R) và USDJPY 21/10 (+2.78R). Nếu cắt cả 3 ở −0.5R, mỗi lệnh mất khoảng 2.6–3.3R, tổng cộng **mất 8.45R**.

| | Thực tế | Nếu cắt cả 3 lệnh ở −0.5R |
|---|---|---|
| Tổng 7 tháng | +17.9R | **+9.5R**, gần mất một nửa |
| Sụt giảm lớn nhất | −3.25R | −3.79R |
| Tháng 5 | +1.0R | −1.6R |
| Tháng 6 | +4.7R | +2.1R |
| **Tháng 10** | −0.4R | **−3.7R** |

Tháng 10 có 9 lệnh âm, tổng −3.28R. Riêng lệnh USDJPY 21/10 (+2.78R) đã kéo lại gần hết phần âm đó.

**Bài học:** chính 3 lần giữ đó đóng góp gần một nửa tổng lợi nhuận. Quyết định giữ hay cắt ở −0.5R là quyết định có giá trị lớn nhất trong cách quản lý lệnh hiện tại, nên phải ghi chép kỹ nhất.

### A8. Câu hỏi đang mở, chưa tính

- [ ] Dời hòa vốn **khi nến H1 đóng cửa** trên +0.5R hoặc +0.75R, thay vì ngay khi giá chạm mức đó. Có thể dựng nến H1 từ nến M1 sẵn có để thử.
- [ ] Dời SL lên một phần (−0.5R hoặc −0.25R) thay cho dời thẳng về entry. Cần thêm lệnh để thử lại.
- [ ] Khi nào cắt tay là đúng? Cần anh ghi **lý do** mỗi lần cắt, ví dụ: cấu trúc bị phá, nến đóng ngược, có tin, đi ngang quá lâu. Sau đó mới biến được việc cắt tay thành quy tắc.
- [x] Nếu cắt khi nến H1 đóng cửa dưới −0.5R, kết quả so với cắt tay thực tế ra sao? Đã tính ở A7: tệ hơn nhiều.
- [ ] Với nhóm lệnh ở A7 (âm −0.5R trước khi lãi +0.5R): anh dựa vào gì để quyết định giữ hay cắt? Gợi ý những thứ nên ghi: cấu trúc H1/H4 có bị phá bởi giá đóng nến không, mức vô hiệu hóa của setup, tin tức, phiên giao dịch, thời gian lệnh đã chạy.

---

## Phần B. Toàn bộ cách quản lý lệnh

### B1. Có quy tắc tự động nào tốt hơn cách anh tự quản lý không? (03/12/2026)

**Chưa có.** Thực tế anh được +17.9R, phát lại trên nến cho ra +18.1R.

| Quy tắc thay thế | Tổng |
|---|---|
| Đặt SL/TP ban đầu rồi để yên | +10.5R |
| Không đóng tay | +7.5R |
| TP cố định 4R | +9.1R |
| Thoát nếu sau vài giờ chưa chạy | âm |
| Cắt lỗ cứng ở −0.5R, chồng lên cách anh quản lý | khoảng −7R so với thực tế |

Đóng tay đóng góp khoảng **+10.4R**. Phần lớn đến từ các lần đóng khi đang lỗ (+4.3R) và quanh hòa vốn (+2.7R).

### B2. Mỗi lệnh đi được bao xa trước khi chạm SL gốc? (03/12/2026)

- 45% số lệnh đi tới +1R.
- 30% đi tới +2R.
- 19% đi tới +3R.
- Chỉ 6% đi tới +4R.

Vì vậy TP khoảng 2–2.5R là hợp lý. Kéo TP xa hơn 3R hầu như không được thêm gì.

### B3. Cần bao nhiêu lệnh thì mẫu mới đủ? (03/12/2026)

Hiện trung bình mỗi lệnh được +0.38R, độ lệch chuẩn 1.06R.

| Câu hỏi | Số lệnh cần |
|---|---|
| Phương pháp có lợi thế thật không? | 50–80. Hiện đã có ý nghĩa thống kê: khoảng tin cậy +0.13R tới +0.64R mỗi lệnh |
| Lợi thế bao nhiêu R mỗi lệnh? | 100–150 |
| Quy tắc quản lý A có tốt hơn B không? | 200–300 |
| Mã, phiên hay setup nào tốt hơn? | 30–50 lệnh mỗi nhóm |

Với nhịp khoảng 7 lệnh mỗi tháng, sẽ có 100 lệnh vào khoảng giữa năm 2027.

---

## Phần C. Tư duy: phương pháp là một thí nghiệm (04/12/2026)

**Ý của anh:** trading là xác suất. Phải có một khung thực thi cố định và tuân thủ nó cho mọi lệnh, thì phân phối kết quả mới có ý nghĩa. Mỗi lệnh là một phép thử Bernoulli. Mục tiêu là tìm cách ít rủi ro nhất mà vẫn có lợi nhuận tốt.

**Phản biện của em:**

1. **Đúng ở cốt lõi.** Nếu không cố định quy tắc thì không đo được gì cả.
2. **Không phải phép thử Bernoulli.**
   - Kết quả của một lệnh không chỉ có thắng hoặc thua, mà là cả một dải R: −1, khoảng 0, +0.5, +2, +3…
   - Các lệnh cũng không độc lập: cùng ý tưởng vào nhiều lần, nhiều lệnh USDJPY dồn vào tháng 10, thị trường đổi trạng thái theo thời gian.
   - Hệ quả: độ dao động thật lớn hơn ước tính, và cần nhiều mẫu hơn.
3. **Dữ liệu hiện tại đi ngược với ý "tuân thủ máy móc là tốt nhất".**
   - Phần lời lớn nhất của anh đến từ phán đoán tay: cắt đúng 14/15 lần, đóng góp +10.4R.
   - Mọi quy tắc cứng em thử đều thua cách anh đang làm.
   - Cách giải quyết: biến phán đoán thành quy tắc có tiêu chí rõ ràng và có ghi chép. Ví dụ "cắt khi nến H1 đóng cửa phá cấu trúc", thay vì "cắt khi thấy không ổn".
4. **Đang tối ưu liên tục thì không có mẫu.**
   - Mỗi lần đổi quy tắc là mẫu bắt đầu lại từ đầu.
   - Nên đánh **số phiên bản** cho bộ quy tắc, giữ nguyên ít nhất 30–50 lệnh rồi mới đổi, và gắn phiên bản vào từng lệnh.
5. **Dễ khớp quá với dữ liệu cũ.**
   - Chọn quy tắc có số đẹp nhất trên 47 lệnh thì gần như chắc chắn sẽ kém hơn khi áp vào tương lai.
   - Nên chọn quy tắc có lý do hợp lý, và các mức lân cận cũng cho kết quả tốt (ví dụ dời hòa vốn ở +0.75R và +1R đều ổn).
6. **"Ít rủi ro nhất" cần một thước đo cụ thể.** Ví dụ:
   - Tổng R chia cho mức sụt giảm lớn nhất.
   - Lợi nhuận kỳ vọng mỗi lệnh, với điều kiện mức sụt giảm không quá X R.
   - Phần lớn rủi ro thật nằm ở **khối lượng vào lệnh**, không chỉ ở cách quản lý lệnh.
7. **Mức độ tuân thủ cũng là dữ liệu.** Ghi lại mỗi lần làm khác quy tắc để biết kết quả đến từ quy tắc hay từ phần làm khác.

### C2. "Phương pháp cố định cho phép thử i.i.d." và "phá rule ở quản lý lệnh có bền vững 10–30 năm không?" (05/12/2026)

**Ý của anh:** mỗi lệnh là một khoảnh khắc không lặp lại, nên phải cố định phương pháp để các lệnh thành phép thử i.i.d. Anh hay phá rule nhất ở giai đoạn ngay sau khi vào lệnh. Có 3 lệnh anh giữ khi đã âm gần 1R, trái với rule, mà vẫn thắng. Anh lo rằng phá rule không thể đem lại sự ổn định trong dài hạn.

**Phản biện của em:**

1. **Cố định phương pháp không tạo ra i.i.d.** Nó chỉ làm cho *cách chọn mẫu* giống nhau. Thị trường vẫn đổi trạng thái theo thời gian. Thứ thật sự cần là phân phối kết quả đủ ổn định trong từng giai đoạn. Vì vậy phải theo dõi phân phối theo thời gian, không mặc định là nó cố định.
2. **"Mỗi lệnh là duy nhất" không mâu thuẫn với phương pháp.** Phương pháp là cách gom vô số tình huống khác nhau vào một số ít nhóm, chỉ dựa trên những đặc điểm mình cho là quan trọng. Câu hỏi đúng là: các đặc điểm mình chọn có thật sự quyết định kết quả không?
3. **Phe "dùng kinh nghiệm" cũng đang dùng xác suất.** Kinh nghiệm là một bộ phân loại không viết ra giấy. Điểm yếu của nó là không đo được, dễ thay đổi theo cảm xúc, và không tách được kỹ năng với may mắn. Sách thì do người sống sót viết.
4. **Theo văn bản thì giữ lệnh là mặc định, không phải phá rule.** Phần V chỉ cho đóng tay khi có đủ điều kiện: chưa từng đạt +0.1R, về −0.5R, có nến nhấn chìm, và nến H1 đóng phá đáy. Nếu lúc đó chưa có đủ các điều kiện này thì giữ là đúng rule. Ngược lại, phần lớn 15 lần cắt tay (thắng 14/15) có lẽ mới là làm khác rule. **Cần kiểm tra bằng nến:** 3 lệnh giữ đó có đủ điều kiện "gãy cấu trúc" không.
5. **Con số "3/3 lần giữ đều thắng, 1/816" bị phóng đại.** Con số này tính từ 08/05, là mốc chọn sau khi đã thấy dữ liệu. Tính từ 01/05 (A3) thì có thêm khoảng 4 lệnh GBPUSD anh giữ qua −0.5R rồi chạm SL gốc. Thành tích giữ thật sự là khoảng 3 thắng / 4 thua đủ 1R. So với cắt ở −0.5R thì vẫn lời khoảng +8.45R − 2R ≈ **+6.5R**, nên vẫn là kỹ năng, nhưng không hoàn hảo. Ngoài ra, cả 4 lệnh thua đều là GBPUSD, mã nằm ngoài danh sách được phép.
6. **Vấn đề không nằm ở "phá rule hay giữ rule".** Khi phán đoán của anh liên tục thắng rule ở một chỗ cụ thể, nghĩa là rule đang thiếu thông tin mà anh nhìn thấy. Cách xử lý là sửa rule, không phải tăng kỷ luật.
7. **Ổn định nghĩa là quy trình ổn định, không phải hành động máy móc.** Có thể đặt một **điểm quyết định cố định** ở −0.5R: xem một danh sách kiểm tra cố định, chọn giữ hoặc cắt, và ghi lý do *trước khi* biết kết quả. Khi đó phán đoán trở thành một phần của phương pháp, đo được và kiểm tra lại được.
8. **Ranh giới:** chỉ được phán đoán *trong mức rủi ro đã chấp nhận* (không nới SL, không vào thêm, không gồng quá SL gốc), và chỉ ở chỗ dữ liệu đã chứng minh phán đoán tốt hơn rule (quản lý lệnh sau khi vào). Ở khâu vào lệnh, journal cho thấy phán đoán thua: vào lệnh trước khi nến đóng (23/04) và vào lệnh liên tiếp vì cay cú (22/04). Ở khâu đó rule phải là tuyệt đối.
9. **Cỡ mẫu:** mới có khoảng 7 lần quyết định giữ. Cần 15–20 lần có ghi chép thì mới so được với ngưỡng hòa vốn khoảng 15% ở A7b.

### C3. Anh phản biện: tiêu chí phán đoán cũng do mình đặt ra. Nay đúng mai sai thì sao? Lần trước sai mình bỏ, lần sau làm y hệt lại đúng thì sao? (05/12/2026)

**Em đồng ý:** mọi tiêu chí, kể cả rule viết tay, chỉ là giả thuyết. Không tiêu chí nào chắc chắn đúng ở từng lệnh, và có thể hết hiệu quả khi thị trường đổi trạng thái. Lập luận này đúng cho *cả phương pháp*, không riêng gì phán đoán. Nên em rút lại ý "sửa rule theo phán đoán ngay": 7 lần quyết định là chưa đủ để sửa.

**Phản biện của em:**

1. **Nỗi lo thứ hai của anh chính là lý do phải cố định tiêu chí.** Nếu kết quả lệnh sau không phụ thuộc lệnh trước, thì việc đổi cách làm theo kết quả lệnh vừa rồi không giúp đoán đúng lệnh sau. Lợi nhuận kỳ vọng khi đó chỉ là trung bình của hai cách, nên **luôn kém hơn hoặc bằng cách tốt hơn**. Đổi qua đổi lại chỉ thêm nhiễu và thêm hối tiếc.
2. **Một kết quả gần như không chứa thông tin.** Giả sử tỉ lệ thắng thật của lần giữ là 43%:
   - Thua 3 lần liên tiếp có xác suất 18.5%, thua 5 lần liên tiếp có xác suất 6%. Chuỗi sai là chuyện bình thường.
   - Thua 1 lần chỉ làm tỉ số "tiêu chí tốt (43%) / tiêu chí xấu (15%)" giảm còn 0.67 lần. Nghĩa là gần như không đổi gì.
3. **Cần bao nhiêu lần để phân biệt tiêu chí tốt (43%) với tiêu chí hòa vốn (15%)?** Với 20 lần quyết định giữ, đặt quy tắc từ trước: **thắng ≤ 4 lần thì bỏ tiêu chí**.
   - Nếu tiêu chí thật sự tốt, xác suất bỏ nhầm là 2.9%.
   - Nếu tiêu chí thật sự chỉ hòa vốn, xác suất giữ nhầm là 17%.
4. **Muốn biết mình "làm y hệt" hay không thì phải ghi tiêu chí.** Nếu phán đoán không viết ra, trí nhớ sẽ tự sửa lại câu chuyện, nhớ lần sai rõ hơn lần đúng (ví dụ BTCUSD 12/06 so với 14 lần cắt đúng).
5. **Đánh giá quyết định, không đánh giá kết quả.** Có 4 trường hợp: quyết định đúng tiêu chí và thắng; đúng tiêu chí nhưng thua (chấp nhận được); làm sai tiêu chí nhưng thắng (nguy hiểm nhất); làm sai tiêu chí và thua.
6. **Cách làm cụ thể:** mỗi lệnh ghi song song *rule viết tay nói gì* và *anh làm gì, lý do gì*. Như vậy có sẵn phép so sánh mà không phải chọn bên nào trước. Chỉ xét lại ở các mốc đã hẹn trước (ví dụ mỗi 20 quyết định), không xét sau từng lệnh.
7. **Rủi ro khi tiêu chí hết hiệu quả thì có giới hạn.** Mỗi lần giữ sai chỉ mất thêm khoảng 0.5R so với cắt ở −0.5R. 20 lần giữ sai liên tiếp, một kịch bản rất tệ, là khoảng 10R, tức khoảng 10% vốn với rủi ro 1% mỗi lệnh. Đau, nhưng không cháy tài khoản. Phải giữ nguyên tắc không bao giờ nới SL gốc.

### C4. Kết luận: cố định phương pháp như thế nào? Quyết định của anh (05/12/2026)

**Hai bên đồng ý:** phải cố định phương pháp. Ở C2 và C3, em không phản đối điều đó. Em chỉ bàn về *cố định cái gì*:
- Phương pháp cố định có thể chứa một điểm quyết định cố định (danh sách kiểm tra + ghi lý do), hoặc hoàn toàn cơ học.
- Cố định không phải là mãi mãi: đánh số phiên bản, giữ nguyên 30–50 lệnh, xét lại theo tiêu chí đặt từ trước.

**Phát hiện chính, anh đồng ý:** thứ tạo ra +17.9R trong 7 tháng **không phải bộ quy tắc trong file Word**, mà là bộ quy tắc *cộng với* các lần anh cắt tay theo cảm nhận. Hiện có hai phương pháp chạy song song: một cái viết trên giấy, một cái anh thật sự làm.

**Quyết định của anh:** quản lý lệnh **hoàn toàn theo quy tắc cơ học**, anh chỉ việc làm theo. Anh không muốn phán đoán theo từng lệnh nữa, vì về lâu dài sẽ rối trí và không chắc chắn chút nào.

**Cái giá phải trả** (đã nói rõ với anh, không bàn lại):
- Thực tế +17.9R. Quy tắc cơ học tốt nhất đã thử khoảng +10.5R (để yên SL/TP) hoặc +11.2R (dời hòa vốn ở +0.75R). Mất khoảng 7R trên 47 lệnh, nhưng lợi thế vẫn dương rõ ràng và không phụ thuộc tâm trạng.
- **Phần V hiện tại có thể là bản yếu nhất để cố định:** dời hòa vốn khi chạm +0.5R chỉ được +6.5R, kém cả không dời (A5). Trước đây phần cắt tay bù lại cho chỗ này, nhưng khi làm máy móc thì không còn gì bù.

**Việc tiếp theo:**
- [x] Mô phỏng **đúng nguyên văn Phần V** trong `backtest.py` (07/12/2026, xem C5).
- [x] Chạy song song các phương án: không dời hòa vốn; dời ở +0.75R; ở +0.5R chỉ dời SL lên −0.5R (C5).
- [x] Chọn phương án **ổn định khi đổi thông số lân cận**, không chọn phương án đẹp nhất trên 47 lệnh (C5).
- [ ] Anh viết lại Phần V thành **v1**, đánh số phiên bản, gắn phiên bản vào từng lệnh, và giữ nguyên ít nhất 30–50 lệnh rồi mới xét lại.

### C5. Phần V nguyên văn chạy cơ học thì ra sao? Phương án nào ổn định hơn? (07/12/2026)

Chạy: `python backtest.py --part5`. 47 lệnh từ 01/05/2026 có nến M1; 36 lệnh thuộc mã được phép theo Phần VI (XAUUSD, BTCUSD, USDJPY). Giữ nguyên điểm vào và SL ban đầu thật, chỉ đổi cách quản lý.

**Định nghĩa em chọn cho các chỗ Phần V còn mơ hồ (anh duyệt):**
- TP cố định 2R, SL gốc 1R. Chạm +0.5R là dời SL về entry, có hiệu lực từ nến M1 kế tiếp.
- Mọi kiểm tra thoát sớm xét trên nến H1 dựng từ M1, kể cả lệnh vào theo khung H4.
- "Nến nhấn chìm ngược chiều": nến đi ngược chiều lệnh, thân bao trùm thân nến trước. Không so râu.
- "Đỉnh/đáy gần nhất": fractal 5 nến trên H1, cao (thấp) hơn 2 nến trước và không thấp (cao) hơn 2 nến sau. Xác nhận khi nến thứ 5 đóng cửa.
- Phá vỡ giả: nến râu có đỉnh ≥ +0.1R và lợi nhuận chưa từng tới +0.5R; râu vượt đỉnh gần nhất nhưng giá đóng không vượt; nến H1 kế tiếp nhấn chìm ngược chiều → đóng ở giá đóng nến đó.
- Gãy cấu trúc: chưa từng chạm +0.1R; đã bị đẩy tới ≤ −0.5R; đã có nến nhấn chìm ngược chiều; nến H1 đóng vượt đáy gần nhất hình thành sau khi vào lệnh → cắt.
- Đóng lệnh lúc 22h thứ Sáu giờ VN (15:00 UTC). Tin đỏ không mô phỏng.

**Kết quả** (tổng R):

| Phương án | 47 lệnh | 36 lệnh mã được phép |
|---|---|---|
| **Phần V nguyên văn** | **+7.8R** | **+11.8R** |
| Phần V, bỏ 2 kiểu thoát sớm | +7.5R | +11.5R |
| Phần V, không đóng tối thứ Sáu | +6.0R | +10.0R |
| Không dời hòa vốn | +9.3R | +13.0R |
| Dời hòa vốn ở +0.75R | +10.2R | +15.2R |
| Dời hòa vốn ở +1R | +7.8R | +15.8R |
| Ở +0.5R dời SL lên −0.5R | +11.9R | +13.5R |

**Phát hiện:**
1. **Hai kiểu thoát sớm gần như không bao giờ xảy ra:** chỉ 1 lần trên 47 lệnh (USDJPY 09/10, cắt ở −0.67R thay vì −1R).
   - Gãy cấu trúc đòi hỏi lệnh **chưa từng chạm +0.1R**, nhưng hầu hết lệnh đều chạm +0.1R trước khi quay xuống. Chỉ 7/47 lệnh đủ điều kiện xét.
   - Phá vỡ giả cần đủ 3 điều kiện cùng lúc nên không lần nào xảy ra.
   - Đổi định nghĩa (fractal 3, 5 hay 7 nến; đỉnh fractal hay đỉnh cao nhất; nhấn chìm so thân hay kiểu kinh điển) thì kết quả chỉ chạy trong khoảng 7.7–7.8R. Như vậy các chỗ mơ hồ **không ảnh hưởng** kết quả.
   - Thực chất, Phần V chạy cơ học = dời hòa vốn ở +0.5R + TP 2R + đóng tối thứ Sáu.
2. **Đóng lệnh tối thứ Sáu có ích**: được thêm +1.8R, vì tránh gap cuối tuần. Nên giữ.
3. **Mức +0.5R là chỗ yếu, đúng như A5.** Với mã được phép, dời hòa vốn ở bất kỳ mức nào từ +0.7R tới +1.1R đều ra 14.2–15.8R, cao hơn +0.5R (11.8R). Kết quả này **ổn định khi đổi thông số lân cận**:
   - Sụt giảm tối đa giữ nguyên (−6.05R).
   - Bỏ lệnh hưởng lợi nhiều nhất thì vẫn hơn +1.5 tới +2R.
   - Xác suất bootstrap tốt hơn Phần V khoảng 86–90%, tức là chưa chắc chắn.
4. "Ở +0.5R dời SL lên −0.5R" đứng đầu trên 47 lệnh, nhưng chủ yếu nhờ GBPUSD. Với mã được phép thì nó kém mức +0.75R, và bỏ lệnh hưởng lợi nhiều nhất thì không còn hơn Phần V. Phương án này không ổn định.
5. **Tháng 9–10/2026 âm với mọi phương án cơ học.** Lợi thế của bộ quy tắc ở giai đoạn này gần bằng 0. Đây là điều cần theo dõi khi chạy v1, không phải lỗi của cách quản lý.

**Gợi ý cho v1 (anh quyết):**
- Dời hòa vốn khi chạm **+0.75R**, ở giữa vùng ổn định 0.7–1.1R.
- Giữ TP 2R và đóng tối thứ Sáu.
- Với 2 kiểu thoát sớm, có hai lựa chọn: bỏ đi cho đơn giản, hoặc giữ nguyên vì chúng gần như không xảy ra. Thêm hay bớt đều không đổi kết quả. Nếu giữ, nên chép nguyên văn định nghĩa ở trên vào v1 để không phải tự phán đoán.

**Giới hạn:**
- File nến chỉ có 1 giờ trước khi vào lệnh, nên "đỉnh gần nhất" hình thành trước điểm vào (vùng cản bên trái) gần như không thấy được. Muốn kiểm tra kỹ phá vỡ giả thì cần tải thêm khoảng 48 giờ nến trước điểm vào (cần token mới).
- Mẫu 36 lệnh vẫn nhỏ (B3). Chênh lệch giữa các phương án chỉ do vài lệnh chuyển từ hòa vốn sang TP hoặc sang −1R.

### C6. Cần thay đổi gì trong rule để kết quả tốt hơn? (07/12/2026)

Giữ nguyên điểm vào, chạy Phần V với nhiều mức hòa vốn và TP khác nhau trên 36 lệnh mã được phép (có đóng lệnh tối thứ Sáu).

**Tổng R theo mức hòa vốn (hàng) và TP (cột):**

| Hòa vốn ở | TP 1.5R | TP 2R | TP 2.5R | TP 3R | TP 4R |
|---|---|---|---|---|---|
| +0.5R (Phần V hiện tại) | 7.8 | **11.8** | 15.8 | 16.8 | 16.7 |
| +0.75R | 10.3 | 15.2 | **20.2** | 19.2 | 18.5 |
| +1R | 10.8 | 15.8 | 20.8 | 19.8 | 19.0 |
| +1.25R | 8.0 | 13.0 | 18.0 | 17.0 | 16.2 |
| Không dời | 8.0 | 13.0 | 18.0 | 15.0 | 14.2 |

**Hai thay đổi có cơ sở:**
1. **Dời hòa vốn ở +0.75R thay vì +0.5R** (C5). Vùng +0.75R tới +1R tốt hơn ở mọi mức TP.
2. **TP 2.5R thay vì 2R.**
   - Trong mẫu, cả 10 lệnh chạm +2R đều chạy tiếp tối thiểu tới +2.6R. Vì vậy TP 2.5R hơn ở 8 lệnh và không kém ở lệnh nào.
   - TP 2.5R chỉ có lợi nếu ít nhất 80% lệnh đã chạm +2R chạy tiếp được tới +2.5R (lệnh không tới sẽ quay về hòa vốn, được 0 thay vì 2R).
   - Mẫu 10/10 chưa chứng minh được điều này: cận dưới 95% chỉ khoảng 74%. Cần theo dõi khi chạy v1.

**Gộp lại (hòa vốn +0.75R, TP 2.5R, đóng tối thứ Sáu):**
- **+20.2R trên 36 lệnh** (0.56R/lệnh, PF 3.3), so với Phần V +11.8R. Sụt giảm tối đa giữ nguyên −6.05R.
- Hơn Phần V ở 10 lệnh, kém ở 1 lệnh. Bỏ 2 lệnh hưởng lợi nhiều nhất thì vẫn hơn +3.4R.
- Các phương án lân cận (hòa vốn +0.75–1R, TP 2.5–3R) đều ra 19–21R, nên đây là một vùng ổn định chứ không phải một điểm đẹp ngẫu nhiên.
- Theo mã: USDJPY +9.8R, BTCUSD +6.0R, XAUUSD +4.4R. Cả 3 mã đều dương.

**Không nên đổi lúc này:**
- **Bộ lọc điểm vào** (giờ, mã, thứ trong tuần): 36 lệnh chia nhỏ ra thì mỗi nhóm chỉ còn vài lệnh, rất dễ khớp quá mức.
- **Hai kiểu thoát sớm:** thêm hay bớt đều không đổi kết quả (C5).

**Chưa giải quyết được:**
- Tháng 9–10/2026 vẫn âm với mọi cách quản lý (v1: tháng 9 −1.0R, tháng 10 −3.6R).
- Đây là vấn đề của điểm vào hoặc trạng thái thị trường, đổi cách quản lý không sửa được. Cần thêm lệnh để biết.

**Con số +20.2R dựa trên giả định gì?** (anh hỏi lại, 07/12/2026)
- Chỉ có 2 thay đổi so với Phần V: hòa vốn +0.5R → +0.75R, và TP 2R → 2.5R. Đóng lệnh tối thứ Sáu đã có sẵn trong Phần V.
- Chỉ tính 36 lệnh thuộc 3 mã được phép. Điểm vào và SL ban đầu giữ như thực tế.
- Giữ 2 kiểu thoát sớm. Bỏ đi thì được 19.9R, gần như không khác.
- Không mô phỏng tin đỏ.
- **Chưa áp giới hạn số lệnh trong ngày của Phần VI.** Có 4 ngày anh vào lệnh thứ 2 khi lệnh thứ nhất chưa về hòa vốn: 02/07, 20/07, 09/10, 21/10. Bỏ 4 lệnh này đi (còn 32 lệnh):

  | | 32 lệnh |
  |---|---|
  | Phần V hiện tại | +7.5R |
  | Hòa vốn +0.75R, TP 2R | +11.0R |
  | Hòa vốn +0.5R, TP 2.5R | +10.5R |
  | **Hòa vốn +0.75R, TP 2.5R** | **+15.0R** |
  | Thực tế anh làm | +15.6R |

  Như vậy con số sát với cách rule thật sự chạy là **khoảng +15R trên 32 lệnh**. Bản đề xuất vẫn hơn Phần V khoảng +7.5R.

**"Lệnh anh giữ qua −0.5R rồi thắng là ngược rule, sao vẫn tính?"** (07/12/2026)
- Mô phỏng không dùng quyết định thật của anh. Nó áp rule lên đường giá.
- Phần V (bản 04/11) **không có quy tắc cắt ở −0.5R**. Trước khi chạm SL gốc, chỉ được cắt khi gãy cấu trúc, mà điều kiện này rất hẹp. Vì vậy giữ lệnh là **đúng rule** (như C2 đã nói).
- Cùng quy tắc đó cũng giữ tới −1R những lệnh mà thực tế anh cắt sớm, nên phép tính công bằng cho cả hai phía.
- Trong 32 lệnh, có 14 lệnh từng xuống ≤ −0.5R. Theo bản đề xuất:
  - 2 lệnh lên TP: XAUUSD 14/05 và BTCUSD 01/06, cộng +5R.
  - 6 lệnh chạm SL −1R, trong khi thực tế anh cắt gần hòa vốn.
  - Cả nhóm 14 lệnh: −2.6R.
  - USDJPY 21/10 không được tính, vì đó là lệnh thứ 2 trong ngày.
- Nếu thêm quy tắc cắt cứng ở −0.5R: nhóm này còn −7.0R, tổng 32 lệnh còn +10.6R (thay vì +15.0R).
- Nhưng kết quả này phụ thuộc vào đúng 2 lệnh thắng. Bỏ 2 lệnh đó thì giữ lệnh được −7.6R, cắt cứng được −6.0R, tức là kết luận đảo chiều (giống A7b).

**Quyết định của anh (07/12/2026): bỏ quy tắc "lệnh thứ 2 trong ngày chỉ được vào khi lệnh thứ nhất đã về hòa vốn" (Phần VI).** Cùng ngày anh **bỏ luôn giới hạn tối đa 2 lệnh/ngày**, nên v1 không còn giới hạn số lệnh trong ngày. Trong dữ liệu chưa ngày nào anh vào quá 2 lệnh, nên các kết quả dưới đây không đổi. Tính lại đủ 36 lệnh:

| Phương án | 36 lệnh | Thắng / hòa / thua | PF | Sụt giảm tối đa |
|---|---|---|---|---|
| Phần V hiện tại | +11.8R | 39 / 28 / 33% | 2.4 | −6.05R |
| Hòa vốn +0.75R, TP 2R | +15.2R | 44 / 19 / 36% | 2.7 | −6.05R |
| Hòa vốn +0.5R, TP 2.5R | +15.8R | 39 / 28 / 33% | 2.9 | −6.05R |
| **Hòa vốn +0.75R, TP 2.5R** | **+20.2R** | 44 / 19 / 36% | 3.3 | −6.05R |
| Như trên + cắt cứng ở −0.5R | +13.3R | 36 / 14 / 50% | 2.6 | −5.55R |

- Có 16 lệnh từng xuống ≤ −0.5R. Với bản đề xuất (giữ tới SL), nhóm này ra −1.1R: 3 lệnh lên TP (XAUUSD 14/05, BTCUSD 01/06, USDJPY 21/10), 7 lệnh chạm −1R. Nếu cắt cứng ở −0.5R thì nhóm này ra −8.0R.
- Bỏ 3 lệnh thắng đi thì giữ tới SL ra −8.6R, cắt cứng ra −6.5R, tức là kết luận đảo chiều. Vẫn phụ thuộc vào vài lệnh.
- Theo mã: USDJPY +9.8R, BTCUSD +6.0R, XAUUSD +4.4R. Theo tháng: 05 +5.3, 06 +5.2, 07 +6.5, 08 +3.9, 09 −1.0, 10 −3.6, 11 +4.0.

**Lưu ý:** hai thông số này được chọn trên cùng 36 lệnh dùng để kiểm tra, nên kết quả thật khi chạy tiếp sẽ thấp hơn +20R. Đây là lý do phải đánh số phiên bản và giữ nguyên v1 qua 30–50 lệnh mới rồi mới đánh giá.

### C7. Tại sao 3 lệnh giữ tới gần −1R rồi vẫn thắng lại đúng rule? (07/12/2026)

Đó là XAUUSD 14/05, BTCUSD 01/06 và USDJPY 21/10. Cả 3 đều là lệnh **Sell**. Với lệnh Sell, "gãy cấu trúc" nghĩa là có **nến H1 tăng nhấn chìm**, rồi có **nến H1 đóng cửa trên đỉnh gần nhất hình thành sau khi vào lệnh**.

Theo Phần V, trước khi chạm SL gốc chỉ được cắt khi có **đủ cả 4 điều kiện**:
- (a) lệnh chưa từng lãi +0.1R;
- (b) lệnh đã âm tới −0.5R;
- (c) đã có nến nhấn chìm ngược chiều;
- (d) có nến H1 đóng cửa vượt đỉnh/đáy gần nhất.

| | XAUUSD 14/05 | BTCUSD 01/06 | USDJPY 21/10 |
|---|---|---|---|
| Giá vào, 1R | 4674.88, 1R = 49.1 USD | 73313.5, 1R = 894 USD | 157.920, 1R = 50.8 pip |
| Âm sâu nhất | −0.90R (≈4719), 14:36 ngày 14/05 | −0.77R (≈74000), 10:04 ngày 01/06 | −0.84R (≈158.35), 02:11 ngày 22/10 |
| Âm kéo dài | khoảng 9 giờ | khoảng 3 giờ | khoảng 14 giờ |
| (a) Chưa từng lãi +0.1R? | **Không**: phút đầu tiên đã lãi +0.11R, nên quy tắc cắt **không áp dụng** | Có | Có (lãi cao nhất +0.03R) |
| (c) Nến tăng nhấn chìm? | Có, lúc 19:00 và 22:00 | **Không có nến nào** | **Không có nến nào** trong 14 nến H1 |
| (d) Nến H1 đóng trên đỉnh gần nhất? | **Không** | **Không**: sau cú vọt đầu tiên, giá đóng cửa ngày càng thấp | **Không**: giá đi lên chậm, nến nhỏ, không nến nào đóng trên đỉnh trước đó |
| Theo rule | Giữ → hòa vốn lúc 07:25 ngày 15/05 → TP 2.5R lúc 15:30 | Giữ → hòa vốn lúc 15:29 → TP 2.5R lúc 22:29 | Giữ → hòa vốn lúc 12:42 ngày 22/10 → TP 2.5R lúc 05:38 ngày 23/10 |

**Vì sao đúng rule:**
- Mức âm sâu của cả 3 lệnh đều là **râu nến hoặc giá đi lên chậm**, không phải cấu trúc bị phá. Không có nến H1 nào đóng cửa trên đỉnh vừa hình thành.
- BTCUSD và USDJPY còn không có nến nhấn chìm nào. Tín hiệu gãy cấu trúc chưa hề xuất hiện.
- XAUUSD thì quy tắc cắt không áp dụng ngay từ đầu, vì lệnh đã lãi +0.11R ở phút đầu tiên.

**Kiểm tra độ chắc chắn:**
- Bỏ điều kiện (a), và/hoặc xác định đỉnh bằng fractal 3 nến thay vì 5 nến: cả 3 lệnh **vẫn được giữ** và vẫn ăn TP.
- Lệnh sát nút nhất là XAUUSD. Nếu bỏ điều kiện (a) và dùng fractal 3 nến, thì nến 19:00 ngày 14/05 (nến tăng nhấn chìm) đóng ở ≈4705.3. Đỉnh gần nhất lúc đó là ≈4705.8, tức là chỉ **thiếu khoảng 0.5 USD (0.01R)** là bị cắt.

**So với các lệnh thua.** Trong 36 lệnh, có 16 lệnh từng âm tới −0.5R. Bỏ điều kiện (a) thì quy tắc gãy cấu trúc:
- Vẫn giữ cả 3 lệnh thắng.
- Cắt 8 trong 13 lệnh còn lại. Trong số này có 3 lệnh lẽ ra chạm −1R: BTCUSD 10/08, XAUUSD 07/10, USDJPY 09/10 (lệnh thứ 2). Ba lệnh này được cắt ở khoảng −0.6R.
- 4 lệnh lẽ ra đóng gần hòa vốn (nhờ hòa vốn hoặc đóng tối thứ Sáu) thì lại bị cắt ở −0.2 tới −0.5R.

Tổng trên 36 lệnh với bản đề xuất (hòa vốn +0.75R, TP 2.5R):

| Quy tắc gãy cấu trúc | Tổng R | Số lệnh −1R | Sụt giảm tối đa |
|---|---|---|---|
| Không có | +19.9R | 8 | −6.4R |
| Nguyên văn (có điều kiện a) | +20.2R | 7 | −6.05R |
| Bỏ điều kiện (a) | +20.4R | 4 | −6.06R |
| Bỏ điều kiện (a), fractal 3 nến | +21.4R | 3 | −5.3R |

- Như vậy dấu hiệu "nhấn chìm + đóng vượt đỉnh/đáy" **thật sự phân biệt được**: các lệnh gãy cấu trúc thì bị cắt, 3 lệnh thắng thì không bị cắt.
- Điều kiện (a) làm quy tắc gần như không bao giờ được dùng. Bỏ (a) thì số lệnh mất trọn −1R giảm từ 7 xuống 3–4, còn tổng R tăng nhẹ.
- Mẫu còn nhỏ: chênh lệch chỉ 0.2–1.2R. Đây là ứng viên để cân nhắc cho v1, chưa phải kết luận.

**Quyết định của anh (07/12/2026): bỏ điều kiện "chưa từng lãi +0.1R".** Quy tắc gãy cấu trúc giờ được xét từ lúc vào lệnh cho tới khi SL đã về hòa vốn. Bản đề xuất cho v1 hiện là:
- TP 2.5R, SL gốc 1R.
- Chạm +0.75R thì dời SL về entry.
- Trước khi về hòa vốn: có nến H1 nhấn chìm ngược chiều, và đã âm tới −0.5R, và có nến H1 đóng cửa vượt đỉnh/đáy gần nhất hình thành sau khi vào lệnh → cắt. Đỉnh/đáy xác định bằng **fractal 3 nến** (anh chốt 07/12/2026): nến giữa có râu cao/thấp nhất so với 1 nến trước và 1 nến sau, xác nhận khi nến thứ 3 đóng cửa.
- Thoát phá vỡ giả: giữ như Phần V (gần như không xảy ra).
- Đóng mọi lệnh trước 22h thứ Sáu giờ VN.
- Không giới hạn "lệnh thứ 2 chỉ khi lệnh 1 đã hòa vốn".
- Kết quả trên 36 lệnh mã được phép: **+21.4R**, 3 lệnh mất trọn −1R, sụt giảm tối đa −5.3R (Phần V nguyên văn: +11.8R). Với fractal 5 nến thì được +20.4R. Chạy bằng `python backtest.py --part5`, dòng "v1: ...".
- Chưa xong: anh viết lại thành văn bản v1 có số phiên bản. Đã chọn fractal 3 nến.

### C8. Các lệnh anh cắt sớm có đúng với quy tắc v1 không? Tiết kiệm được bao nhiêu? (07/12/2026)

- "Cắt sớm" = đóng tay dưới +0.3R, giống A4. Có 21 lệnh thuộc 3 mã được phép.
- "Rule" = v1: hòa vốn +0.75R, TP 2.5R, cắt gãy cấu trúc (fractal 3 nến) tới khi hòa vốn, đóng tối thứ Sáu.
- "Tiết kiệm" = R thực tế trừ R nếu làm đúng v1.

| Nhóm | Số lệnh | Anh | v1 | Tiết kiệm |
|---|---|---|---|---|
| **Đúng rule**: v1 cũng đòi thoát (gãy cấu trúc, phá vỡ giả, thứ Sáu) cùng lúc hoặc trước anh | 7 | −1.89R | −1.33R | −0.55R |
| Trái rule nhưng gần như không khác: SL/hòa vốn bị chạm trong vòng 1 giờ sau khi anh đóng | 4 | −0.47R | −1.00R | +0.53R |
| Trái rule, nhưng v1 cũng cắt gãy cấu trúc sau đó: anh cắt sớm hơn từ 3 tới 49 giờ | 5 | +0.23R | −2.70R | +2.92R |
| Trái rule, v1 giữ tới SL −1R | 2 | −0.02R | −2.00R | +1.98R |
| Trái rule, v1 giữ về hòa vốn hoặc tới tối thứ Sáu | 3 | −0.28R | +0.41R | −0.69R |
| **Tổng** | **21** | **−2.43R** | **−6.62R** | **+4.19R** |

- **Đúng rule (7 lệnh):** XAUUSD 22/05, BTCUSD 12/06, USDJPY 16/07, XAUUSD 07/10, USDJPY 09/10 (cả 2 lệnh), BTCUSD 19/10.
  - Ở 4 lệnh, rule đòi thoát **sớm hơn** anh 3–9 giờ: BTCUSD 12/06 (đóng thứ Sáu), USDJPY 16/07, USDJPY 09/10 (lệnh thứ 2), BTCUSD 19/10.
- **Anh cắt sớm hơn rule, cùng hướng (5 lệnh):** BTCUSD 03/08, BTCUSD 10/08, USDJPY 05/10, USDJPY 12/10, XAUUSD 27/10.
  - Cả 5 lệnh từng có lãi +0.06 tới +0.55R, rồi quay về quanh entry. Anh đóng ở khoảng 0R, còn v1 phải đợi gãy cấu trúc rồi mới cắt ở −0.4 tới −0.8R.
- **Cắt trái rule mà đúng:** USDJPY 30/09 và XAUUSD 06/10. v1 giữ, và cả 2 lệnh chạm −1R.
- **Cắt trái rule mà sai:** BTCUSD 12/08, BTCUSD 01/10 và USDJPY 16/10. v1 giữ tới tối thứ Sáu và đóng tốt hơn anh, tổng cộng 0.69R.
- Riêng 12 lệnh **chốt lời tay** (≥ +0.3R): kém v1 tổng −1.06R. Chủ yếu vì anh chốt quanh 2R, trong khi v1 để TP 2.5R.
- 4 lệnh đóng tay ở mã không được phép (GBPUSD, US100) không tính ở đây.

**Kết luận:**
- Chỉ 7/21 lần cắt sớm đúng với v1. 14 lần còn lại trái rule, nhưng tổng cộng tốt hơn v1 khoảng +4.7R.
- Nhóm đáng chú ý là 5 lệnh từng có lãi rồi quay về entry: anh nhận ra sớm hơn rule nhiều giờ.
- Câu hỏi mở: có viết được thành một quy tắc cơ học không? Ví dụ "đã lãi +x R, chưa tới hòa vốn, quay về entry thì đóng". Cần kiểm tra trên toàn bộ 36 lệnh, vì quy tắc này cũng sẽ đóng cả những lệnh sau đó thắng.

**Quy ra tiền** (chỉ ước lượng trong câu trả lời, không đưa vào phân tích): Phần VI quy định rủi ro 1%/lệnh, nên 1R ≈ 100 USD với tài khoản 10k và ≈ 1,000 USD với tài khoản 100k. +4.2R ≈ 420 USD (10k) hoặc ≈ 4,200 USD (100k) trên mỗi tài khoản.

#### C8b. Từng lệnh cắt sớm, đối chiếu với v1 (07/12/2026)

Giờ VN. "Chênh" = R thực tế − R theo v1 (dương = anh cắt tốt hơn rule). Nến H1 ghi theo giờ mở nến.

**Nhóm 1: đúng rule, hoặc thực chất giống rule (4 lệnh)**

| Lệnh | Anh đóng | Theo v1 | Chênh | Đánh giá |
|---|---|---|---|---|
| XAUUSD Sell 07/10 21:36 | 08/10 08:03, −0.53R | Cắt gãy cấu trúc lúc 09:00, −0.56R | +0.04 | Đúng rule: đã âm −0.5R, có nến tăng nhấn chìm (nến 03:00), có nến H1 đóng trên đỉnh fractal. Anh cắt sớm hơn rule 1 giờ. Giá sau đó chạm −1R. |
| USDJPY Sell 09/10 01:09 | 06:57, −0.47R | Cắt gãy cấu trúc lúc 07:00, −0.47R | 0.00 | Đúng rule, trùng giờ. |
| BTCUSD Sell 30/06 21:07 | 01/07 08:39, +0.07R | Đã chạm +0.75R lúc 08:13 → SL về entry, bị quét 09:31 | +0.07 | Sau khi về hòa vốn, rule không cho đóng tay. Nhưng kết quả gần như nhau. |
| BTCUSD Buy 21/10 07:04 | 22/10 09:19, +0.03R | Về hòa vốn lúc 21:43 ngày 21/10, SL entry bị quét 09:19 | +0.03 | Thực chất là SL hòa vốn bị chạm, đúng rule. |

**Nhóm 2: rule bảo thoát, nhưng anh thoát muộn hơn (5 lệnh)**

| Lệnh | Anh đóng | Theo v1 | Chênh | Chỗ không đúng rule |
|---|---|---|---|---|
| XAUUSD Sell 22/05 18:30 (thứ Sáu) | 23:02, −0.16R | Đóng lúc 22:00 thứ Sáu, +0.23R | −0.39 | Đóng muộn 1 giờ so với mốc 22h thứ Sáu. |
| BTCUSD Buy 12/06 17:38 (thứ Sáu) | 01:17 thứ Bảy, +0.03R | Đóng lúc 22:00 thứ Sáu, +0.16R | −0.13 | Vào lệnh lúc 17:38 thứ Sáu, giữ qua mốc 22h thêm 3 giờ. |
| USDJPY Buy 16/07 22:51 | 17/07 21:58, −0.05R | Cắt gãy cấu trúc lúc 14:00 ngày 17/07, −0.31R | +0.26 | Đủ điều kiện cắt lúc 14:00 (đã âm −0.57R, có nến giảm nhấn chìm, nến H1 đóng dưới đáy fractal), anh giữ thêm 8 giờ rồi đóng trước 22h thứ Sáu. Lần này giữ lại có lợi. |
| USDJPY Sell 09/10 01:11 | 10:15, −0.32R | Cắt gãy cấu trúc lúc 07:00, −0.39R | +0.07 | Đủ điều kiện cắt lúc 07:00 (cùng lúc với lệnh kia), anh giữ thêm 3 giờ. |
| BTCUSD Buy 19/10 09:52 | 20/10 00:15, −0.39R | Phá vỡ giả: thoát lúc 15:00, +0.01R | −0.40 | Khi đang lãi, có nến râu vượt đỉnh fractal nhưng không đóng cửa trên đỉnh, nến H1 kế tiếp giảm nhấn chìm → rule thoát lúc 15:00 ở hòa vốn. Anh giữ thêm 9 giờ. |

**Nhóm 3: rule bảo giữ, anh cắt trái rule (12 lệnh)**

*3a. Chưa âm tới −0.5R, nên chưa có điều kiện nào để cắt*

| Lệnh | Anh đóng | Lúc đóng: lãi cao nhất / âm sâu nhất | Theo v1 | Chênh |
|---|---|---|---|---|
| BTCUSD Sell 03/08 06:06 | 20:52, +0.11R | +0.55 / −0.11 | Cắt gãy cấu trúc 05/08 02:00, −0.47R | **+0.57** |
| BTCUSD Buy 10/08 08:22 | 16:32, +0.08R | +0.31 / −0.11 | Cắt gãy cấu trúc 23:00, −0.60R (giá chạm −1R ngày 11/08) | **+0.67** |
| BTCUSD Sell 12/08 23:55 | 14/08 02:06, +0.05R | +0.34 / −0.26 | Đóng thứ Sáu 14/08 22:00, +0.46R | −0.41 |
| USDJPY Sell 30/09 11:15 | 21:08, +0.04R | +0.36 / −0.43 | Chạm SL −1R lúc 07:09 ngày 01/10 | **+1.04** |
| BTCUSD Buy 01/10 11:25 | đóng ngay trong phút vào lệnh, 0.00R | — | Đóng thứ Sáu, +0.02R | −0.02 (lệnh này dữ liệu TP lỗi, có thể là vào nhầm) |
| USDJPY Buy 05/10 19:53 | 20:12 (sau 19 phút), +0.01R | +0.06 / −0.07 | Cắt gãy cấu trúc 06/10 19:00, −0.38R | **+0.39** |
| XAUUSD Sell 06/10 09:04 | 14:00, −0.06R | +0.49 / −0.21 | Chạm SL −1R lúc 19:08 | **+0.94** |
| USDJPY Buy 12/10 14:53 | 13/10 07:08, +0.01R | +0.24 / −0.05 | Cắt gãy cấu trúc 15/10 08:00, −0.45R | **+0.46** |
| USDJPY Sell 16/10 11:00 (thứ Sáu) | 15:03, −0.33R | +0.15 / −0.33 | Đóng 22:00 thứ Sáu, −0.07R | −0.26 |
| XAUUSD Sell 27/10 14:58 | 16:36 (sau 1.6 giờ), +0.02R | +0.27 / −0.14 | Cắt gãy cấu trúc 20:00, −0.80R (giá chạm −1R ngay lúc đó) | **+0.83** |

*3b. Đã âm quá −0.5R nhưng không có nến nhấn chìm*

| Lệnh | Anh đóng | Lúc đóng | Theo v1 | Chênh |
|---|---|---|---|---|
| USDJPY Buy 15/10 01:14 | 06:49, −0.77R | chưa từng lãi, âm sâu −0.80R, 5 nến H1 không có nến giảm nhấn chìm | Chạm SL −1R lúc 07:12 (23 phút sau) | +0.23 |

*3c. Đã về hòa vốn (chạm +0.75R), rule không cho đóng tay*

| Lệnh | Anh đóng | Theo v1 | Chênh |
|---|---|---|---|
| USDJPY Buy 19/11 10:15 | 20/11 07:36, +0.20R | Về hòa vốn lúc 15:14 ngày 19/11, SL entry bị quét 07:45 ngày 20/11 | +0.20 |

**Tổng kết:**
- **Nhóm 1 (4 lệnh):** đúng rule, chênh +0.14R.
- **Nhóm 2 (5 lệnh):** rule đòi thoát nhưng anh thoát muộn, chênh −0.59R.
  - 2 lệnh là quên đóng trước 22h thứ Sáu.
  - 1 lệnh bỏ qua tín hiệu phá vỡ giả.
  - 2 lệnh bỏ qua tín hiệu gãy cấu trúc.
- **Nhóm 3 (12 lệnh):** cắt khi rule chưa có tín hiệu, chênh +4.64R. Đúng 9 lần, sai 3 lần.
  - Điểm chung của 9 lần đúng: lệnh **chưa âm tới −0.5R**, thường đã lãi một chút (+0.06 tới +0.55R) rồi quay về quanh entry. Riêng USDJPY 15/10 thì đã âm −0.8R và chưa từng lãi.
  - Đây là chỗ v1 chưa có quy tắc tương ứng.

### C9. Thêm quy tắc "đã lãi rồi quay về entry thì đóng" vào v1 có tốt hơn không? (07/12/2026)

Quy tắc chỉ áp dụng trước khi SL về hòa vốn (chưa chạm +0.75R): lệnh **đã lãi ≥ +x R** rồi quay về mức y thì đóng. Thử hai cách đóng:
- **H1:** đóng khi một nến H1 **đóng cửa** ≤ y, ở giá đóng nến.
- **Chạm:** giá chạm y là đóng, tương đương dời SL lên y khi lãi +x R.

Hàm `simulate_v(..., re_at=x, re_level=y, re_mode="h1"|"touch")`. Chạy trên 36 lệnh, v1 gốc: +21.4R, 3 lệnh mất trọn −1R, sụt giảm tối đa −5.3R, PF 3.7.

**Đóng theo nến H1, tổng R:**

| Đã lãi ≥ | đóng cửa ≤ entry | ≤ −0.1R | ≤ −0.2R |
|---|---|---|---|
| +0.1R | 17.5 | 16.1 | 15.1 |
| +0.2R | 19.8 | 19.5 | 21.1 |
| **+0.3R** | **21.3** | **21.2** | **23.6** |
| +0.4R | 20.0 | 19.7 | 22.4 |
| +0.5R | 19.1 | 18.9 | 21.6 |

- Kiểu **chạm** kém hơn ở mọi ô (13.7–21.2R), vì bị râu nến quét.
- Ở hàng +0.3R: số lệnh mất trọn −1R giảm từ 3 xuống **1**, sụt giảm tối đa từ −5.3R còn **−3.1 tới −3.6R**, PF 4.8–5.4.

**Theo từng lệnh (đã lãi ≥ +0.3R, H1 đóng cửa ≤ entry):**
- Cứu được 5 lệnh: USDJPY 30/09 (+0.95R), XAUUSD 06/10 (+0.97R), BTCUSD 10/08 (+0.56R), USDJPY 12/10 (+0.25R), BTCUSD 03/08 (+0.17R). Hai lệnh đầu lẽ ra mất trọn −1R.
- Cắt nhầm 2 lệnh: **XAUUSD 26/05** (lẽ ra lên TP 2.5R, mất 2.53R) và BTCUSD 12/08 (−0.47R).
- Nếu ngưỡng là ≤ −0.2R thì XAUUSD 26/05 không bị cắt, vì nến H1 chỉ đóng hơi dưới entry. Đó là lý do ô này được +23.6R. **Ô này cao chỉ nhờ đúng 1 lệnh.**
- Hạ ngưỡng xuống +0.2R thì cắt nhầm thêm USDJPY 30/11 (lẽ ra lên TP 2.5R).

**Kết luận:**
- Quy tắc này **không làm tổng R tăng chắc chắn**. Mỗi lệnh thắng bị cắt nhầm mất khoảng 2.5R, nên phải cắt đúng 3–5 lệnh thua mới bù được 1 lần cắt nhầm.
- Quy tắc này **giảm rõ rủi ro**: ít lệnh mất trọn −1R hơn, sụt giảm tối đa giảm khoảng 40%. Đây đúng là phần anh từng làm bằng tay (C8b, nhóm 3a).
- Nếu thêm vào v1, ứng viên ổn định là: **đã lãi ≥ +0.3R, nến H1 đóng cửa dưới entry thì đóng**. Tổng R bằng v1 (+21.3R), sụt giảm −3.1R. Mức ≤ −0.2R cho tổng cao hơn nhưng dựa vào 1 lệnh.
- Mẫu nhỏ, nên đây vẫn là lựa chọn về khẩu vị rủi ro, chưa phải bằng chứng là có lợi thế.

**Quyết định của anh (07/12/2026): thêm quy tắc này vào v1.**

**Bản v1 hiện tại** (`V1` trong `backtest.py`):
1. SL gốc 1R, TP 2.5R, đặt ngay khi vào lệnh.
2. Giá chạm +0.75R → dời SL về entry. Từ lúc này không đóng tay nữa.
   - Giá chạm +2R → dời SL lên +0.9R (thêm 10/12/2026; trên 35 lệnh chưa làm đổi kết quả lệnh nào: 9 lệnh chạm 2R đều lên TP, lùi sâu nhất về +1.10R).
3. Trước khi về hòa vốn, có 3 trường hợp đóng sớm (xét trên nến H1):
   - **Quay về entry:** lệnh đã lãi ≥ +0.3R, sau đó có nến H1 đóng cửa ≤ entry → đóng ở giá đóng nến.
   - **Gãy cấu trúc:** cần đủ 3 điều kiện:
     - lệnh đã âm tới −0.5R;
     - đã có nến H1 nhấn chìm ngược chiều;
     - có nến H1 đóng cửa vượt đỉnh/đáy gần nhất hình thành sau khi vào lệnh, xác định bằng fractal 3 nến (nến giữa có râu cao/thấp nhất so với 1 nến trước và 1 nến sau, xác nhận khi nến thứ 3 đóng cửa).

     Khi đủ 3 điều kiện → cắt.
   - **Phá vỡ giả:** lệnh đang lãi +0.1R tới dưới +0.5R; một nến H1 có râu vượt đỉnh gần nhất (cũng là fractal 3 nến) nhưng đóng cửa không vượt qua; nến H1 kế tiếp nhấn chìm ngược chiều → đóng.
4. Đóng mọi lệnh trước 22h thứ Sáu giờ VN.
5. Chỉ giao dịch XAUUSD, BTCUSD, USDJPY. Không giới hạn "lệnh thứ 2 chỉ khi lệnh 1 đã hòa vốn".

**Kết quả trên 36 lệnh:**
- Tổng **+21.3R** (0.59R/lệnh).
- Thắng / hòa / thua: 39 / 28 / 33%.
- PF 5.4.
- Chỉ **1 lệnh** mất trọn −1R.
- Sụt giảm tối đa **−3.1R**.
- Cách lệnh đóng: SL 15 (phần lớn là SL đã về entry), TP 9, quay về entry 9, gãy cấu trúc 7, thứ Sáu 6, phá vỡ giả 1.

### C10. Test lại toàn bộ với v1 (07/12/2026)

Chạy v1 đúng như cuối mục C9 trên 36 lệnh mã được phép, từ 14/05 tới 30/11/2026. Điểm vào và SL ban đầu là của anh.

| | **v1** | Thực tế anh | Phần V nguyên văn | v1 trên 47 lệnh (có cả GBPUSD, US100) |
|---|---|---|---|---|
| Tổng R | **+21.3R** | +21.3R | +11.8R | +17.5R |
| R/lệnh (khoảng tin cậy 90%) | **0.59** (0.27–0.92) | 0.59 (0.32–0.86) | 0.33 (0.04–0.62) | 0.37 (0.11–0.65) |
| Thắng / hòa / thua | 39 / 28 / 33% | 50 / 28 / 22% | 39 / 28 / 33% | 30 / 34 / 36% |
| Lãi TB / lỗ TB | +1.87R / −0.41R | +1.34R / −0.38R | +1.44R / −0.70R | +1.87R / −0.51R |
| PF | 5.4 | 8.0 | 2.4 | 3.0 |
| Sụt giảm tối đa | −3.1R | −2.9R | −6.05R | −4.0R |
| Chuỗi thua dài nhất | 6 | 4 | 8 | 6 |
| Số lệnh mất trọn −1R | 1 | 0 | 7 | 4 |

**Theo mã:**
- USDJPY +11.1R (15 lệnh).
- BTCUSD +6.7R (12 lệnh).
- XAUUSD +3.5R (9 lệnh). Riêng XAUUSD kém thực tế (+6.3R), vì 3 lệnh:
  - 26/05 bị quy tắc "quay về entry" cắt mất 1 lệnh lẽ ra lên TP.
  - 27/10 cắt gãy cấu trúc ở −0.8R.
  - 13/07 bị gap tin CPI, giải thích ở dưới.
- GBPUSD và US100 dưới v1 lỗ −3.8R. Điều này khẳng định chỉ nên giao dịch 3 mã được phép.

**Theo tháng:**

| Tháng | 05 | 06 | 07 | 08 | 09 | 10 | 11 |
|---|---|---|---|---|---|---|---|
| R | +2.7 | +5.2 | +6.3 | +4.7 | −0.1 | −1.4 | +4.0 |

Tháng 10 có 13 lệnh, nhiều gấp 2–4 lần các tháng khác, nhưng vẫn lỗ nhẹ.

**Lệnh đóng vì lý do gì:**
- 9 lệnh chạm TP 2.5R mang về **+22.5R**. 27 lệnh còn lại cộng lại chỉ khoảng −1.2R:
  - quay về entry 8 lệnh, −0.7R;
  - gãy cấu trúc 6 lệnh, −2.9R;
  - SL (phần lớn ở entry) 6 lệnh, −1.3R;
  - đóng thứ Sáu 6 lệnh, +3.8R;
  - phá vỡ giả 1 lệnh, 0R.
- Hệ thống sống nhờ khoảng 1/4 số lệnh chạy được tới TP 2.5R. Các lệnh còn lại gần như hòa.
- Thời gian giữ lệnh trung vị: 22 giờ.

**Độ nhạy:** mỗi lần chỉ đổi 1 thông số, giữ nguyên phần còn lại.

| Thông số | Kết quả |
|---|---|
| Hòa vốn ở | +0.5R: 19.1 · +0.6R: 18.8 · **+0.75R: 21.3** · +0.9R: 21.3 · +1R: 21.3 |
| TP | 2R: 16.8 · 2.25R: 19.1 · **2.5R: 21.3** · 2.75R: 20.8 · 3R: 22.8 |
| "Quay về entry" khi đã lãi ≥ | không có: 21.4 (sụt giảm −5.3, 3 lệnh −1R) · 0.2: 19.8 · 0.25: 22.0 · **0.3: 21.3** · 0.35: 21.2 · 0.4: 20.0 |
| Mức đóng của "quay về entry" | +0.1R: 22.2 · +0.05R: 21.8 · **entry: 21.3** · −0.1R: 21.2 · −0.2R: 23.5 |
| Fractal | **3 nến: 21.3** · 5 nến: 20.4 |
| Đóng tối thứ Sáu | **có: 21.3** · không: 19.8 |
| Cắt gãy cấu trúc | **có: 21.3** · không: 20.0 (5 lệnh −1R, sụt giảm −4.6) |
| Phá vỡ giả | **có: 21.3** · không: 20.8 |

- v1 nằm trong vùng ổn định: đổi một thông số sang mức lân cận thì kết quả chỉ dao động khoảng ±2R.
- Thông số nhạy nhất là **TP**: TP 2R chỉ được 16.8R. Kết quả của v1 dựa vào việc các lệnh đã chạm 2R thường chạy tiếp tới 2.5R (C6: 10/10 lệnh trong mẫu). Đây là con số quan trọng nhất cần theo dõi khi chạy v1.
- Bỏ "cắt gãy cấu trúc" hay bỏ "quay về entry" thì tổng R không giảm nhiều, nhưng số lệnh mất trọn −1R và mức sụt giảm tăng rõ. Hai quy tắc này chủ yếu để **giảm rủi ro**.

**Lưu ý:**
- **XAUUSD 13/07:** SL đã ở entry, nhưng lúc 19:30 ngày 14/07 (giờ ra tin CPI Mỹ) giá gap gần 50 USD trong 1 phút, nên lệnh đóng ở −0.33R thay vì 0R. Phần V có quy tắc tin đỏ: SL đã ở entry thì giữ, nên trường hợp này vẫn đúng rule. Đây là rủi ro trượt giá thật khi có tin.
- Tin đỏ chưa được mô phỏng. Các lệnh chưa về hòa vốn mà gặp tin đỏ có thể sẽ đóng khác.
- Các thông số được chọn trên chính 36 lệnh này, nên kết quả khi chạy thật sẽ thấp hơn. Khoảng tin cậy 90% là 0.27–0.92R/lệnh, nghĩa là lợi thế dương khá chắc, nhưng mức lợi thế còn rộng.

**Kiểm tra lại nhóm "đóng tối thứ Sáu" (anh hỏi, 07/12/2026):** 6 lệnh, tổng +3.76R. Đây là R của các lệnh tại lúc đóng 22h thứ Sáu, không phải phần lời do quy tắc tạo thêm. Nếu không đóng tối thứ Sáu, 6 lệnh này được +2.24R, nên quy tắc đóng thứ Sáu đóng góp **+1.5R**.

| Lệnh | Đóng 22h thứ Sáu | Anh thực tế | Nếu không đóng thứ Sáu |
|---|---|---|---|
| XAUUSD Sell 22/05 | 4500.92 → +0.23R | −0.16R (đóng 23:02 thứ Sáu) | quay về entry lúc 22:59, −0.16R |
| BTCUSD Buy 12/06 | 63970.9 → +0.16R | +0.03R (đóng 01:17 thứ Bảy) | quay về entry lúc 22:59, −0.09R |
| BTCUSD Buy 02/07 12:02 | 62142.8 → +0.63R | +0.56R (đóng 21:09 thứ Sáu) | +0.51R (hết dữ liệu) |
| BTCUSD Buy 02/07 14:17 | 62142.8 → +1.25R | +1.15R (đóng 21:09 thứ Sáu) | +1.08R (hết dữ liệu) |
| BTCUSD Buy 01/10 | +0.02R | 0.00R | +0.01R |
| USDJPY Buy 11/11 | 159.824 → +1.46R | +1.81R (đóng 13:20 thứ Sáu) | +0.88R (hết dữ liệu) |

- **Lỗi dữ liệu:** BTCUSD 01/10 có SL ban đầu = 0, nên 1R bị tính bằng cả giá BTC (83,764) và R của lệnh này vô nghĩa. Lệnh này đã được ghi nhận là có dữ liệu lỗi (A4). Nó đóng góp khoảng 0R nên tổng gần như không đổi, nhưng đúng ra phải loại ra. Khi đó còn 35 lệnh, v1 được +21.29R.

### C11. Kiểm tra lại toàn bộ trước khi áp dụng thật (07/12/2026)

**1. Tính lại độc lập.** Một agent viết lại v1 từ đầu, chỉ dựa trên mô tả quy tắc, không đọc `backtest.py`. So với `backtest.py`:
- 36/36 lệnh có cùng R (lệch tối đa 0.00005R), cùng lý do đóng và cùng phút đóng.
- Tổng, sụt giảm tối đa và số lệnh −1R đều trùng.
- Code mô phỏng đúng với quy tắc đã viết.

**2. Dữ liệu từng lệnh** (49 lệnh từ 01/05):
- SL ban đầu khớp với lần đặt SL đầu tiên trong lịch sử ở mọi lệnh. SL đều nằm đúng phía.
- Giá vào nằm trong nến M1 lúc vào lệnh, phía khớp lệnh (ASK cho lệnh Buy, BID cho lệnh Sell). Riêng USDJPY 05/10 lệch 0.2 pip, do trượt giá nhỏ.
- Giờ journal so với UTC lệch +3 giờ (mùa hè) và +2 giờ (từ tháng 11), đúng với giờ server.
- Nến đủ từ trước giờ vào lệnh tới 72 giờ sau giờ đóng thật. Riêng USDJPY 30/11 chỉ có 47.6 giờ, nhưng v1 đã chạm TP trong khoảng đó.
- Khoảng trống dữ liệu chỉ là giờ nghỉ hằng ngày của vàng (76 phút) và giờ bảo trì BTC cuối tuần. Không có lệnh nào đóng ngay sau một khoảng trống.
- Giá đóng của mọi lệnh v1 đều nằm trong nến M1 tương ứng.
- **Đã sửa:** 3 lệnh BTCUSD vào nhầm và đóng sau 4–37 giây, **không đặt SL** (SL = 0): 12/06 17:37, 23/06 19:01, 01/10 11:25. Hai lệnh đầu đã bị loại từ trước. Lệnh 01/10 lọt vào phân tích với 1R = cả giá BTC. `analyze.load()` nay loại mọi lệnh có SL = 0.
  - Từ giờ: **35 lệnh** mã được phép (46 lệnh tất cả). Phát lại cách quản lý thật: 18.08R so với thực tế 17.93R.

**3. Soi tay bằng giá thật:**
- XAUUSD Sell 26/05: giá chạm +0.3R (4495.7) lúc 01:00. Nến H1 05:00 đóng 4511.38, trên entry 4510.65 → đóng ở −0.015R. Đúng.
- XAUUSD Sell 27/10: đã âm tới −0.5R (4013.9). Nến 16:00 tăng nhấn chìm nến 15:00. Đỉnh fractal 3 nến 4016.55 (nến 17:00). Nến 19:00 đóng 4023.52, trên đỉnh đó → cắt ở −0.80R. Đúng.
- USDJPY Buy 30/11: chạm +0.3R lúc 12:00 ngày 01/12; nến 14:00 có râu xuống 159.606 nhưng đóng 159.750, trên entry, nên không đóng. Chạm +0.75R lúc 22:00 → SL về entry. TP 160.924 lúc 15:08 ngày 02/12. Đúng.

**4. Kiểm tra nhìn trước tương lai (look-ahead):**
- Mọi quyết định trên H1 chỉ dùng các nến đã đóng.
- Fractal chỉ được xác nhận khi nến thứ 3 đóng.
- Dời SL về entry có hiệu lực từ phút kế tiếp.
- Nếu một phút chạm cả SL lẫn TP thì tính là SL.
- Lệnh Buy đóng theo giá BID, lệnh Sell theo giá ASK, nên spread đã được trừ.

**Kết quả v1 sau khi sửa (35 lệnh):**
- Tổng **+21.29R**, trung bình 0.61R/lệnh, khoảng tin cậy 90% là 0.28–0.94R/lệnh.
- Thắng / hòa / thua: 40 / 26 / 34%.
- PF 5.4.
- Sụt giảm tối đa −3.2R.
- 1 lệnh mất trọn −1R.
- Thực tế anh tự quản lý trên cùng 35 lệnh: +21.29R.

**Rủi ro khi áp dụng thật (số liệu đúng, nhưng kết quả thật có thể kém hơn):**
1. **Thông số được chọn trên chính 35 lệnh này.** Kết quả thật gần như chắc chắn thấp hơn +21R. Mốc hợp lý để kỳ vọng là khoảng 0.3R/lệnh, ứng với cận dưới của khoảng tin cậy.
2. **TP 2.5R là thông số nhạy nhất.** Với TP 2R thì chỉ được 16.8R. Cần ghi lại cho từng lệnh: đã chạm 2R thì có chạy tiếp tới 2.5R không.
3. **Phải hành động đúng lúc nến H1 đóng.** 15 quyết định đóng sớm, trong đó 3 lần rơi vào ban đêm giờ VN (02:00, 06:00, 06:00). Không theo dõi được thì phải đặt cảnh báo giá, hoặc chấp nhận kết quả sẽ khác.
4. **Tin đỏ chưa mô phỏng.** Ví dụ CPI ngày 14/07: SL đã ở entry vẫn trượt tới −0.33R.
5. **Trượt giá và spread lúc biến động mạnh** có thể lớn hơn dữ liệu nến.
6. Có 3 cặp lệnh vào gần như cùng lúc (BTCUSD 02/07, USDJPY 20/07, USDJPY 09/10), nên mẫu thực chất nhỏ hơn 35 lệnh độc lập.

### C12. Đánh giá v1 bằng mọi phương pháp. Vì sao chỉ có 35 lệnh? (07/12/2026)

Báo cáo đầy đủ: [BAO_CAO_V1.md](BAO_CAO_V1.md). Chạy lại: `python evaluate.py`.

- **35 lệnh** = 49 lệnh vào từ 01/05 (dữ liệu tới 30/11), bỏ 11 lệnh GBPUSD/US100 (mã không được phép), bỏ 3 lệnh BTCUSD không đặt SL.
- **Lãi thật:** +21.29R, 0.61R/lệnh, t = 2.96 (p = 0.003), khoảng tin cậy 95% 0.23–1.02R/lệnh.
- **Lãi đến từ biên độ, không đến từ tỷ lệ thắng:** 14 thắng vs 12 thua (không khác biệt có ý nghĩa). 9 lệnh chạm TP được +22.5R, 26 lệnh còn lại cộng lại −1.2R.
- **Lợi thế nằm ở điểm vào:** vào ngẫu nhiên với cùng SL và cùng cách quản lý v1 chỉ được 0.07R/lệnh (chiều ngẫu nhiên) hoặc 0.23R/lệnh (đúng chiều, sai thời điểm). Cả 200 lần thử đều không đạt 21.29R.
- **Overfit nhẹ:** cả 108 biến thể quanh v1 đều lãi (ở giữa +17.7R). Kiểm định chéo cho 0.44–0.56R/lệnh. → **Kỳ vọng thực tế khoảng 0.45–0.55R/lệnh.**
- **Rủi ro:**
  - thua đến theo cụm (runs test p = 0.047): đợt sụt giảm −3.16R gồm 9 lệnh liên tiếp không thắng từ 30/09 đến 16/10;
  - với kịch bản 0.3R/lệnh: sụt giảm 95% là −7.2R trên 35 lệnh và −9.9R trên 100 lệnh.
- **Thực thi:** trễ ≤ 30 phút, ngủ 0h–6h và trượt SL đều chỉ mất 0.1–0.6R. Gộp tất cả các yếu tố bi quan còn +18.9R. Chi phí phải tới 0.61R/lệnh thì v1 mới hết lãi.
- **FTMO** (1R = 1%): đạt +10R trước khi mất −10R gần 100%, trung vị 16 lệnh. Với kịch bản 0.3R/lệnh: 99.4%, trung vị 30 lệnh.
- **Bỏ TP** cho +31R, nhưng do 2 lệnh BTCUSD, trong đó có 1 lệnh hết dữ liệu khi vẫn đang mở. **TP 3R** hơn 1.5R nhưng dựa trên rất ít lệnh. Giữ TP 2.5R.

Câu hỏi đang mở (từ C12):
- [ ] Lệnh Sell yếu hơn rõ rệt: 17 lệnh, 0.28R/lệnh, so với Buy 18 lệnh, 0.92R/lệnh. Do thị trường giai đoạn này hay do setup?
- [ ] Vào lệnh lúc 0h–6h giờ VN: 3 lệnh, −1.86R, cả 3 đều nằm trong đợt sụt giảm tháng 10. Có nên tránh giờ này?
- [ ] Tháng 10 có 12 lệnh (nhiều nhất), tổng −1.4R. Vào nhiều lệnh có phải dấu hiệu thị trường không hợp setup?

### C13. So v1 với cách anh quản lý thật, từng lệnh (08/12/2026)

Chi tiết: [BAO_CAO_V1.md](BAO_CAO_V1.md) mục 14.

- **Tổng bằng nhau (+21.29R)** nhưng chỉ 9/35 lệnh giống nhau: v1 hơn ở 13 lệnh (+7.03R), anh hơn ở 13 lệnh (+6.77R). Về thống kê hai cách như nhau (xác suất v1 tốt hơn 49%).
- **v1 hơn +5.7R nhờ thông số mới:** TP 2.5R thay cho chốt quanh 2R (+3.28R, 7 lệnh); dời hòa vốn ở +0.75R thay cho +0.5R (USDJPY 30/11, +2.46R).
- **Anh hơn +5.7R nhờ phán đoán:**
  - trước hòa vốn anh cắt quanh entry, còn v1 chờ nến H1 đóng (−1.78R, 9 lệnh);
  - v1 thoát "quay về entry" đúng lệnh XAUUSD 26/05 về sau chạm TP (−2.15R);
  - anh chốt lời nhỏ trước khi v1 bị quét ở hòa vốn (−1.54R, 3 lệnh, trong đó 13/07 trượt vì CPI).
- **Rủi ro:**
  - anh: sụt giảm −2.86R, không lệnh nào mất đủ 1R, tỷ lệ thắng 51%;
  - v1: sụt giảm −3.16R, 1 lệnh −1R, tỷ lệ thắng 40% nhưng lệnh thắng lớn hơn (1.87R so với 1.34R).
- Thử cho v1 thoát ngay khi giá chạm entry (thay vì chờ nến H1 đóng): còn 19.5R, kém hơn.

Câu hỏi đang mở (từ C13):
- [ ] Có quy tắc cơ học nào cho giai đoạn trước hòa vốn tốt bằng anh cắt tay (anh hơn v1 trung bình 0.2R/lệnh)? Ví dụ: thoát khi giá chạm entry sau N giờ, hoặc dùng nến M15. Thử trên lệnh mới, không tối ưu tiếp trên 35 lệnh cũ.

### C14. Có đẩy TP xa hơn 2.5R, hoặc rút ngắn SL được không? (08/12/2026)

Chi tiết: [BAO_CAO_V1.md](BAO_CAO_V1.md) mục 15. Cách tính: SL mới = f × SL gốc; 1R mới vẫn là 1% tài khoản; các ngưỡng v1 tính theo R mới.

- **Lệnh chạm TP 2.5R còn chạy tiếp bao xa:** 8/9 lệnh lên được ≥ 3R, 4/9 lên ≥ 3.5R, chỉ 2/9 lên ≥ 4R (cả 2 đều BTCUSD).
- **TP 3R / 3.5R / 5R:** +22.8 / +23.5 / +24.0R, so với v1 +21.3R. Xác suất tốt hơn v1 chỉ 70–76%. Lợi thế của TP 3R phụ thuộc đúng 1 lệnh (USDJPY 29/06 lên 2.63R rồi quay về entry). Kiểm định chéo chọn TP: +21.03R, **không hơn v1**. → Giữ TP 2.5R, theo dõi TP 3R trên lệnh mới.
- **Rút SL:** 3 lệnh thắng lớn từng âm −0.77 / −0.84 / −0.90R (cộng lại +7.5R).
  - SL ≤ 80% gốc: chỉ còn +6.8 đến +18R, lệnh mất đủ 1R tăng lên 3–7 lệnh.
  - SL 90% trông tốt hơn (+23.3R), nhưng XAUUSD 14/05 sống sót chỉ nhờ 0.0003R (0.017 USD). Ở SL 89.9% tổng tụt xuống 19.6R. Đây là ảo giác.
  - → **Không rút ngắn SL.**
- `python evaluate.py` mục `sl_tp.tp_runup` tự đo lệnh chạm 2.5R có lên tiếp 3R không, nên anh không cần ghi chép thêm.

Câu hỏi đang mở (từ C14):
- [ ] Sau 30–50 lệnh mới: lệnh chạm 2.5R có còn ~8/9 lần lên được 3R không? Nếu có thì xét đổi TP lên 3R.

### C15. Hỏi đáp chi tiết các luật thoát sớm của v1, lấy ví dụ lệnh USDJPY 30/11 (15/12/2026)

Đối chiếu với code `simulate_v` trong `backtest.py` (tham số V1). Giờ ghi theo giờ VN; giờ máy chủ MT5 = giờ VN − 5 tiếng (mùa đông).

**1. Đỉnh/đáy fractal (dùng cho phá vỡ giả và gãy cấu trúc)**
- Fractal 3 nến H1:
  - Đỉnh: nến giữa có râu cao hơn nến liền trước, và nến liền sau không cao hơn (bằng vẫn tính).
  - Đáy: làm ngược lại.
- Chỉ được coi là đỉnh/đáy khi nến thứ 3 đã đóng cửa.
- Luôn dùng đỉnh/đáy xác nhận gần nhất. Có đỉnh/đáy mới thì thay cái cũ, kể cả khi đỉnh mới thấp hơn (hoặc đáy mới cao hơn).
- **Chỉ tính các nến từ lúc vào lệnh trở đi.** Nến đầu tiên là nến H1 chứa phút vào lệnh. Đỉnh/đáy sớm nhất được xác nhận khi nến H1 thứ 3 đóng cửa, nên trong 2–3 giờ đầu chưa thể có phá vỡ giả hay gãy cấu trúc.
- File quy tắc docx: mục gãy cấu trúc ghi rõ "hình thành sau khi vào lệnh", còn mục phá vỡ giả chưa ghi. Backtest tính cả hai theo "sau khi vào lệnh".

**2. Nến nhấn chìm ngược chiều**
- Chỉ xét thân nến, râu không tính.
- Với lệnh Mua, nến nhấn chìm ngược chiều phải là nến giảm, có giá mở ≥ đỉnh thân nến trước và giá đóng ≤ đáy thân nến trước.
- Màu nến trước không quan trọng. Giá bằng nhau vẫn tính.
- Với lệnh Bán thì làm ngược lại.

**3. Phá vỡ giả**
- Cần đủ các điều kiện:
  - lãi cao nhất từ lúc vào lệnh < +0.5R;
  - một nến H1 có râu vượt đỉnh gần nhất (râu lên ít nhất +0.1R) nhưng đóng cửa không vượt đỉnh;
  - **ngay nến kế tiếp** là nến nhấn chìm ngược chiều.
- Đủ điều kiện thì đóng lệnh lúc nến nhấn chìm đóng cửa.
- Cơ hội chỉ kéo dài đúng 1 cây nến sau nến quét đỉnh.

**4. Gãy cấu trúc**
- Cần đủ 3 điều kiện:
  1. giá **đã từng** chạm −0.5R (râu cũng tính);
  2. **đã từng** có một nến nhấn chìm ngược chiều, vào bất kỳ lúc nào từ khi vào lệnh;
  3. một nến H1 **đóng cửa** dưới đáy gần nhất (râu thủng đáy không tính).
- Thứ tự không quan trọng. Chạm −0.5R xong giá hồi lên thì vẫn được nhớ là "đã chạm".
- Mỗi lần nến H1 đóng cửa, kiểm tra xem đã đủ cả 3 chưa. Đủ thì cắt ngay ở giá đóng của nến đó.
- Khi giá hồi lên tạo đáy mới cao hơn, mốc cắt dịch lên theo, nên có lệnh bị cắt khi chỉ lỗ nhẹ. Ví dụ: lệnh Mua entry 100, 1R = 10, chạm 95, hồi lên 102, tạo đáy 99, có nến nhấn chìm, rồi một nến đóng ở 98.5 → cắt ở −0.15R.
- Không còn xét nữa khi:
  - giá đã chạm +0.75R (SL về entry, tắt mọi luật thoát sớm);
  - giá đã chạm +0.3R: khi đó luật quay về entry cắt trước, ngay khi một nến H1 đóng dưới entry.

**5. Quay về entry**
- Áp dụng khi lãi cao nhất ≥ +0.3R và SL chưa về entry.
- Chỉ xét giá đóng nến H1: đóng ≤ entry là đóng lệnh ngay lúc nến đóng cửa, kể cả khi đóng đúng bằng entry.
- Râu xuống dưới entry rồi đóng lại trên entry thì không cắt.

**6. Lệnh USDJPY 30/11 (Mua 159.674, SL 159.174, 1R = 0.5): không vi phạm luật thoát sớm nào. V1 chạm TP 02/12.**
- Đỉnh fractal đầu tiên: +0.18R (~159.76), nến 17:00–18:00, xác nhận lúc 19:00.
- Nến 22:00–23:00 quét đỉnh: râu +0.23R, đóng +0.09R. Nến 23:00–00:00 là nến tăng (+0.09 → +0.14R), không nhấn chìm, nên **không có phá vỡ giả**. Muốn bị cắt, nến này phải là nến giảm mở ≥ +0.09R (159.72) và đóng ≤ −0.13R (159.61).
- 3 nến giảm liên tiếp 00:00–03:00 ngày 01/12 (đóng 159.669 → 159.603 → 159.487) cũng không vi phạm luật nào:
  - sâu nhất −0.44R (159.456), chưa chạm −0.5R (159.424);
  - không nến nào là nhấn chìm. Gần nhất là nến 00:00–01:00: mở 159.742, thiếu 0.3 pip so với đỉnh thân 159.745 của nến trước;
  - giá đóng chưa xuống dưới đáy gần nhất 159.454;
  - lãi cao nhất mới +0.23R, chưa tới +0.3R, nên luật quay về entry chưa có hiệu lực.
- V1 không có luật kiểu "giảm liên tiếp N nến thì cắt".

**7. Thống kê lý do đóng lệnh của v1 trên 35 lệnh**

TP 9, quay về entry 8, SL 6, gãy cấu trúc 6, đóng chiều thứ Sáu 5, phá vỡ giả 1 (BTCUSD 19/10, +0.01R).

| Lệnh gãy cấu trúc (giờ VN) | Chiều | v1 cắt ở | Nếu tắt luật này |
|---|---|---|---|
| USDJPY 16/07 22:51 | Mua | −0.31R | −0.04R (thứ Sáu) |
| USDJPY 05/10 19:53 | Mua | −0.38R | −0.22R (quay về entry) |
| XAUUSD 07/10 21:36 | Bán | −0.56R | −1R (SL) |
| USDJPY 09/10 01:09 | Bán | −0.47R | −1R (SL) |
| USDJPY 09/10 01:11 | Bán | −0.39R | −1R (SL) |
| XAUUSD 27/10 14:58 | Bán | −0.80R | −1R (SL) |
| **Tổng** | | **−2.91R** | **−4.26R** |

- Luật gãy cấu trúc cứu được 1.35R trên 6 lệnh. 4 lệnh lẽ ra mất đủ −1R.
- 2 lệnh Mua USDJPY bị cắt lỗ hơn so với giữ.
- Điểm yếu: phải đợi nến đóng cửa nên có lúc cắt muộn (XAUUSD 27/10 cắt ở −0.80R).

Câu hỏi đang mở (từ C15):
- [ ] Thêm cụm "hình thành sau khi vào lệnh" vào mục phá vỡ giả trong file quy tắc docx cho thống nhất với backtest.

### C16. Nhồi thêm 1 lệnh để ăn thêm xu hướng: nhồi bao nhiêu, ở đâu? → bản v2 (16/12/2026)

Cách thử: khi giá chạm +X R thì khớp một lệnh dừng cùng chiều, khối lượng f × lệnh gốc. Hai lệnh đóng cùng lúc theo luật v1 (TP 2.5R, đóng chiều thứ Sáu). Có tính spread khi khớp lệnh nhồi. Khi không nhồi, mô phỏng cho đúng v1 (+21.29R, khớp 35/35 lệnh).

Hai cách đặt SL:
- **Kiểu A:** SL chung theo v1: entry gốc, chạm +2R thì dời lên +0.9R.
- **Kiểu B:** sau khi nhồi, dời SL chung lên mức hòa vốn tổng.

**SL kiểu A** (v1: +21.29R, sụt giảm tối đa −3.16R):

| Nhồi ở | 0.5 lot: tổng R | Sụt giảm | 1 lot: tổng R | Sụt giảm |
|---|---|---|---|---|
| +0.5R | 29.10 | −3.65 | 36.91 | −4.16 |
| +0.75R | 27.69 | −3.90 | 34.09 | −4.66 |
| +1.0R | 27.36 | −3.65 | 33.43 | −4.15 |
| **+1.25R** | **26.99** | **−3.16** | 32.69 | −3.16 |
| +1.5R | 25.74 | −3.16 | 30.19 | −3.16 |
| +2.0R | 23.51 | −3.16 | 25.74 | −3.16 |

**SL kiểu B tệ hơn:**
- Dời SL chung lên sớm làm lệnh gốc bị quét ở các nhịp hồi.
- Kết quả lên xuống thất thường, nhiều mức thấp hơn v1.

**Nhồi ở +0.5R:** lúc đó SL gốc còn ở −1R, nên nếu bị quét thì lệnh nhồi mất 1.5 lần khối lượng. Rủi ro tăng thật.

**Chọn: nhồi ở +1.25R, 0.5 lot, SL kiểu A.**
- Kết quả +26.99R, sụt giảm không tăng.
- 11 lệnh chạm +1.25R: 9 lệnh tới TP, 2 lệnh đóng chiều thứ Sáu ở +1.25R và +1.46R, không lệnh nào quay về entry.
- So với tăng rủi ro mỗi lệnh lên 1.25%: cách đó được khoảng 26.6R nhưng sụt giảm tăng lên −3.95R.

**Rủi ro:**
- Nhồi ở +1.25R chỉ có lãi khi trên 50% số lệnh nhồi chạy tới TP. Mẫu hiện tại 9/11, khoảng tin cậy 95% là 52–95%.
- Khi giá quay về entry, lệnh gốc hòa vốn nhưng lệnh nhồi mất 0.625R.
- Gap giá có thể trượt qua SL.

Người dùng chốt đưa phương án này thành **v2**:
- `V2` trong `backtest.py`.
- File quy tắc `tradingrules&journal/BỘ QUY TẮC GIAO DỊCH NGOẠI HỐI - CFD v2.docx`: Phần V mục 2 mới, Phần VI mục 6 thêm ghi chú về lệnh nhồi.

**Toàn văn mục nhồi lệnh của v2:**
- Ngay khi vào lệnh gốc, đặt sẵn lệnh chờ cùng chiều (Buy Stop / Sell Stop) ở Entry ± 1.25R, lot = 0.5 × lot gốc, SL = Entry gốc, TP = TP gốc (+2.5R).
- Lệnh chờ chỉ khớp khi giá đã qua +0.75R, nên lệnh gốc đã về BE. Tổng rủi ro lúc đó là 0.625R, dưới 1R.
- Khớp rồi thì đi chung với lệnh gốc: chạm +2R thì dời SL cả hai lên +0.9R; cùng TP, cùng SL, cùng đóng trước 22h thứ Sáu.
- Lệnh gốc đóng trước khi lệnh chờ khớp (thoát sớm, SL, tin đỏ, cuối tuần) thì xóa lệnh chờ.
- Tin đỏ: lệnh chờ đặt sẵn không tính là mở lệnh mới; lệnh nhồi đã khớp thì giữ qua tin cùng lệnh gốc. Backtest không mô phỏng tin.
- Kết quả lệnh nhồi theo R lệnh gốc: TP +0.625R; về entry −0.625R; chạm +2R rồi về +0.9R thì −0.175R.

Câu hỏi đang mở (từ C16):
- [ ] Sau 30–50 lệnh mới: lệnh nhồi có còn trên 50% số lần chạy tới TP không? Dưới 50% thì bỏ nhồi, quay về v1.

### C17. Có cách nào nâng hiệu quả hơn V2 không? (16/12/2026)

Mọi phép thử dưới đây đều trên 35 lệnh, điểm vào và SL ban đầu là của anh, lệnh gốc quản lý theo v1. Script chạy tạm, không lưu trong repo; mô phỏng đã kiểm khớp v1 (+21.29R) và v2 (+26.99R) từng lệnh.

**1. Thử 1.344 cách nhồi lệnh**
- Các yếu tố thay đổi:
  - điểm nhồi: +0.5 đến +2R;
  - khối lượng: 0.25–1 lot;
  - SL lệnh nhồi: ở entry gốc, hoặc cách giá nhồi 0.5 / 0.75 / 1R;
  - TP lệnh nhồi: 2.5 / 3 / 3.5R (lệnh gốc chốt rồi thì lệnh nhồi dời SL lên +2R);
  - nhồi 1 hoặc 2 lần;
  - cách khớp: chạm giá là khớp, hoặc chờ nến H1 đóng cửa qua mức.
- **Cao nhất 48.3R:** nhồi 2 lần × 1 lot từ +0.5R. Sụt giảm −4.16R, rủi ro lúc khớp 3–3.75%, vi phạm luật 1%.
  - Phần R thêm tăng đúng tỉ lệ với khối lượng: 2 lot → 75R, 3 lot → 102R. Vì vậy so tổng R mà không xét rủi ro là vô nghĩa.
- **Cùng điều kiện với v2** (rủi ro lúc khớp ≤ 1%, sụt giảm không tệ hơn v1): tốt nhất 32.7R. Đó chính là v2 nhồi 1 lot (SL lệnh nhồi ở +0.25R); phần thêm đến từ đúng 9 lệnh chạm TP.
- **Yếu tố nào quan trọng:**
  - khối lượng và điểm nhồi quyết định hết (nhồi càng to, càng sớm thì R càng nhiều, tức là tăng rủi ro);
  - TP lệnh nhồi gần như không ảnh hưởng (26.8 / 26.9 / 26.8R);
  - SL sát (cách giá nhồi 0.5R) tệ hơn SL ở entry vì bị quét;
  - chạm là khớp tốt hơn chờ nến đóng (27.5 so với 26.1R).
- **Kiểm định chéo** (chọn cách tốt nhất trên 4/5 lệnh, thử trên 1/5 còn lại) vẫn hơn v2. Nhưng nó không phát hiện được rủi ro chính: trong mẫu chưa lệnh nào chạm +1.25R rồi quay về entry.
- → **Không có cách nhồi nào "khôn" hơn v2.** Muốn nhiều R hơn chỉ có cách tăng rủi ro.

**2. Tám nhóm ý tưởng mới (không phải nhồi lệnh), khoảng 130 biến thể, áp lên v1**

| Ý tưởng | Tốt nhất | Kiểm định chéo | Kết luận |
|---|---|---|---|
| Trailing stop cách đỉnh k R, bỏ TP | 27.1R | 23.4R | Không vững |
| Trailing theo đáy fractal H1 | 23.4R | 19.1R | Kém v1 khi chọn trên dữ liệu mới |
| Chốt một phần (25% ở +2R, còn lại TP 3.5R) | 21.8R | 20.4R | Gần như không khác |
| Cắt lệnh ì (24h chưa lãi +0.5R thì đóng) | 21.5R | 21.3R | Gần như không khác |
| Lệnh ì thì dời SL lên −0.5 / −0.25R | = v1 | 20.4R | Không biến thể nào hơn v1 |
| Giữ lệnh tối đa 12–72 giờ | = v1 | 21.2R | Không biến thể nào hơn v1 |
| Vào lệnh limit giá tốt hơn (hồi 0.1–0.5R, chờ 1–12h) | = v1 | 21.2R | Không biến thể nào hơn v1 |
| Bỏ lệnh chồng / dừng trong ngày sau khi lỗ 0.5–1R | = v1 | 19.1R | Không biến thể nào hơn v1 |

- **Trailing cách đỉnh 1.5R:**
  - +5.8R hơn v1 đến từ 2 lệnh BTCUSD (01/06, 18/08) chạy tới +7.5R. Bỏ 2 lệnh đó thì kém v1 1.5R.
  - Rất nhạy với thông số: cách đỉnh 1R chỉ còn 13.4R.
  - Khớp với C14: chỉ BTCUSD hay chạy quá 4R.
- **Khối lượng theo lệnh trước** (×1.5 sau lệnh thắng: 22.9R) là tăng rủi ro, không tính là cải tiến.
- → **Quản lý lệnh của v1 gần như hết chỗ cải thiện.** Đòn bẩy còn lại là điểm vào: toàn bộ lãi nằm ở 9 lệnh chạm TP. Bước tiếp theo nên là phân tích `tieu_chi_vao_lenh_v1.xlsx` khi anh điền xong.

**3. Vì sao v2 vẫn là phương án tốt nhất, và vì sao chưa áp dụng ngay**
- **Vững hơn trailing:**
  - lợi thế chia đều 9 lệnh (+0.62R/lệnh); bỏ 2 lệnh có lợi nhất vẫn hơn v1 khoảng +4.5R;
  - nhồi ở +1 / +1.25 / +1.5R đều hơn v1;
  - sụt giảm không đổi.
- **Chưa chứng minh được:** tỉ lệ lệnh nhồi tới TP là 9/11 (82%), khoảng tin cậy 95% (Wilson) là 52–95%.
  - Cách tính: tâm = (p + z²/2n) / (1 + z²/n); nửa bề rộng = z·√(p(1−p)/n + z²/4n²) / (1 + z²/n), với z = 1.96.
  - Công thức p ± 1.96·√(p(1−p)/n) ra 59–105%, sai khi mẫu nhỏ.
- **Mất bao lâu để biết:**
  - khoảng 5–6 lệnh/tháng, 1/3 số lệnh chạm +1.25R, nên khoảng 1.7 lần nhồi/tháng;
  - 30–50 lệnh mới (6–9 tháng) cho khoảng 10–16 lần nhồi;
  - nếu tỉ lệ thật quanh 80%: khoảng 16 lần nhồi cho khoảng 57–93% (cận dưới vượt 50%), khoảng 25 lần nhồi cho cận dưới khoảng 60%.

**Quyết định của anh (16/12/2026):**
- Giao dịch theo **v1**.
- **v2 chỉ theo dõi trên lệnh thật:** dashboard, tab Hiệu quả phương pháp → Theo V2, lọc từ 16/12/2026, bảng Lệnh nhồi (V2).
- Khoảng mỗi 5 lần nhồi xem lại một lần.
- Áp dụng v2 khi cận dưới khoảng tin cậy của tỉ lệ lệnh nhồi tới TP vượt 50%. Nếu tỉ lệ dưới 50% thì bỏ v2.

Câu hỏi đang mở (từ C17):
- [ ] Phân tích tiêu chí vào lệnh (`tieu_chi_vao_lenh_v1.xlsx`) để tìm tiêu chí phân biệt lệnh chạm TP với lệnh thua.
