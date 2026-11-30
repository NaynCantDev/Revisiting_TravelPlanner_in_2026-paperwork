"""CHỈ ĐỌC log proxy của lượt chạy thử 30/11 12:35 (ket_qua_deepseek\\proxy_thu_validation.jsonl) và in bảng từng lời gọi.
In chữ KHÔNG DẤU để cửa sổ console mở mới hiện đúng (font mặc định của console thiếu một số ký tự tiếng Việt).
Log không chứa nội dung câu trả lời (proxy không ghi nội dung), chỉ có độ dài: ky_tu_goc = độ dài câu trả lời DeepSeek gửi về,
ky_tu_tra = độ dài phần đưa cho code gốc sau khi cắt ở '\\n' đầu tiên (như stop '\\n' của code gốc)."""
import json
import sys

sys.stdout.reconfigure(encoding="utf-8")
LOG = r"D:\TravelPlanner_retry\ket_qua_deepseek\proxy_thu_validation.jsonl"
rows = [json.loads(l) for l in open(LOG, encoding="utf-8")]
print(f"BANG CHUNG - log proxy luot chay thu 30/11 12:35 (chi doc): {LOG}")
print("ky tu goc = do dai cau tra loi DeepSeek gui ve | ky tu giu = phan code goc nhan (cat o '\\n' dau tien, nhu stop '\\n')")
print(f"{'#':>2} {'gio':8} {'HTTP':>4} {'nha c.cap':9} {'prompt':>6} {'cache':>5} {'compl.':>6} {'suy nghi':>8} "
      f"{'ky tu goc':>9} {'ky tu giu':>9} {'cat stop':>8} {'finish':>6} {'tien USD':>8}")
for i, r in enumerate(rows, 1):
    u = r.get("usage") or {}
    print(f"{i:>2} {r['t'][11:]:8} {r.get('http'):>4} {str(r.get('provider')):9} {u.get('prompt_tokens', 0):>6} "
          f"{(u.get('prompt_tokens_details') or {}).get('cached_tokens', 0):>5} {u.get('completion_tokens', 0):>6} "
          f"{(u.get('completion_tokens_details') or {}).get('reasoning_tokens', 0):>8} {r.get('ky_tu_goc', 0):>9,} "
          f"{r.get('ky_tu_tra', 0):>9} {str(r.get('cat_stop')):>8} {str(r.get('finish_reason_goc')):>6} {r.get('cost', 0):>8.5f}")
g = [r.get("ky_tu_goc", 0) for r in rows]
t = [r.get("ky_tu_tra", 0) for r in rows]
rs = [((r.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens", 0) for r in rows]
print(f"TONG {len(rows)} loi goi: HTTP 200 = {sum(r.get('http') == 200 for r in rows)} | cau tra loi goc dai {min(g):,}-{max(g):,} ky tu, "
      f"code goc chi nhan {min(t)}-{max(t)} ky tu (dong dau) | cat o stop: {sum(bool(r.get('cat_stop')) for r in rows)}/{len(rows)}")
print(f"     suy nghi {min(rs):,}-{max(rs):,} token/loi goi (TB {sum(rs) / len(rs):,.0f}) | tien {sum(r.get('cost', 0) for r in rows):.4f} USD")
