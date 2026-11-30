"""CHỈ ĐỌC. In nguyên văn dòng 1 của log ghi nguyên văn kiểu A (lời gọi đầu tiên, câu 1, prompt kết thúc 'Thought 1:') để chỉ rõ
câu "We need answer as interleaving ... Since no actual tool backend, we need fabricate? ..." nằm ở đâu: trong trường
tra_ve.choices[0].message.reasoning của JSON mà OpenRouter trả về. Phần tra_ve in NGUYÊN JSON (json.dumps, thụt dòng 2).
Phần yêu cầu chỉ in tóm tắt và 3 dòng cuối của prompt (prompt dài). Nhãn in chữ không dấu cho cửa sổ console mới."""
import json
import sys

sys.stdout.reconfigure(encoding="utf-8")
LOG = r"D:\TravelPlanner_retry\ket_qua_deepseek\bang_chung_2_cau\A_dung_script_gemini\ghi_nguyen_van.jsonl"
r = json.loads(open(LOG, encoding="utf-8").readline())
yc = r["yeu_cau"]
pr = yc["messages"][-1]["content"]
print(f"FILE {LOG}  | DONG 1 | ghi luc {r['t']} | HTTP {r['http']}")
print("-" * 130)
print(f"YEU CAU (code goc gui qua proxy_doi_model.py): model={yc.get('model')} temperature={yc.get('temperature')} "
      f"max_tokens={yc.get('max_tokens')} stop={json.dumps(yc.get('stop'))} | prompt {len(pr):,} ky tu, 3 dong cuoi:")
for d in pr.rstrip().split("\n")[-3:]:
    print("   " + d)
print("-" * 130)
print('TRA VE = JSON OpenRouter tra ve, NGUYEN VAN ("tra_ve" trong log):')
print(json.dumps(r["tra_ve"], ensure_ascii=False, indent=2))
