"""Tạo 2 ảnh gọn để gửi chú, từ các ảnh chụp trong anh_goc\\ (ảnh gốc giữ nguyên):
  1_cung_cau_1_gemini_dung_deepseek_sai.jpg : ảnh 9 (cửa sổ in 2 file kết quả câu 1) + chú thích + khung màu.
  2_ket_qua_3_cau_thu_va_chi_phi.jpg         : ghép các đoạn CẮT NGUYÊN từ ảnh chụp cửa sổ PowerShell 12:35 (ảnh 5, 6, 7),
                                               mỗi đoạn ghi rõ lấy từ dòng nào; không sửa chữ nào trong ảnh.
Chạy: python -X utf8 tao_anh_gui_chu.py"""
import os

from PIL import Image, ImageDraw, ImageFont

B = os.path.dirname(os.path.abspath(__file__))
GOC, RA = os.path.join(B, "anh_goc"), os.path.join(B, "gui_chu")
os.makedirs(RA, exist_ok=True)
F = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 22)
FB = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 22)
FN = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 16)
DO, XANH = (230, 30, 30), (0, 190, 70)


def dai_chu_thich(im, cau):
    """Nối dải trắng phía trên ảnh; cau = [(chữ, đậm?)], tự xuống dòng."""
    d0 = ImageDraw.Draw(im)
    dong = []
    for chu, dam in cau:
        f, cur = (FB if dam else F), ""
        for t in chu.split(" "):
            thu = (cur + " " + t).strip()
            if d0.textlength(thu, font=FB) > im.width - 24:
                dong.append((cur, f))
                cur = t
            else:
                cur = thu
        dong.append((cur, f))
    cao = 16 + 30 * len(dong)
    moi = Image.new("RGB", (im.width, im.height + cao), (255, 255, 255))
    moi.paste(im, (0, cao))
    d = ImageDraw.Draw(moi)
    for i, (s, f) in enumerate(dong):
        d.text((12, 8 + 30 * i), s, fill=(0, 0, 0), font=f)
    return moi, cao


# ---------- Ảnh 1: cùng câu 1, Gemini vs DeepSeek ----------
im = Image.open(os.path.join(GOC, "9_so_sanh_cau_1_gemini_va_deepseek.jpg")).convert("RGB")
moi, cao = dai_chu_thich(im, [
    ("Cùng câu 1, cùng code gốc two-stage (ảnh chụp cửa sổ in thẳng 2 file kết quả).", True),
    ("XANH - Gemini: ở bước Action trả đúng lệnh FlightSearch[...] → chạy đủ 15 bước, có plan.", False),
    ("ĐỎ - DeepSeek: thứ code gốc đọc được ở bước Action lại là câu 'Thought 1: …' → invalidAction; "
     "sai 3 lần thì code gốc dừng → không có plan.", False)])
d = ImageDraw.Draw(moi)
y = lambda k: cao + 44 + 18.47 * k                     # dòng thứ k của cửa sổ (dòng 0 = tiêu đề)
for a, b, mau in [(6, 7, XANH), (20, 20, XANH), (25, 26, DO), (28, 29, DO), (31, 32, DO), (34, 35, DO), (36, 36, DO)]:
    d.rectangle([4, y(a) - 9, 1503, y(b) + 8], outline=mau, width=2)
moi.save(os.path.join(RA, "1_cung_cau_1_gemini_dung_deepseek_sai.jpg"), quality=92)
print("xong ảnh 1", moi.size)

# ---------- Ảnh 2: ghép đoạn cắt từ cửa sổ 12:35 ----------
# Ảnh 1-7 trong anh_goc: dòng r của vùng đang xem nằm ở y = 48 + 20r. (tên ảnh, dòng đầu của vùng xem, dòng từ, dòng đến)
DOAN = [("5_dong_112-141_bao_cao_24_loi_goi_khong_rong_khong_plan.jpg", 112, 133, 141),
        ("6_dong_140-169_bao_cao_tung_cau.jpg", 140, 142, 142),
        ("6_dong_140-169_bao_cao_tung_cau.jpg", 140, 156, 156),
        ("7_dong_161-190_ket_luan.jpg", 161, 169, 169),
        ("7_dong_161-190_ket_luan.jpg", 161, 182, 185)]
manh = []
for ten, top, a, b in DOAN:
    g = Image.open(os.path.join(GOC, ten)).convert("RGB")
    manh.append((g.crop((0, 48 + 20 * (a - top) - 11, 1095, 48 + 20 * (b - top) + 10)), f"dòng {a}-{b}" if a != b else f"dòng {a}"))
nhan = 22
rong = 1095
cao_ghep = sum(m.height + nhan for m, _ in manh)
ghep = Image.new("RGB", (rong, cao_ghep), (255, 255, 255))
dg = ImageDraw.Draw(ghep)
y0 = 0
for m, ghi in manh:
    dg.text((6, y0 + 3), f"cắt nguyên từ ảnh chụp cửa sổ PowerShell 12:35, {ghi}:", fill=(110, 110, 110), font=FN)
    ghep.paste(m, (0, y0 + nhan))
    y0 += m.height + nhan
moi, cao = dai_chu_thich(ghep, [
    ("Kết quả chạy thử 3 câu (1, 81, 161 = 3, 5, 7 ngày) lúc 12:35:", True),
    ("24/24 lời gọi thành công, không câu nào rỗng, mỗi lời gọi suy nghĩ ~3.457 token; "
     "nhưng cả 3 câu dừng vì sai lệnh 3 lần → 0/3 câu có plan.", False),
    ("Chạy cả 180 câu kiểu này ước ~4,5 USD mà vẫn không ra plan.", False)])
d = ImageDraw.Draw(moi)
# khung đỏ: dòng "có plan: 0" (dòng cuối đoạn 1), 3 dòng trạng thái từng câu, dòng KẾT LUẬN
y_doan = [cao]
for m, _ in manh:
    y_doan.append(y_doan[-1] + m.height + nhan)
def khung_dong(i_doan, a, b, mau, a0):
    yy = y_doan[i_doan] + nhan + 20 * (a - a0)
    d.rectangle([2, yy, rong - 3, yy + 20 * (b - a + 1) + 1], outline=mau, width=3)
khung_dong(0, 141, 141, DO, 133)
khung_dong(1, 142, 142, DO, 142)
khung_dong(2, 156, 156, DO, 156)
khung_dong(3, 169, 169, DO, 169)
khung_dong(4, 185, 185, DO, 182)
khung_dong(4, 182, 183, (240, 200, 0), 182)
moi.save(os.path.join(RA, "2_ket_qua_3_cau_thu_va_chi_phi.jpg"), quality=92)
print("xong ảnh 2", moi.size)
