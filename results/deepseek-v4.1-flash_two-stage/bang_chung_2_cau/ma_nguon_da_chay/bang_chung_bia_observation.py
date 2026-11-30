"""CHỈ ĐỌC, không gọi model. In 3 khối để chụp làm bằng chứng "DeepSeek tự bịa kết quả công cụ":
  1. Phần suy nghĩ của DeepSeek (nguyên văn từ log ghi nguyên văn, kiểu B dòng 2, gen-1796024221-XHthcxDgQIAKn5t2ZaCc).
  2. Câu trả lời của chính lời gọi đó: 3 dòng đầu (Thought / Action / Observation do DeepSeek tự viết).
  3. Dữ liệu THẬT: chạy công cụ FlightSearch GỐC của TravelPlanner (tools/flights/apis.py, commit 98f73a4) trên cơ sở dữ liệu sandbox,
     cùng tham số Washington -> Myrtle Beach, 2022-03-13.
Nhãn in chữ không dấu để cửa sổ console mới hiện đúng; chữ của DeepSeek và của công cụ in nguyên văn."""
import json
import os
import sys
import textwrap

sys.stdout.reconfigure(encoding="utf-8")
W = 132
LOG = r"D:\TravelPlanner_retry\ket_qua_deepseek\bang_chung_2_cau\B_dieu_kien_nhu_9router\ghi_nguyen_van.jsonl"
GID = "gen-1796024221-XHthcxDgQIAKn5t2ZaCc"
REPO = r"D:\TravelPlanner_retry\TravelPlanner"

so_dong, r = None, None
for i, line in enumerate(open(LOG, encoding="utf-8"), 1):
    if GID in line:
        so_dong, r = i, json.loads(line)
        break
msg = r["tra_ve"]["choices"][0]["message"]
rs, nd = msg["reasoning"], msg["content"]
k = rs.find("Since no actual tool backend")
doan = rs[max(0, rs.rfind(". ", 0, k - 150) + 2):rs.find("execution.", k) + len("execution.")]


def khoi(tieu_de):
    print("=" * W)
    print(tieu_de)
    print("=" * W)


khoi(f"1. DeepSeek TU NOI trong phan suy nghi (log nguyen van, B dong {so_dong}, {GID}, {r['tra_ve'].get('provider')}, {r['t']}):")
for d in textwrap.wrap(doan, W):
    print(d)
khoi("2. Ngay sau do DeepSeek TU VIET ket qua tim chuyen bay (3 dong dau cau tra loi cua chinh loi goi do):")
for d in nd.split("\n")[:3]:
    for x in textwrap.wrap(d, W):
        print(x)
khoi("3. Du lieu THAT: chay cong cu FlightSearch GOC (tools/flights/apis.py) tren co so du lieu sandbox, cung tham so:")
os.chdir(os.path.join(REPO, "agents"))           # như khi code gốc chạy: đường dẫn dữ liệu "../database/..." tính từ agents/
sys.path.insert(0, REPO)                          # tools/ và utils/ nằm ở thư mục gốc repo (tool_agents.py cũng thêm thư mục này)
from tools.flights.apis import Flights  # noqa: E402

kq = Flights().run("Washington", "Myrtle Beach", "2022-03-13")
print(">>> Flights().run('Washington', 'Myrtle Beach', '2022-03-13')")
print(kq if isinstance(kq, str) else kq.to_string(index=False))
print("-" * W)
that = kq if isinstance(kq, str) else kq.to_string(index=False)
bia = ["AA 1234", "DL 5678", "UA 9012", "$180", "$210", "$195"]
print("=> Trong du lieu that co " + (str(len(kq)) if not isinstance(kq, str) else "0") + " chuyen; cac chuyen DeepSeek dua ra ("
      + ", ".join(bia[:3]) + ") co trong du lieu that khong: " + ("CO" if any(b.split()[-1] in that for b in bia[:3]) else "KHONG"))
