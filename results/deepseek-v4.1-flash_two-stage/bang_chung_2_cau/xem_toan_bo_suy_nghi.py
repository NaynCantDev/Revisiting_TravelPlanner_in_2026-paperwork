"""In TOÀN BỘ phần suy nghĩ (reasoning) của DeepSeek cho một lời gọi, nguyên văn từ log ghi nguyên văn, để chụp làm bằng chứng.
Mặc định: kiểu B, lời gọi gen-1796024221-XHthcxDgQIAKn5t2ZaCc (câu 1, prompt kết thúc 'Thought 1:') - cùng lời gọi đã bịa chuyến bay.
Chỉ đọc log; gọi 1 lần API /generation của OpenRouter (miễn phí, chỉ trả số liệu) để đối chiếu số token suy nghĩ do OpenRouter ghi.
Chữ của DeepSeek in nguyên văn; chỉ xuống dòng cho vừa cửa sổ (không thêm, không bớt chữ). Nhãn in không dấu cho cửa sổ console mới.
Chạy: python -X utf8 xem_toan_bo_suy_nghi.py [gen-id]"""
import json
import sys
import textwrap

import requests
from dotenv import dotenv_values

sys.stdout.reconfigure(encoding="utf-8")
W = 134
GID = sys.argv[1] if len(sys.argv) > 1 else "gen-1796024221-XHthcxDgQIAKn5t2ZaCc"
G = r"D:\TravelPlanner_retry\ket_qua_deepseek\bang_chung_2_cau"
r = so_dong = tep = None
for kieu in ("A_dung_script_gemini", "B_dieu_kien_nhu_9router"):
    p = rf"{G}\{kieu}\ghi_nguyen_van.jsonl"
    for i, line in enumerate(open(p, encoding="utf-8"), 1):
        if GID in line:
            r, so_dong, tep = json.loads(line), i, p
            break
    if r:
        break
tv = r["tra_ve"]
msg = tv["choices"][0]["message"]
rs, nd = msg.get("reasoning") or "", msg.get("content") or ""
u = tv.get("usage") or {}
pr = r["yeu_cau"]["messages"][-1]["content"].rstrip().split("\n")
print(f"FILE {tep} | DONG {so_dong} | {r['t']} | {GID} | {tv.get('provider')}")
print(f"Cau hoi: {pr[-2][:115]}")
print(f"Prompt ket thuc bang: '{pr[-1]}'   | finish_reason: {tv['choices'][0].get('finish_reason')}")
print(f"usage trong log: completion {u.get('completion_tokens')} token, trong do suy nghi {(u.get('completion_tokens_details') or {}).get('reasoning_tokens')} token")
try:
    k = (dotenv_values(r"D:\claudecodetravel\.env").get("CHU_DEEPSEEK_API_KEY") or "").strip()
    gd = requests.get("https://openrouter.ai/api/v1/generation", params={"id": GID}, headers={"Authorization": "Bearer " + k},
                      timeout=30).json().get("data") or {}
    print(f"OpenRouter /generation xac nhan doc lap: provider {gd.get('provider_name')}, native_tokens_reasoning {gd.get('native_tokens_reasoning')}, "
          f"native_tokens_completion {gd.get('native_tokens_completion')}, {gd.get('created_at')}")
except Exception as e:
    print(f"(khong goi duoc OpenRouter /generation: {type(e).__name__})")
print("=" * W)
print(f"TOAN BO SUY NGHI CUA DEEPSEEK (truong reasoning), NGUYEN VAN, {len(rs):,} ky tu:")
print("=" * W)
for doan in rs.split("\n"):
    print("\n".join(textwrap.wrap(doan, W)) if doan.strip() else "")
print("=" * W)
print(f"HET PHAN SUY NGHI. Sau do la cau tra loi (truong content, {len(nd):,} ky tu, {nd.count(chr(10)) + 1} dong) - 4 dong dau:")
print("=" * W)
for d in nd.split("\n")[:4]:
    print("\n".join(textwrap.wrap(d, W)))
