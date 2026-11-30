"""Tạo báo cáo bằng chứng (HTML) sau khi chạy chay_thu_2_cau_deepseek_giong_gemini.ps1. Viết ngày 30/11/2026.
CHỈ ĐỌC: log ghi nguyên văn (ghi_nguyen_van.jsonl), kết quả generated_plan_N.json, code gốc trong repo. Không gọi model.
Báo cáo gồm: (1) bài báo gốc nói gì, (2) code gốc làm gì (trích đúng dòng từ repo trên máy + link GitHub cùng commit),
(3) mình chạy gì, (4) từng lời gọi: DeepSeek trả nguyên văn gì / code gốc nhận dòng nào / kết quả, (5) kết luận."""
import argparse
import hashlib
import html
import json
import os
import re
import sys

KIEU = {"A": ("A_dung_script_gemini", "A. Đúng script Gemini, chỉ đổi API (gửi nguyên stop '\\n' và max_tokens 256 lên OpenRouter)"),
        "B": ("B_dieu_kien_nhu_9router", "B. Như A, nhưng bỏ stop và max_tokens trước khi gửi lên, đúng như 9router đã làm ở lượt Gemini")}
GH = "https://github.com/OSU-NLP-Group/TravelPlanner/blob/{c}/{f}#L{a}-L{b}"
AR = "https://arxiv.org/html/2402.01622v4"
e = html.escape


def doc_jsonl(p):
    out = []
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    return out


def trich(repo, f, a, b):
    lines = open(os.path.join(repo, f), encoding="utf-8").read().split("\n")
    return "\n".join(f"{i:4d} | {lines[i - 1]}" for i in range(a, b + 1))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]


def loai_loi_goi(prompt):
    cuoi = prompt.rstrip().split("\n")[-1].strip()
    m = re.match(r"^(Thought|Action) (\d+):$", cuoi)
    if m:
        return m.group(1), int(m.group(2))
    if cuoi.endswith("Travel Plan:") or "Travel Plan:" in prompt[-200:]:
        return "Planner", 0
    return "Khác", 0


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--goc", required=True)
    ap.add_argument("--cau", default="1,81")
    ap.add_argument("--kieu", default="A,B")
    ap.add_argument("--model_name", required=True)
    ap.add_argument("--repo", default=r"D:\TravelPlanner_retry\TravelPlanner")
    ap.add_argument("--commit", required=True)
    ap.add_argument("--git_status", default="")
    ap.add_argument("--tien_truoc", default="")
    ap.add_argument("--tien_sau", default="")
    ap.add_argument("--bat_dau", default="")
    ap.add_argument("--ket_thuc", default="")
    ap.add_argument("--lenh", default="")
    a = ap.parse_args()
    cau = [int(x) for x in a.cau.split(",") if x.strip()]
    kieu = [k.strip() for k in a.kieu.split(",") if k.strip()]

    os.environ.setdefault("HF_DATASETS_OFFLINE", "1")
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    from datasets import load_dataset
    ds = load_dataset("osunlp/TravelPlanner", "validation")["validation"]
    query = {n: ds[n - 1]["query"] for n in cau}

    C = a.commit
    S = r"D:\TravelPlanner_retry\scripts"
    h = []
    h.append("""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Bằng chứng: DeepSeek trong two-stage gốc</title>
<style>body{font-family:Segoe UI,Arial,sans-serif;max-width:1250px;margin:20px auto;padding:0 16px;color:#1a1a1a;line-height:1.5}
h1{font-size:24px}h2{font-size:20px;border-bottom:2px solid #ddd;padding-bottom:4px;margin-top:34px}h3{font-size:16px;margin-top:22px}
pre{background:#f6f8fa;border:1px solid #ddd;padding:8px;overflow:auto;font-size:12.5px;white-space:pre-wrap;word-break:break-word}
pre.raw{max-height:260px;background:#fff8f0}pre.code{background:#f3f6ff}
table{border-collapse:collapse;width:100%;font-size:13px}td,th{border:1px solid #ccc;padding:6px;vertical-align:top;text-align:left}
th{background:#f0f0f0}mark{background:#ffd84d}.ok{color:#0a7d2c;font-weight:600}.sai{color:#c0182a;font-weight:600}
.nho{font-size:12px;color:#555}.hop{background:#fafafa;border:1px solid #ddd;padding:10px 14px;margin:10px 0}
details summary{cursor:pointer;color:#0645ad}</style></head><body>""")
    h.append("<h1>Bằng chứng: DeepSeek V4.1 Flash trong pipeline two-stage GỐC của TravelPlanner</h1>")
    h.append(f"<p class='nho'>Chạy thử {len(cau)} câu validation ({', '.join(map(str, cau))}) lúc {e(a.bat_dau)} – {e(a.ket_thuc)}. "
             "Báo cáo tạo tự động từ log nguyên văn và file kết quả; không sửa tay.</p>")
    h.append("<div class='hop'><b>Ba ý cần chứng minh</b><ol>"
             "<li>Code gốc bắt mỗi bước chỉ trả 1 dòng lệnh kiểu <code>FlightSearch[...]</code> → mục <a href='#bao'>1</a>, <a href='#code'>2</a>.</li>"
             "<li>DeepSeek viết cả lời giải từ bước 1, dòng code đọc được là câu Thought → mục <a href='#kq'>4</a> (kiểu B).</li>"
             "<li>Nên code báo lệnh sai (Invalid Action) và dừng → mục <a href='#code'>2</a>, <a href='#kq'>4</a>.</li></ol></div>")

    # ---------------- 1. Bài báo ----------------
    h.append("<h2 id='bao'>1. Bài báo gốc nói gì (arXiv 2402.01622v4, ICML 2024)</h2><ul>")
    h.append(f"<li><b>Mục 4 (Experiments):</b> ở chế độ two-stage, mọi LLM đều dùng cùng một khung ReAct để thu thập thông tin bằng công cụ. "
             f"<a href='{AR}#S4'>Xem mục 4</a></li>")
    h.append(f"<li><b>Phụ lục B.3.1 (Tool-use Prompt):</b> prompt bắt agent đan xen các bước Thought / Action / Observation; "
             f"Action chỉ có 8 loại, mỗi loại viết đúng dạng <code>TênCôngCụ[tham số]</code>, ví dụ "
             f"<code>FlightSearch[Departure City, Destination City, Date]</code>. Cuối prompt còn dặn: "
             f"<i>“Do not add any description in the action.”</i> <a href='{AR}#A2.SS3.SSS1'>Xem B.3.1</a></li>")
    h.append(f"<li><b>Mục 5.1 và Hình 2 (Tool-Use Error Analysis):</b> agent bị dừng sớm khi thất bại 3 lần liên tiếp hoặc lặp lại hành động "
             f"(dead loop); lệnh không hợp lệ là loại lỗi lớn, kể cả với GPT-4-Turbo (37,3% số lỗi). <a href='{AR}#S5.SS1'>Xem mục 5.1</a></li>")
    h.append(f"<li><b>Mục 3.4 (Delivery Rate):</b> không giao được plan nếu kẹt vòng lặp, thất bại nhiều lần hoặc quá 30 bước. "
             f"<a href='{AR}#S3.SS4'>Xem mục 3.4</a></li></ul>")
    h.append("<p class='nho'>Phần trên là tóm tắt bằng lời; câu trích duy nhất là câu trong ngoặc kép.</p>")

    # ---------------- 2. Code gốc ----------------
    h.append(f"<h2 id='code'>2. Code gốc làm gì (OSU-NLP-Group/TravelPlanner, commit <code>{e(C[:10])}</code>)</h2>")
    h.append(f"<p class='nho'>Các đoạn dưới đây đọc thẳng từ repo trên máy <code>{e(a.repo)}</code> lúc tạo báo cáo; "
             f"git status của repo: <code>{e(a.git_status or '(sạch)')}</code>. Bấm link để xem đúng dòng đó trên GitHub cùng commit.</p>")
    doan = [("agents/prompts.py", 4, 5, "Prompt ReAct gốc: đan xen Thought/Action/Observation, Action có 8 loại dạng TênCôngCụ[tham số]."),
            ("agents/prompts.py", 53, 53, "Cuối prompt: mỗi Action gọi đúng một hàm, không thêm mô tả."),
            ("agents/tool_agents.py", 112, 119, "Nhánh GPT-4 (tên model có 'gpt-4'): temperature 0, max_tokens 256, stop ['\\n'] → API chỉ trả tới dấu xuống dòng đầu tiên, tức 1 dòng."),
            ("agents/tool_agents.py", 198, 213, "Mỗi bước: thêm 'Thought N:' rồi gọi model 1 lần; thêm 'Action N:' rồi gọi model 1 lần nữa; thứ trả về chính là lệnh."),
            ("agents/tool_agents.py", 463, 472, "prompt_agent: lấy nội dung model trả về, qua format_step (bỏ xuống dòng, khoảng trắng hai đầu)."),
            ("agents/tool_agents.py", 534, 550, "parse_action: lệnh phải khớp đúng ^(\\w+)\\[(.+)\\]$ (TênCôngCụ[...] từ đầu đến cuối); không khớp thì trả None."),
            ("agents/tool_agents.py", 436, 441, "Lệnh không thuộc 8 loại → quan sát 'Invalid Action...' và cộng 1 lần sai."),
            ("agents/tool_agents.py", 249, 271, "Sai quá max_retries (= 3, dòng 71) → dừng câu đó: 'invalidAction early stop due to 3 max retries.', không gọi Planner nên không có plan.")]
    for f, x, y, ghi_chu in doan:
        link = GH.format(c=C, f=f, a=x, b=y)
        h.append(f"<h3>{e(f)} dòng {x}–{y}</h3><p>{e(ghi_chu)} <a href='{link}'>GitHub</a></p><pre class='code'>{e(trich(a.repo, f, x, y))}</pre>")

    # ---------------- 3. Cái mình chạy ----------------
    h.append("<h2 id='chay'>3. Mình đã chạy gì</h2>")
    h.append("<table><tr><th></th><th>Lượt Gemini (28–29/11)</th><th>Lượt này</th></tr>"
             "<tr><td>Code sinh plan</td><td>scripts\\chay_song_song.py + code gốc commit 98f73a4</td><td>giống hệt (cùng file)</td></tr>"
             "<tr><td>Proxy</td><td>scripts\\proxy_doi_model.py</td><td>giống hệt (cùng file, không sửa)</td></tr>"
             "<tr><td>Tên model đưa vào code gốc</td><td>travelplanner-via-gpt-4-branch → nhánh GPT-4</td><td>deepseek-v4.1-flash-via-gpt-4-branch → nhánh GPT-4</td></tr>"
             "<tr><td>API</td><td>server 9router của chú</td><td>OpenRouter</td></tr>"
             "<tr><td>Model thật</td><td>travelplanner (antigravity/gemini-3.8-flash-medium)</td><td>deepseek/deepseek-v4.1-flash-1017 (mức suy nghĩ mặc định)</td></tr>"
             "<tr><td>Key</td><td>CHU_9ROUTER_API_KEY</td><td>CHU_DEEPSEEK_API_KEY</td></tr>"
             "<tr><td>stop '\\n', max_tokens 256</td><td>9router bỏ qua; proxy cắt ở máy</td><td>Kiểu A: gửi nguyên lên OpenRouter (OpenRouter làm theo). Kiểu B: bỏ trước khi gửi, như 9router. Cả hai: proxy vẫn cắt ở máy như lượt Gemini.</td></tr>"
             "<tr><td>Ghi nguyên văn</td><td>không có</td><td>scripts\\ghi_nguyen_van.py đứng giữa proxy và OpenRouter, chỉ ghi lại (kiểu B bỏ 2 trường trên)</td></tr></table>")
    files = [os.path.join(S, x) for x in ("chay_song_song.py", "proxy_doi_model.py", "ghi_nguyen_van.py", "chay_thu_2_cau_deepseek_giong_gemini.ps1")]
    h.append("<p class='nho'>SHA-256 (16 ký tự đầu) các file đã dùng: " + "; ".join(f"{e(os.path.basename(p))} {sha(p)}" for p in files if os.path.exists(p)) + "</p>")
    if a.lenh:
        h.append(f"<p>Lệnh anh chạy: <code>{e(a.lenh)}</code></p>")
    if a.tien_truoc and a.tien_sau:
        try:
            h.append(f"<p>Tiền key OpenRouter: trước {float(a.tien_truoc):.4f} USD, sau {float(a.tien_sau):.4f} USD → lượt này "
                     f"<b>{float(a.tien_sau) - float(a.tien_truoc):.4f} USD</b>.</p>")
        except ValueError:
            pass

    # ---------------- 4. Kết quả ----------------
    h.append("<h2 id='kq'>4. Kết quả từng lời gọi</h2>")
    h.append("<p class='nho'>Cột 2 là nguyên văn nội dung DeepSeek trả về (trường message.content của OpenRouter), dòng đầu được tô vàng. "
             "Code gốc (stop '\\n') chỉ lấy dòng đầu đó. Cột 3 là thứ code gốc thực sự ghi vào nhật ký (action_logs) của câu.</p>")
    tk = {}
    for k in kieu:
        thu_muc, ten = KIEU[k]
        goc_k = os.path.join(a.goc, thu_muc)
        log = doc_jsonl(os.path.join(goc_k, "ghi_nguyen_van.jsonl"))
        h.append(f"<h3 style='font-size:18px'>{e(ten)}</h3>")
        st = tk.setdefault(k, {"action": 0, "action_thought": 0, "action_rong": 0, "thought_rong": 0, "goi": len(log), "loi_http": 0,
                               "invalid": 0, "dung_sai": 0, "plan": 0, "cau": 0})
        st["loi_http"] = sum(1 for r in log if r.get("http") != 200)
        for n in cau:
            p = os.path.join(goc_k, "two-stage", "validation", f"generated_plan_{n}.json")
            al, plan = [], None
            if os.path.exists(p):
                d = json.load(open(p, encoding="utf-8"))[-1]
                al = d.get(f"{a.model_name}_two-stage_action_logs") or []
                plan = d.get(f"{a.model_name}_two-stage_results")
                if isinstance(plan, str) and plan.startswith("BO_QUA"):
                    plan = None
            st["cau"] += 1
            co_plan = isinstance(plan, str) and plan.strip() and plan != "Max Token Length Exceeded."
            st["plan"] += 1 if co_plan else 0
            trang_thai = al[-1].get("state") if al else "(chưa có kết quả)"
            h.append(f"<h3>Câu {n}: {e(query[n][:220])}</h3>")
            h.append(f"<p>{len(al)} bước · trạng thái cuối: <span class='{'ok' if co_plan else 'sai'}'>{e(str(trang_thai))}</span> · plan: "
                     f"<span class='{'ok' if co_plan else 'sai'}'>{'CÓ (' + str(len(plan.strip())) + ' ký tự)' if co_plan else 'KHÔNG CÓ'}</span></p>")
            goi = [r for r in log if any(query[n] in (m.get("content") or "") for m in (r.get("yeu_cau", {}).get("messages") or []))]
            for r in goi:
                r["_da_gan"] = True
            h.append("<table><tr><th style='width:9%'>Lời gọi</th><th style='width:47%'>DeepSeek trả về (nguyên văn)</th>"
                     "<th style='width:24%'>Code gốc nhận (action_logs)</th><th>Kết quả</th></tr>")
            for r in goi:
                msgs = r.get("yeu_cau", {}).get("messages") or [{}]
                loai, so = loai_loi_goi(msgs[-1].get("content", ""))
                tv = r.get("tra_ve") or {}
                ch = (tv.get("choices") or [{}])[0]
                msg = ch.get("message") or {}
                noi_dung = msg.get("content") or ""
                suy_nghi = msg.get("reasoning") or ""
                u = tv.get("usage") or {}
                rs = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
                dong1, _, con_lai = noi_dung.partition("\n")
                raw = (f"<mark>{e(dong1)}</mark>" + ("\n" + e(con_lai) if con_lai else "")) if noi_dung else "<i>(rỗng)</i>"
                meta = (f"HTTP {r.get('http')} · finish_reason {e(str(ch.get('finish_reason')))} · nhà cung cấp {e(str(tv.get('provider')))} · "
                        f"{len(noi_dung):,} ký tự, {noi_dung.count(chr(10)) + 1 if noi_dung else 0} dòng · token: prompt {u.get('prompt_tokens')}, "
                        f"completion {u.get('completion_tokens')}, suy nghĩ {rs}")
                if r.get("da_bo"):
                    meta += f" · đã bỏ trước khi gửi: {e(json.dumps(r['da_bo']))}"
                else:
                    yc = r.get("yeu_cau", {})
                    meta += f" · gửi lên: stop={e(json.dumps(yc.get('stop')))}, max_tokens={yc.get('max_tokens')}"
                sn = (f"<details><summary>phần suy nghĩ ({len(suy_nghi):,} ký tự)</summary><pre>{e(suy_nghi)}</pre></details>" if suy_nghi else "")
                nhan, kq = "", ""
                if loai in ("Thought", "Action") and 1 <= so <= len(al):
                    buoc = al[so - 1]
                    nhan = buoc.get("thought" if loai == "Thought" else "action", "")
                    if loai == "Action":
                        kq = f"{buoc.get('observation', '')[:160]} → <b>{e(str(buoc.get('state')))}</b>"
                        st["action"] += 1
                        st["action_thought"] += 1 if noi_dung.lstrip().startswith("Thought") else 0
                        st["action_rong"] += 0 if noi_dung.strip() else 1
                        st["invalid"] += 1 if "invalidAction" in str(buoc.get("state")) else 0
                        st["dung_sai"] += 1 if "early stop" in str(buoc.get("state")) else 0
                    else:
                        st["thought_rong"] += 0 if noi_dung.strip() else 1
                kq_html = kq if kq.endswith("</b>") else e(kq)
                if kq.endswith("</b>"):
                    obs, _, stt = kq.partition(" → ")
                    kq_html = f"{e(obs)} → {stt}"
                h.append(f"<tr><td><b>{e(loai)} {so if so else ''}</b><br><span class='nho'>{e(r.get('t', ''))}</span></td>"
                         f"<td><pre class='raw'>{raw}</pre><div class='nho'>{meta}</div>{sn}</td><td><pre>{e(nhan)}</pre></td><td>{kq_html}</td></tr>")
            h.append("</table>")
        con = [r for r in log if not r.get("_da_gan")]
        if con:
            h.append(f"<h3>Lời gọi không gán được vào câu nào ({len(con)}), ví dụ lời gọi Planner (prompt Planner không chứa nguyên câu hỏi)</h3>")
            for r in con:
                tv = r.get("tra_ve") or {}
                ch = (tv.get("choices") or [{}])[0]
                nd = (ch.get("message") or {}).get("content") or ""
                cuoi = ((r.get("yeu_cau", {}).get("messages") or [{}])[-1].get("content") or "").rstrip().split("\n")[-1][-80:]
                h.append(f"<p class='nho'>{e(r.get('t', ''))} · HTTP {r.get('http')} · prompt kết thúc bằng: <code>{e(cuoi)}</code> · "
                         f"finish_reason {e(str(ch.get('finish_reason')))} · lỗi: {e(str(r.get('loi') or r.get('tra_ve_text', ''))[:300])}</p>"
                         f"<pre class='raw'>{e(nd) if nd else '<i>(rỗng)</i>'}</pre>")

    # ---------------- 5. Kết luận ----------------
    h.append("<h2 id='kl'>5. Kết luận</h2><ul>")
    h.append("<li><b>Ý 1 – code gốc bắt mỗi bước chỉ trả 1 dòng lệnh dạng TênCôngCụ[...]:</b> đúng theo bài báo (Phụ lục B.3.1) và code gốc "
             "(stop ['\\n'], max_tokens 256, parse_action ^(\\w+)\\[(.+)\\]$), mục 1–2.</li>")
    for k in kieu:
        st = tk.get(k, {})
        h.append(f"<li><b>Kiểu {k}:</b> {st.get('goi', 0)} lời gọi ({st.get('loi_http', 0)} lỗi HTTP); {st.get('action', 0)} lời gọi Action, trong đó "
                 f"{st.get('action_thought', 0)} câu trả lời bắt đầu bằng 'Thought', {st.get('action_rong', 0)} câu trả lời rỗng; "
                 f"{st.get('invalid', 0)} bước bị code gốc coi là lệnh sai, {st.get('dung_sai', 0)} lần dừng vì sai 3 lần; "
                 f"{st.get('plan', 0)}/{st.get('cau', 0)} câu có plan.</li>")
    h.append("</ul></body></html>")
    ra = os.path.join(a.goc, "BAO_CAO_BANG_CHUNG.html")
    open(ra, "w", encoding="utf-8").write("\n".join(h))

    print("=" * 90)
    print("TÓM TẮT")
    for k in kieu:
        st = tk.get(k, {})
        print(f"  Kiểu {k}: {st.get('goi', 0)} lời gọi, {st.get('loi_http', 0)} lỗi HTTP | Action: {st.get('action', 0)}, bắt đầu bằng 'Thought' "
              f"{st.get('action_thought', 0)}, rỗng {st.get('action_rong', 0)} | lệnh sai {st.get('invalid', 0)}, dừng vì sai 3 lần "
              f"{st.get('dung_sai', 0)} | có plan {st.get('plan', 0)}/{st.get('cau', 0)}")
    print(f"Báo cáo: {ra}")
    print("=" * 90)


if __name__ == "__main__":
    main()
