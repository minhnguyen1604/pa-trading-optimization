"""
Bang cham tieu chi vao lenh (Phan I-IV bo quy tac v1) cho cac lenh ma duoc phep tu 01/05/2026.

    python entry_sheet.py            -> tao tradingrules&journal/tieu_chi_vao_lenh_v1.xlsx (khong ghi de neu da co)
    python entry_sheet.py --force    -> tao lai tu dau (MAT het du lieu anh da dien!)

Moi lenh 1 dong. Cot vang = anh dien (nhin bieu do). Cot xam = em dien tu du lieu. Cot trang = cong thuc tu cham.
Sheet "Kết quả" (an) chua R thuc te va R theo v1, de anh dien ma khong bi anh huong boi ket qua.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

import backtest as bt
import evaluate as ev

OUT = bt.ROOT / "tradingrules&journal" / "tieu_chi_vao_lenh_v1.xlsx"
FIRST = 3                                   # dong du lieu dau tien (dong 1: nhom, dong 2: ten cot)
FONT = "Arial"

YN = ["Có", "Không"]
TREND = ["Tăng", "Giảm", "Sideway"]
PATTERNS = ["Cờ", "Nêm", "Tích lũy theo trendline", "Vai–Đầu–Vai", "Vai–Đầu–Vai ngược", "Hộp đi ngang",
            "Tam giác", "Cốc tay cầm", "2–3 đỉnh/đáy", "Khác"]

# (khoa, ten cot, nhom, ai dien: "em" | "anh" | "ct", danh sach chon / kieu, cong thuc, quy tac trich tu file Word, vi du)
# Cong thuc viet bang {khoa} -> thay bang o cung dong.
COLS = [
    # ---- 0. Thong tin lenh ----
    ("id", "Mã lệnh", "0. Thông tin lệnh", "em", None, None, "", "L01"),
    ("open_vn", "Ngày giờ vào (VN)", "0. Thông tin lệnh", "em", "datetime", None, "", "14/05/2026 10:59"),
    ("symbol", "Mã", "0. Thông tin lệnh", "em", None, None, "", "XAUUSD"),
    ("dir", "Chiều", "0. Thông tin lệnh", "em", None, None, "", "Sell"),
    ("entry", "Giá vào", "0. Thông tin lệnh", "em", "price", None, "", "4674.88"),
    ("sl", "SL gốc", "0. Thông tin lệnh", "em", "price", None, "SL đầu tiên trong lịch sử dời SL/TP.", "4724.01"),
    ("tp", "TP gốc", "0. Thông tin lệnh", "em", "price", None, "", "4573.56"),
    ("risk", "Khoảng SL (giá)", "0. Thông tin lệnh", "em", "price", None, "11. R là khoảng cách từ entry đến SL.",
     "49.13"),
    ("min_h1", "Phút sau khi nến H1 gần nhất đóng", "0. Thông tin lệnh", "em", "int", None,
     "Gợi ý để tìm nến phá vỡ: vào lệnh bao nhiêu phút sau lần đóng nến H1 gần nhất (giờ server).", "59"),
    ("min_h4", "Phút sau khi nến H4 gần nhất đóng", "0. Thông tin lệnh", "em", "int", None,
     "Như trên, với nến H4 (nến H4 của FTMO đóng lúc 0h, 4h, 8h… giờ server).", "179"),
    ("link", "Biểu đồ FTMO", "0. Thông tin lệnh", "em", None, None, "Trang biểu đồ của lệnh trên FTMO Metrix.",
     "Mở"),

    # ---- 1. Xu huong va chon setup ----
    ("h4", "Xu hướng H4", "1. Xu hướng (Phần I, II)", "anh", TREND, None,
     "I.1 Một khung có xu hướng khi: nến đóng cửa phá qua đỉnh cũ liền kề gần nhất (tăng) hoặc đáy cũ liền kề gần "
     "nhất (giảm), VÀ EMA25 của khung đó dốc cùng hướng. I.2 Sideway: 2 yếu tố không đồng thuận, hoặc EMA25 đi ngang "
     "và nến dao động quanh EMA25.", "Giảm"),
    ("d1", "Xu hướng D1", "1. Xu hướng (Phần I, II)", "anh", TREND, None, "Như trên, trên khung D1.", "Giảm"),
    ("h4_pb", "H4 là sóng hồi, đã chạm vùng cản D1", "1. Xu hướng (Phần I, II)", "anh", YN, None,
     "Phần II: D1 có xu hướng rõ, H4 đang đi ngược hướng D1 và đã chạm vùng cản của D1 (EMA25 D1 hoặc vùng hỗ trợ/"
     "kháng cự trên D1). Khi đó xu hướng chính là D1.", "Không"),
    ("main_tf", "Khung xu hướng chính", "1. Xu hướng (Phần I, II)", "ct", None,
     '=IF(OR({h4}="",{d1}=""),"",IF({h4_pb}="Có","D1",IF({h4}<>"Sideway","H4",IF({d1}<>"Sideway","D1","Không có"))))',
     "Phần II bước 1: mặc định H4; H4 sideway thì lên D1; H4 là sóng hồi của D1 thì D1; cả hai sideway thì không có.",
     "H4"),
    ("main_dir", "Hướng xu hướng chính", "1. Xu hướng (Phần I, II)", "ct", None,
     '=IF({main_tf}="","",IF({main_tf}="H4",{h4},IF({main_tf}="D1",{d1},"Không có")))', "", "Giảm"),
    ("wave", "Nhịp hồi thứ", "1. Xu hướng (Phần I, II)", "anh", "int", None,
     "I.6 Đếm trên khung xu hướng chính. Nhịp 1 là nhịp hồi ngay sau lần phá đỉnh/đáy đầu tiên xác lập xu hướng; mỗi "
     "lần phá đỉnh/đáy mới rồi hồi lại thì +1; hồi nhiều lần mà chưa phá đỉnh/đáy mới vẫn là cùng một nhịp; xu hướng "
     "bị vô hiệu thì đếm lại.", "2"),
    ("setup_user", "Setup anh chọn khi vào lệnh", "1. Xu hướng (Phần I, II)", "anh", [1, 2, 3], None,
     "1 = Tiếp diễn xu hướng, 2 = Đảo chiều, 3 = Phá vỡ vùng đi ngang.", "1"),
    ("setup_rule", "Setup theo bảng Phần II", "1. Xu hướng (Phần I, II)", "ct", None,
     '=IF({main_dir}="","",IF({main_dir}="Không có",3,'
     'IF(OR(AND({main_dir}="Tăng",{dir}="Buy"),AND({main_dir}="Giảm",{dir}="Sell")),1,'
     'IF({wave}="","",IF({wave}>=3,2,"Không giao dịch")))))',
     "Phần II bước 2: thuận xu hướng chính → Setup 1; ngược xu hướng chính từ nhịp hồi 3 → Setup 2; không có xu "
     "hướng chính → Setup 3; ngược xu hướng chính ở nhịp hồi 1–2 → không giao dịch.", "1"),
    ("chk_setup", "✔ Chọn đúng setup", "1. Xu hướng (Phần I, II)", "ct", None,
     '=IF(OR({setup_rule}="",{setup_user}=""),"",IF({setup_rule}&""={setup_user}&"","Đạt","Trượt"))', "", "Đạt"),

    # ---- 2. Mo hinh ----
    ("model_tf", "Khung mô hình", "2. Mô hình (I.4, 5, 7)", "anh", ["H1", "H4"], None,
     "I.4 Khung tìm vùng tích lũy và vào lệnh. Chỉ dùng H1 hoặc H4 (Setup 3: H4).", "H1"),
    ("pattern", "Loại mô hình", "2. Mô hình (I.4, 5, 7)", "anh", PATTERNS, None,
     "Setup 1: cờ, nêm, trendline, (vai–đầu–vai), hộp, cốc tay cầm. Setup 2: vai–đầu–vai (ngược), 2–3 đỉnh/đáy, nêm, "
     "hộp. Setup 3: hộp, tam giác, nêm, trendline.", "Cờ"),
    ("upper", "Giá biên trên tại nến phá vỡ", "2. Mô hình (I.4, 5, 7)", "anh", "price", None,
     "Giá của biên trên mô hình ở vị trí nến phá vỡ (với trendline/nêm thì đọc giá của đường tại nến đó).",
     "4690"),
    ("lower", "Giá biên dưới tại nến phá vỡ", "2. Mô hình (I.4, 5, 7)", "anh", "price", None, "Như trên.", "4672"),
    ("touch_up", "Số điểm chạm biên trên", "2. Mô hình (I.4, 5, 7)", "anh", "int", None,
     "I.7 Mỗi biên ít nhất 3 điểm chạm. Không được cố vẽ, gượng ép.", "3"),
    ("touch_dn", "Số điểm chạm biên dưới", "2. Mô hình (I.4, 5, 7)", "anh", "int", None, "Như trên.", "4"),
    ("impulse", "Số nến sóng đẩy", "2. Mô hình (I.4, 5, 7)", "anh", "int", None,
     "I.5 Đếm trên khung mô hình, từ nến tạo đáy khởi đầu đến nến tạo đỉnh của con sóng đẩy liền trước (xu hướng "
     "tăng); xu hướng giảm thì từ đỉnh khởi đầu đến đáy.", "20"),
    ("accum", "Số nến tích lũy", "2. Mô hình (I.4, 5, 7)", "anh", "int", None,
     "I.5 Từ nến tạo đỉnh/đáy đó đến nến ngay trước nến phá vỡ.", "14"),
    ("nested", "Có mô hình khung lớn hơn bao ngoài", "2. Mô hình (I.4, 5, 7)", "anh", YN, None,
     "I.7 Khi có nhiều mô hình lồng nhau, ưu tiên mô hình ở khung lớn hơn.", "Không"),
    ("clarity", "Độ rõ của mô hình (1–3)", "2. Mô hình (I.4, 5, 7)", "anh", [1, 2, 3], None,
     "Tự chấm: 3 = rất rõ, ai nhìn cũng thấy; 2 = khá rõ; 1 = phải cố mới vẽ được. Không có trong rule, dùng để "
     "kiểm tra xem mô hình rõ có cho kết quả tốt hơn không.", "3"),
    ("ratio", "Tích lũy / sóng đẩy", "2. Mô hình (I.4, 5, 7)", "ct", "ratio",
     '=IF(OR({impulse}="",{accum}=""),"",IF({impulse}=0,"",{accum}/{impulse}))', "", "0.70"),
    ("chk_len", "✔ Độ dài tích lũy", "2. Mô hình (I.4, 5, 7)", "ct", None,
     '=IF(OR({ratio}="",{setup_user}=""),"",IF({ratio}>=IF({setup_user}=1,0.5,1),"Đạt","Trượt"))',
     "Phần III: Setup 1 ≥ 1/2 sóng đẩy; Setup 2 và 3 ≥ 1 lần sóng đẩy.", "Đạt"),
    ("chk_touch", "✔ ≥ 3 điểm chạm mỗi biên", "2. Mô hình (I.4, 5, 7)", "ct", None,
     '=IF(OR({touch_up}="",{touch_dn}=""),"",IF(AND({touch_up}>=3,{touch_dn}>=3),"Đạt","Trượt"))', "", "Đạt"),

    # ---- 3. Kep truoc pha vo ----
    ("squeeze_n", "Số nến kẹp liên tiếp ngay trước phá vỡ", "3. Kẹp trước phá vỡ (I.9)", "anh", "int", None,
     "I.9 Đếm số nến liên tiếp của khung mô hình, ngay trước nến phá vỡ, thỏa đồng thời: EMA25 khung mô hình nằm "
     "bên trong mô hình; giá đóng cửa nằm giữa EMA25 và biên sắp bị phá (Long: EMA25 ở dưới, biên trên ở trên; "
     "Short: biên dưới ở dưới, EMA25 ở trên).", "6"),
    ("ema_touch", "Có nến chạm EMA25 trong đoạn kẹp", "3. Kẹp trước phá vỡ (I.9)", "anh", YN, None,
     "I.9 Có ít nhất một nến chạm EMA25 (thân hoặc râu).", "Có"),
    ("chk_squeeze", "✔ Kẹp ≥ 5 nến", "3. Kẹp trước phá vỡ (I.9)", "ct", None,
     '=IF(OR({squeeze_n}="",{ema_touch}=""),"",IF(AND({squeeze_n}>=5,{ema_touch}="Có"),"Đạt","Trượt"))', "",
     "Đạt"),

    # ---- 4. Vat can D1 ----
    ("obst", "Có vật cản D1 phía trước", "4. Vật cản D1 (I.10)", "anh", YN, None,
     "I.10 Đỉnh/đáy cũ, hoặc vùng hợp lưu ≥ 3 điểm chạm trên D1, nằm phía trước theo hướng lệnh. Đỉnh/đáy của con "
     "sóng đẩy liền trước vùng tích lũy không tính.", "Có"),
    ("obst_R", "Khoảng cách tới vật cản D1 gần nhất (R)", "4. Vật cản D1 (I.10)", "anh", "ratio", None,
     "Khoảng cách từ entry tới vật cản, chia cho khoảng SL. Ví dụ vật cản cách entry 98 giá, SL 49 giá → 2.0. "
     "Để trống nếu không có vật cản.", "2.0"),
    ("chk_obst", "✔ Không có vật cản trong 1R", "4. Vật cản D1 (I.10)", "ct", None,
     '=IF({obst}="","",IF({obst}="Không","Đạt",IF({obst_R}="","",IF({obst_R}>1,"Đạt","Trượt"))))',
     "Phần III: có vật cản D1 trong khoảng 1R tính từ entry thì loại.", "Đạt"),

    # ---- 5. EMA khi pha vo ----
    ("bo_time", "Giờ đóng nến phá vỡ (VN)", "5. Nến phá vỡ và EMA (III)", "anh", "datetime", None,
     "Giờ ĐÓNG CỬA của nến phá vỡ trên khung mô hình, theo giờ Việt Nam. Ví dụ nến H1 mở 10h, đóng 11h → ghi 11:00. "
     "Em dùng giờ này để tự lấy giá đóng cửa và EMA25.", "14/05/2026 10:00"),
    ("bo_close", "Giá đóng nến phá vỡ", "5. Nến phá vỡ và EMA (III)", "em", "price", None,
     "Em tự lấy từ dữ liệu nến sau khi anh điền giờ đóng nến phá vỡ và khung mô hình.", "4668.50"),
    ("ema_model", "Giá đóng − EMA25 khung mô hình (R)", "5. Nến phá vỡ và EMA (III)", "em", "ratio", None,
     "Khoảng cách từ giá đóng nến phá vỡ tới EMA25, chia cho khoảng SL. Số dương = EMA25 nằm phía sau theo hướng "
     "lệnh (Long: EMA25 dưới giá; Short: EMA25 trên giá). Số âm = EMA25 nằm phía trước.", "0.35"),
    ("ema_h4", "Giá đóng − EMA25 H4 (R)", "5. Nến phá vỡ và EMA (III)", "em", "ratio", None,
     "Như trên, với EMA25 H4 tại thời điểm nến phá vỡ đóng cửa.", "0.80"),
    ("ema_d1", "Giá đóng − EMA25 D1 (R)", "5. Nến phá vỡ và EMA (III)", "em", "ratio", None,
     "Như trên, với EMA25 D1.", "2.10"),
    ("chk_ema", "✔ Điều kiện EMA theo setup", "5. Nến phá vỡ và EMA (III)", "ct", None,
     '=IF(OR({setup_user}="",{ema_h4}="",{ema_d1}=""),"",IF(IF({setup_user}=1,IF({main_tf}="D1",{ema_d1}>=0,'
     'AND({ema_h4}>=0,{ema_d1}>=0)),IF({setup_user}=2,IF({main_tf}="D1",{ema_d1}>0,{ema_h4}>0),'
     'AND({ema_h4}>0,{ema_d1}>0))),"Đạt","Trượt"))',
     "Setup 1: EMA25 khung xu hướng chính (H4 chính: H4 và D1; D1 chính: D1) không nằm phía trước. Setup 2: nến phá "
     "vỡ đóng cửa vượt EMA25 khung xu hướng chính. Setup 3: đóng cửa vượt EMA25 H4 và EMA25 D1.", "Đạt"),
    ("chk_close", "✔ Nến phá vỡ đóng ngoài biên", "5. Nến phá vỡ và EMA (III)", "ct", None,
     '=IF(OR({bo_close}="",IF({dir}="Buy",{upper},{lower})=""),"",'
     'IF(({bo_close}-IF({dir}="Buy",{upper},{lower}))*IF({dir}="Buy",1,-1)>0,"Đạt","Trượt"))',
     "Phần IV: chỉ vào lệnh khi nến khung mô hình đã đóng cửa ngoài biên mô hình, đúng hướng lệnh.", "Đạt"),

    # ---- 6. Setup 3 ----
    ("s3_press", "Setup 3: 2 đáy cao dần (Long) / 2 đỉnh thấp dần (Short)", "6. Riêng Setup 3", "anh", YN, None,
     "Setup 3 điều kiện 3: với Long, trong 2 đáy gần nhất của vùng tích lũy, đáy sau cao hơn đáy trước; với Short, "
     "đỉnh sau thấp hơn đỉnh trước. Lệnh Setup 1, 2 thì bỏ trống.", ""),
    ("chk_s3", "✔ Áp lực theo hướng lệnh (Setup 3)", "6. Riêng Setup 3", "ct", None,
     '=IF({setup_user}="","",IF({setup_user}<>3,"Không áp dụng",IF({s3_press}="","",'
     'IF({s3_press}="Có","Đạt","Trượt"))))', "", "Không áp dụng"),

    # ---- 7. Diem cong ----
    ("sr_flip", "Chạm đỉnh/đáy cũ vừa bị phá (đổi vai)", "7. Điểm cộng (I.8, III)", "anh", YN, None,
     "I.8 loại 1. Trong vùng tích lũy có nến chạm vùng này (trên H4/D1).", "Không"),
    ("sr_zone", "Chạm vùng tích lũy dày đặc / hợp lưu ≥ 3 điểm", "7. Điểm cộng (I.8, III)", "anh", YN, None,
     "I.8 loại 2. Vùng tích lũy dày đặc trước đó, hoặc nơi kẻ được đường ngang qua ít nhất 3 điểm chạm.", "Có"),
    ("sr_ema_h4", "Chạm EMA25 H4", "7. Điểm cộng (I.8, III)", "anh", YN, None, "I.8 loại 3.", "Không"),
    ("sr_ema_d1", "Chạm EMA25 D1", "7. Điểm cộng (I.8, III)", "anh", YN, None, "I.8 loại 3.", "Không"),
    ("rsi_div", "Phân kỳ RSI (Setup 2)", "7. Điểm cộng (I.8, III)", "anh", YN, None,
     "Setup 2: có phân kỳ RSI tại các đỉnh/đáy của mô hình: +1. Setup 1, 3 thì bỏ trống.", ""),
    ("sr_count", "Số vùng hỗ trợ/kháng cự chạm", "7. Điểm cộng (I.8, III)", "ct", "int",
     '=IF(COUNTA({sr_flip},{sr_zone},{sr_ema_h4},{sr_ema_d1})=0,"",'
     '({sr_flip}="Có")+({sr_zone}="Có")+({sr_ema_h4}="Có")+({sr_ema_d1}="Có"))', "", "1"),
    ("bonus", "Tổng điểm cộng", "7. Điểm cộng (I.8, III)", "ct", "int",
     '=IF(OR({setup_user}="",{sr_count}=""),"",MIN({sr_count},2)'
     '+IF({setup_user}=1,IF(AND({wave}<>"",{wave}<=2),1,0),0)+IF({setup_user}=2,IF({rsi_div}="Có",1,0),0))',
     "Setup 1: nhịp hồi 1–2 +1; chạm hỗ trợ/kháng cự +1, từ 2 vùng chồng nhau +2. Setup 2: phân kỳ RSI +1; "
     "hỗ trợ/kháng cự +1 (hợp lưu +2). Setup 3: hỗ trợ/kháng cự +1 (hợp lưu +2).", "2"),
    ("chk_bonus", "✔ Điểm cộng ≥ 1", "7. Điểm cộng (I.8, III)", "ct", None,
     '=IF({bonus}="","",IF({bonus}>=1,"Đạt","Trượt"))', "", "Đạt"),

    # ---- 8. Vao lenh ----
    ("entry_type", "Cách vào thực tế", "8. Vào lệnh (Phần IV)", "anh", ["Breakout", "Retest"], None,
     "Breakout = vào ngay tại giá đóng nến phá vỡ. Retest = đặt lệnh chờ tại biên mô hình.", "Breakout"),
    ("sl_ok", "SL đặt ngoài đỉnh/đáy gần nhất trong mô hình", "8. Vào lệnh (Phần IV)", "anh", YN, None,
     "Phần IV: SL đặt ngoài đỉnh/đáy gần nhất bên trong mô hình trước khi phá vỡ, cộng thêm spread.", "Có"),
    ("dist_ratio", "Khoảng cách tới biên / khoảng cách tới SL", "8. Vào lệnh (Phần IV)", "ct", "ratio",
     '=IF(OR({bo_close}="",IF({dir}="Buy",{upper},{lower})=""),"",IF({bo_close}={sl},"",'
     'ABS({bo_close}-IF({dir}="Buy",{upper},{lower}))/ABS({bo_close}-{sl})))',
     "Phần IV: so khoảng cách từ giá đóng nến phá vỡ tới biên với khoảng cách từ giá đóng tới SL.", "0.20"),
    ("entry_rule", "Cách vào theo rule", "8. Vào lệnh (Phần IV)", "ct", None,
     '=IF({dist_ratio}="","",IF({dist_ratio}<=1/3,"Breakout","Retest"))',
     "≤ 1/3 → Breakout Entry; > 1/3 → Retest Entry.", "Breakout"),
    ("chk_entry", "✔ Vào đúng cách", "8. Vào lệnh (Phần IV)", "ct", None,
     '=IF(OR({entry_rule}="",{entry_type}=""),"",IF({entry_rule}={entry_type},"Đạt","Trượt"))', "", "Đạt"),
    ("wait_bars", "Số nến chờ khớp (Retest)", "8. Vào lệnh (Phần IV)", "ct", "ratio",
     '=IF(OR({entry_type}<>"Retest",{bo_time}="",{model_tf}=""),"",'
     '({open_vn}-{bo_time})*24/IF({model_tf}="H1",1,4))',
     "Tính từ lúc nến phá vỡ đóng đến lúc khớp lệnh, đơn vị là nến của khung mô hình.", ""),
    ("chk_retest", "✔ Retest khớp trong 5 nến", "8. Vào lệnh (Phần IV)", "ct", None,
     '=IF({entry_type}="","",IF({entry_type}<>"Retest","Không áp dụng",IF({wait_bars}="","",'
     'IF({wait_bars}<=5,"Đạt","Trượt"))))',
     "Phần IV: lệnh chờ có hiệu lực trong 5 nến khung mô hình (H1: 5 tiếng, H4: 20 tiếng).", "Không áp dụng"),
    ("chk_sl", "✔ Đặt SL đúng chỗ", "8. Vào lệnh (Phần IV)", "ct", None,
     '=IF({sl_ok}="","",IF({sl_ok}="Có","Đạt","Trượt"))', "", "Đạt"),
]

# Cac cot ✔ dung de tong hop (ten ngan hien trong cot "Tiêu chí trượt")
CHECKS = [("chk_setup", "chọn setup"), ("chk_len", "độ dài tích lũy"), ("chk_touch", "điểm chạm"),
          ("chk_squeeze", "kẹp 5 nến"), ("chk_obst", "vật cản D1"), ("chk_ema", "EMA"),
          ("chk_close", "đóng ngoài biên"), ("chk_s3", "áp lực Setup 3"), ("chk_bonus", "điểm cộng"),
          ("chk_entry", "cách vào"), ("chk_retest", "retest 5 nến"), ("chk_sl", "vị trí SL")]


def _summary_cols():
    ok = "+".join(f'({{{k}}}="Đạt")' for k, _ in CHECKS)
    bad = "+".join(f'({{{k}}}="Trượt")' for k, _ in CHECKS)
    blank = "+".join(f'({{{k}}}="")' for k, _ in CHECKS)
    # khong dung TEXTJOIN: Excel 2016 khong co ham nay
    names = "&".join(f'IF({{{k}}}="Trượt",", {n}","")' for k, n in CHECKS)
    g = "9. Tổng hợp"
    return [
        ("n_ok", "Số tiêu chí đạt", g, "ct", "int", "=" + ok, "", "10"),
        ("n_bad", "Số tiêu chí trượt", g, "ct", "int", "=" + bad, "", "0"),
        ("n_blank", "Số tiêu chí chưa đủ dữ liệu", g, "ct", "int", "=" + blank, "", "0"),
        ("valid", "Hợp lệ theo rule", g, "ct", None,
         '=IF({n_bad}>0,"Không",IF({n_blank}>0,"Chưa đủ dữ liệu","Có"))',
         "Có = đạt mọi điều kiện bắt buộc và có ≥ 1 điểm cộng.", "Có"),
        ("failed", "Tiêu chí trượt", g, "ct", None, f"=MID({names},3,500)", "", ""),
        ("note", "Ghi chú", g, "anh", None, None, "Ghi tự do: điều gì khó đánh giá, nghi ngờ, lý do vào lệnh…", ""),
    ]


COLS = COLS + _summary_cols()
KEYS = [c[0] for c in COLS]
LETTER = {k: get_column_letter(i + 1) for i, k in enumerate(KEYS)}

FILL = {"anh": PatternFill("solid", fgColor="FFF2CC"), "em": PatternFill("solid", fgColor="EDEDED"),
        "ct": PatternFill("solid", fgColor="FFFFFF")}
GROUP_FILL = ["1F4E78", "2E75B6", "548235", "BF8F00", "C55A11", "7030A0", "008080", "833C0B", "375623",
              "404040"]
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def formula(tpl: str, row: int) -> str:
    return tpl.format(**{k: f"{LETTER[k]}{row}" for k in KEYS})


# --------------------------------------------------------------------------- #
# Du lieu
# --------------------------------------------------------------------------- #
def trades():
    d, paths = ev.prepare()
    R, why, idx = ev.sim(paths, bt.V1)
    logins = {a["name"]: a["login"] for a in json.loads((bt.ROOT / "accounts.json").read_text(encoding="utf-8-sig"))}
    srv = pd.to_datetime(d["openedAt"])                               # gio server (khong ghi offset)
    rows, res = [], []
    for j, r in enumerate(d.itertuples()):
        p = paths[j]
        hit_up = np.nonzero(p.best >= 1)[0]
        hit_dn = np.nonzero(p.worst <= -1)[0]
        up, dn = (hit_up[0] if len(hit_up) else None), (hit_dn[0] if len(hit_dn) else None)
        if up is not None and (dn is None or up < dn):
            first = "+1R trước"
        elif dn is not None:
            first = "−1R trước"
        else:
            first = "Chưa chạm cả hai"
        stop = dn if dn is not None else len(p.t) - 1
        s = srv.iloc[j]
        rows.append({
            "id": f"L{j + 1:02d}", "open_vn": r.open_vn.to_pydatetime().replace(microsecond=0),
            "symbol": r.symbol, "dir": "Buy" if r.sign > 0 else "Sell",
            "entry": float(r.openPrice), "sl": float(r.initial_sl), "tp": float(r.initial_tp),
            "risk": round(float(r.risk_px), 5),
            "min_h1": int(s.minute), "min_h4": int((s.hour % 4) * 60 + s.minute),
            "link": f"https://trader.ftmo.com/metrix/{logins[r.source_account]}/trade-chart/{r.source_ticket}",
        })
        res.append({"Mã lệnh": f"L{j + 1:02d}", "Ngày giờ vào (VN)": rows[-1]["open_vn"], "Mã": r.symbol,
                    "Chiều": rows[-1]["dir"], "R thực tế": round(float(r.R), 2), "R theo v1": round(float(R[j]), 2),
                    "Cách thoát theo v1": why[j], "Chạm +1R hay −1R trước": first,
                    "Lên cao nhất trước khi chạm −1R (R)": round(float(p.best[:stop + 1].max()), 2)})
    return rows, res


# --------------------------------------------------------------------------- #
# Tao file
# --------------------------------------------------------------------------- #
def number_format(kind):
    if not isinstance(kind, str):
        return "General"
    return {"datetime": "dd/mm/yyyy hh:mm", "price": "0.00###", "int": "0", "ratio": "0.00"}.get(kind, "General")


def build(rows, res):
    wb = Workbook()
    ws = wb.active
    ws.title = "Lệnh"
    base = Font(name=FONT, size=10)
    # dong 1: nhom, dong 2: ten cot
    groups = []
    for i, c in enumerate(COLS):
        if not groups or groups[-1][0] != c[2]:
            groups.append([c[2], i + 1, i + 1])
        else:
            groups[-1][2] = i + 1
    for gi, (name, a, b) in enumerate(groups):
        ws.merge_cells(start_row=1, start_column=a, end_row=1, end_column=b)
        cell = ws.cell(1, a, name)
        cell.font = Font(name=FONT, size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=GROUP_FILL[gi % len(GROUP_FILL)])
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for i, (key, head, _, who, kind, tpl, rule, ex) in enumerate(COLS, start=1):
        cell = ws.cell(2, i, head)
        cell.font = Font(name=FONT, size=10, bold=True)
        cell.fill = FILL[who]
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = BORDER
        if rule:
            cell.comment = Comment(rule, "quy tắc v1", width=420, height=160)
        width = 13 if key not in ("open_vn", "bo_time", "pattern", "failed", "note", "link") else 18
        ws.column_dimensions[get_column_letter(i)].width = 30 if key in ("failed", "note") else width
    ws.row_dimensions[2].height = 66
    ws.row_dimensions[1].height = 20

    for n, tr in enumerate(rows):
        row = FIRST + n
        for i, (key, _, _, who, kind, tpl, _, _) in enumerate(COLS, start=1):
            cell = ws.cell(row, i)
            if tpl:
                cell.value = formula(tpl, row)
            elif key in tr:
                cell.value = tr[key]
            cell.font = base
            cell.fill = FILL[who]
            cell.border = BORDER
            cell.number_format = number_format(kind)
            if key == "link":
                cell.value = "Mở"
                cell.hyperlink = tr["link"]
                cell.font = Font(name=FONT, size=10, color="0563C1", underline="single")
            if isinstance(kind, list) or key.startswith("chk_") or key in ("valid", "main_tf", "main_dir",
                                                                          "setup_rule", "entry_rule"):
                cell.alignment = Alignment(horizontal="center")
    last = FIRST + len(rows) - 1

    # danh sach chon
    for i, (key, _, _, who, kind, *_rest) in enumerate(COLS, start=1):
        if who != "anh" or kind is None:
            continue
        rng = f"{get_column_letter(i)}{FIRST}:{get_column_letter(i)}{last}"
        if isinstance(kind, list):
            dv = DataValidation(type="list", formula1='"' + ",".join(str(x) for x in kind) + '"', allow_blank=True,
                                showErrorMessage=True, error="Chọn một giá trị trong danh sách.")
        elif kind == "int":
            dv = DataValidation(type="whole", operator="between", formula1="0", formula2="1000", allow_blank=True,
                                showErrorMessage=True, error="Nhập số nguyên.")
        elif kind in ("price", "ratio"):
            dv = DataValidation(type="decimal", operator="between", formula1="-1000000", formula2="10000000",
                                allow_blank=True, showErrorMessage=True, error="Nhập một số.")
        elif kind == "datetime":
            dv = DataValidation(type="date", operator="greaterThan", formula1="45000", allow_blank=True,
                                showErrorMessage=True, error="Nhập ngày giờ, ví dụ 14/05/2026 11:00.")
        else:
            continue
        ws.add_data_validation(dv)
        dv.add(rng)

    ws.freeze_panes = f"{LETTER['symbol']}{FIRST}"            # co dinh Ma lenh + ngay gio va 2 dong tieu de
    ws.auto_filter.ref = f"A2:{get_column_letter(len(COLS))}{last}"

    guide(wb)
    result(wb, res)
    wb.move_sheet("Hướng dẫn", offset=-1)
    wb.active = wb.sheetnames.index("Lệnh")
    wb.properties.creator = ""
    wb.properties.lastModifiedBy = ""
    return wb


def guide(wb):
    g = wb.create_sheet("Hướng dẫn")
    bold, base = Font(name=FONT, size=10, bold=True), Font(name=FONT, size=10)
    lines = [
        ("Bảng chấm tiêu chí vào lệnh – bộ quy tắc v1 (Phần I–IV)", True),
        ("Mỗi lệnh 1 dòng ở sheet \"Lệnh\". Chỉ gồm lệnh XAUUSD, BTCUSD, USDJPY từ 01/05/2026, có SL.", False),
        ("Màu ô:  VÀNG = anh điền (nhìn biểu đồ)  ·  XÁM = em điền từ dữ liệu  ·  TRẮNG = công thức tự chấm, "
         "đừng sửa.", False),
        ("Rê chuột vào tên cột (ô có tam giác đỏ) để xem câu chữ quy tắc tương ứng.", False),
        ("Điền khi nhìn biểu đồ TẠI THỜI ĐIỂM VÀO LỆNH (ví dụ chế độ replay trên TradingView), đừng nhìn phần sau. "
         "Sheet \"Kết quả\" đang ẩn: đừng mở cho tới khi điền xong.", False),
        ("Sau khi anh điền \"Khung mô hình\" và \"Giờ đóng nến phá vỡ\", em sẽ tự điền giá đóng nến phá vỡ và các cột "
         "EMA25 (cần tải thêm nến H1/H4/D1, anh lấy token 1 lần).", False),
        ("Ô nào không biết hoặc không chắc thì để trống và ghi vào cột \"Ghi chú\". Đừng đoán.", False),
        ("Nên điền thử 5 lệnh đầu rồi báo em, để sửa những cột khó quan sát trước khi điền hết.", False),
    ]
    r = 1
    for text, b in lines:
        g.cell(r, 1, text).font = Font(name=FONT, size=12 if r == 1 else 10, bold=b or r == 1)
        r += 1
    r += 1
    heads = ["Cột", "Tên cột", "Nhóm", "Ai điền", "Giá trị", "Quy tắc / cách điền", "Ví dụ"]
    for i, h in enumerate(heads, start=1):
        c = g.cell(r, i, h)
        c.font = bold
        c.fill = PatternFill("solid", fgColor="D9E1F2")
        c.border = BORDER
    who_name = {"anh": "Anh", "em": "Em", "ct": "Công thức"}
    for key, head, grp, who, kind, tpl, rule, ex in COLS:
        r += 1
        vals = ", ".join(str(x) for x in kind) if isinstance(kind, list) else \
            {"int": "số nguyên", "price": "giá", "ratio": "số thập phân", "datetime": "ngày giờ"}.get(kind, "")
        if key.startswith("chk_"):
            vals = "Đạt / Trượt / Không áp dụng / trống"
        row = [LETTER[key], head, grp, who_name[who], vals, rule, ex]
        for i, v in enumerate(row, start=1):
            c = g.cell(r, i, v)
            c.font = base
            c.border = BORDER
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if i == 4:
                c.fill = FILL[who]
    for col, w in zip("ABCDEFG", (6, 30, 24, 11, 22, 80, 18)):
        g.column_dimensions[col].width = w


def result(wb, res):
    s = wb.create_sheet("Kết quả")
    df = pd.DataFrame(res)
    for i, h in enumerate(df.columns, start=1):
        c = s.cell(1, i, h)
        c.font = Font(name=FONT, size=10, bold=True)
        c.fill = PatternFill("solid", fgColor="D9E1F2")
        c.alignment = Alignment(wrap_text=True, vertical="center")
        c.border = BORDER
        s.column_dimensions[get_column_letter(i)].width = 16
    for r, rec in enumerate(df.itertuples(index=False), start=2):
        for i, v in enumerate(rec, start=1):
            c = s.cell(r, i, v)
            c.font = Font(name=FONT, size=10)
            c.border = BORDER
            if i == 2:
                c.number_format = "dd/mm/yyyy hh:mm"
            elif isinstance(v, float):
                c.number_format = "0.00"
    s.row_dimensions[1].height = 45
    s.cell(len(df) + 3, 1, "R theo v1: mô phỏng bộ quy tắc quản lý lệnh v1 trên nến M1, dùng làm thước đo chất lượng "
                           "điểm vào (không lẫn cách quản lý tay).").font = Font(name=FONT, size=9, italic=True)
    s.sheet_state = "hidden"


def main():
    if OUT.exists() and "--force" not in sys.argv:
        sys.exit(f"[!] {OUT.name} đã có (có thể chứa dữ liệu anh đã điền). Dùng --force nếu thật sự muốn tạo lại.")
    rows, res = trades()
    wb = build(rows, res)
    wb.save(OUT)
    print(f"Đã tạo {OUT} ({len(rows)} lệnh, {len(COLS)} cột)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
