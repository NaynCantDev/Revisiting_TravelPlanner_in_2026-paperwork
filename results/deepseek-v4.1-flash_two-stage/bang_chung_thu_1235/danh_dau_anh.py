"""Tạo bản ĐÁNH DẤU cho các ảnh trong anh_goc\\ (ảnh gốc giữ nguyên, không sửa): thêm dải chú thích phía TRÊN ảnh
(nối thêm, không che nội dung) và khung màu quanh các dòng quan trọng. Đỏ = vấn đề, vàng = phản hồi của code gốc / số liệu,
xanh = điều đã sửa được. Chạy: python -X utf8 danh_dau_anh.py"""
import os

from PIL import Image, ImageDraw, ImageFont

B = os.path.dirname(os.path.abspath(__file__))
GOC, RA = os.path.join(B, "anh_goc"), os.path.join(B, "anh_danh_dau")
os.makedirs(RA, exist_ok=True)
F = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 19)
FB = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 19)
DO, VANG, XANH = (230, 30, 30), (240, 200, 0), (0, 170, 60)

# Ảnh 1-7 chụp cửa sổ PowerShell 12:35, mỗi ảnh 30 dòng của bộ đệm, bắt đầu ở dòng `top`; dòng thứ r ở y = 48 + 20r.
ANH = [
    ("1_dong_000-029_lenh_chay_va_proxy.jpg", 0,
     "Ảnh 1/8 - Cửa sổ PowerShell anh chạy lúc 12:35 (dòng 0-29). Lệnh: chay_deepseek.ps1 -Buoc thu. Proxy: DeepSeek V4.1 Flash "
     "qua OpenRouter, nhà cung cấp Fireworks, suy nghĩ medium; stop KHÔNG gửi lên nữa, chỉ cắt ở máy (bản đã sửa lỗi 12:07). "
     "'đã xong 177, còn 3' là do bước thu đánh dấu bỏ qua 177 câu để chỉ chạy 3 câu thử 1, 81, 161.",
     [(3, 3, VANG), (6, 8, VANG), (9, 9, XANH), (20, 20, VANG)]),
    ("2_dong_028-057_action_nhan_duoc_la_cau_thought.jpg", 28,
     "Ảnh 2/8 - dòng 28-57. ĐỎ: khi code gốc hỏi 'Action 1:', thứ nó nhận được (dòng đầu câu trả lời) lại là một câu "
     "'Thought 1: ...' vì DeepSeek viết lại cả chuỗi từ Thought 1. VÀNG: code gốc trả 'Invalid Action'.",
     [(47, 48, DO), (49, 49, VANG), (53, 54, DO), (55, 55, VANG)]),
    ("3_dong_056-085_tiep_tuc_invalid_action.jpg", 56,
     "Ảnh 3/8 - dòng 56-85. ĐỎ: các Action tiếp theo vẫn là câu 'Thought ...'. VÀNG: lại 'Invalid Action'. "
     "(3 câu chạy song song nên các dòng của 3 câu xen nhau.)",
     [(63, 64, DO), (65, 65, VANG), (69, 70, DO), (71, 71, VANG), (75, 76, DO), (77, 77, VANG)]),
    ("4_dong_084-113_lap_nhan_va_dung_sau_3_lan_sai.jpg", 84,
     "Ảnh 4/8 - dòng 84-113. ĐỎ: 'Action 2: Action 2: CitySearch[New York]' (DeepSeek lặp nhãn nên regex của code gốc không "
     "nhận), 'Corrected interleaved collection sequence:'. VÀNG: code gốc dừng câu sau 3 lần sai (invalidAction early stop).",
     [(88, 89, DO), (94, 94, DO), (99, 99, DO), (106, 107, DO), (108, 108, VANG), (109, 109, VANG)]),
    ("5_dong_112-141_bao_cao_24_loi_goi_khong_rong_khong_plan.jpg", 112,
     "Ảnh 5/8 - dòng 112-141. XANH: 24/24 lời gọi HTTP 200 từ Fireworks, RỖNG 0/24 (lỗi trả lời rỗng lúc 12:07 đã hết); "
     "cả 24 câu trả lời đều bị cắt ở '\\n'. VÀNG: mỗi lời gọi suy nghĩ ~3.457 token; tiền. ĐỎ: 3 câu xong nhưng có plan: 0.",
     [(116, 116, VANG), (129, 129, VANG), (135, 137, XANH), (138, 140, VANG), (141, 141, DO)]),
    ("6_dong_140-169_bao_cao_tung_cau.jpg", 140,
     "Ảnh 6/8 - dòng 140-169: báo cáo từng câu. ĐỎ: câu 1 (easy, 3 ngày) và câu 81 (medium, 5 ngày) đều dừng ở "
     "'invalidAction early stop due to 3 max retries.', plan 0 ký tự.",
     [(141, 142, DO), (156, 156, DO)]),
    ("7_dong_161-190_ket_luan.jpg", 161,
     "Ảnh 7/8 - dòng 161-190. ĐỎ: câu 161 (hard, 7 ngày) cũng không có plan; KẾT LUẬN: CẦN XEM. "
     "VÀNG: ước tính nếu chạy cả 180 câu kiểu này ~4,51 USD (gần hết hạn mức key) mà vẫn 0 plan.",
     [(169, 169, DO), (176, 176, DO), (182, 183, VANG), (185, 185, DO)]),
]


def dai_chu_thich(im, chu):
    """Nối một dải trắng phía trên ảnh và viết chú thích (tự xuống dòng)."""
    w = im.width - 20
    tu, dong, cur = chu.split(" "), [], ""
    d0 = ImageDraw.Draw(im)
    for t in tu:
        thu = (cur + " " + t).strip()
        if d0.textlength(thu, font=FB) > w:          # đo bằng chữ đậm (rộng hơn) để không bị tràn
            dong.append(cur)
            cur = t
        else:
            cur = thu
    dong.append(cur)
    cao = 14 + 26 * len(dong)
    moi = Image.new("RGB", (im.width, im.height + cao), (255, 255, 255))
    moi.paste(im, (0, cao))
    d = ImageDraw.Draw(moi)
    for i, s in enumerate(dong):
        d.text((10, 7 + 26 * i), s, fill=(0, 0, 0), font=FB if i == 0 else F)
    return moi, cao


for ten, top, chu, khung in ANH:
    im = Image.open(os.path.join(GOC, ten)).convert("RGB")
    moi, cao = dai_chu_thich(im, chu)
    d = ImageDraw.Draw(moi)
    for a, b, mau in khung:
        y0 = cao + 48 + 20 * (a - top) - 12
        y1 = cao + 48 + 20 * (b - top) + 11
        d.rectangle([3, y0, 1093, y1], outline=mau, width=3)
    moi.save(os.path.join(RA, ten), quality=92)
    print("xong", ten, moi.size)

# Ảnh 8: bảng log proxy. Mỗi ký tự rộng W px, dòng dữ liệu thứ i ở y = Y1 + H*(i-1).
ten = "8_bang_log_proxy_cau_tra_loi_goc_nhieu_dong.jpg"
im = Image.open(os.path.join(GOC, ten)).convert("RGB")
chu = ("Ảnh 8/8 - Bảng đọc từ log proxy (chỉ đọc) của 24 lời gọi lượt thử 12:35. ĐỎ: câu trả lời DeepSeek gửi về dài "
       "3.369-8.386 ký tự (cả chuỗi nhiều dòng), nhưng code gốc (stop '\\n') chỉ nhận dòng đầu: 30-171 ký tự. "
       "VÀNG: suy nghĩ 2.227-7.358 token mỗi lời gọi. Log không ghi nội dung, chỉ ghi độ dài.")
moi, cao = dai_chu_thich(im, chu)
d = ImageDraw.Draw(moi)
W, X0, Y1, H = 11.8, 10, 104, (554 - 104) / 23


def cot(c0, c1, mau):
    d.rectangle([X0 + W * c0 - 4, cao + Y1 - 30, X0 + W * (c1 + 1) + 4, cao + Y1 + H * 23 + 11], outline=mau, width=3)


cot(47, 54, VANG)     # suy nghĩ
cot(56, 64, DO)       # ký tự gốc
cot(66, 74, DO)       # ký tự giữ
d.rectangle([3, cao + Y1 + H * 24 - 12, moi.width - 8, cao + Y1 + H * 26 + 15], outline=DO, width=3)   # dòng TONG
moi.save(os.path.join(RA, ten), quality=92)
print("xong", ten, moi.size)
