"""CHỈ ĐỌC 2 file kết quả của CÙNG câu 1 (validation) chạy bằng CÙNG code gốc two-stage, rồi in cạnh nhau để chụp làm bằng chứng:
  Gemini   : D:\\TravelPlanner_retry\\ket_qua\\two-stage\\validation\\generated_plan_1.json (lượt Gemini 3.8 Flash)
  DeepSeek : D:\\TravelPlanner_retry\\ket_qua_deepseek\\thu\\validation\\generated_plan_1.json (lượt thử 30/11 12:35)
Thought/Action in nguyên văn từ action_logs (code gốc ghi), dòng dài quá thì cắt và ghi "...". In chữ không dấu để cửa sổ
console mới hiện đúng."""
import json
import sys

sys.stdout.reconfigure(encoding="utf-8")
W = 134


def cat(s):
    s = " ".join(str(s).split())
    return s if len(s) <= W else s[:W - 3] + "..."


def doc(p, m):
    d = json.load(open(p, encoding="utf-8"))[-1]
    return d[m + "_two-stage_action_logs"], d[m + "_two-stage_results"]


G = doc(r"D:\TravelPlanner_retry\ket_qua\two-stage\validation\generated_plan_1.json", "travelplanner-via-gpt-4-branch")
D = doc(r"D:\TravelPlanner_retry\ket_qua_deepseek\thu\validation\generated_plan_1.json", "deepseek-v4.1-flash-via-gpt-4-branch")
print("CUNG CAU 1 (validation, easy, 3 ngay, Washington -> Myrtle Beach) - CUNG CODE GOC TWO-STAGE (nhanh GPT-4: stop '\\n', chi doc dong dau)")
print("Code goc doi Action dung khuon TenCongCu[tham so], vd FlightSearch[...]; sai 3 lan thi dung cau, khong lap plan.")
for ten, (al, plan), hien in [("GEMINI 3.8 Flash (ket_qua\\two-stage\\validation\\generated_plan_1.json)", G, 4),
                               ("DEEPSEEK V4.1 Flash (ket_qua_deepseek\\thu\\validation\\generated_plan_1.json, chay thu 30/11 12:35)", D, 4)]:
    print("=" * W)
    print(ten)
    print("=" * W)
    for st in al[:hien]:
        print(cat(st["thought"]))
        print(cat(st["action"]) )
        print(f"   -> {st['state']}")
    if len(al) > hien + 1:
        print(f"   ... buoc {hien + 1}-{len(al) - 1}: " + ", ".join(sorted(set(st['state'] for st in al[hien:-1]))))
        st = al[-1]
        print(cat(st["action"]))
        print(f"   -> {st['state']}")
    p = plan if isinstance(plan, str) else json.dumps(plan)
    print(f"=> {len(al)} buoc, plan: {'CO (' + str(len(p.strip())) + ' ky tu)' if p.strip() else 'KHONG CO (0 ky tu)'}")
