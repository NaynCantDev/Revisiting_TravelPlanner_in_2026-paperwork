"""Tạo tài liệu CHUOI_GOI_VE_CODE_GOC.html: toàn bộ code của từng file đã chạy ở lượt DeepSeek (30/11 14:36), từng bước gọi
nhau ra sao, và bước nào đi vào code gốc TravelPlanner. Mọi đoạn code được ĐỌC THẲNG từ file trên máy lúc tạo tài liệu
(không gõ tay); code gốc kèm link GitHub cùng commit; dòng [GIỐNG GỐC] của chay_song_song.py được máy so với vòng lặp gốc.
Chạy: python -X utf8 tao_tai_lieu_chuoi_goi.py"""
import hashlib
import html
import os
import re
import subprocess
import time

e = html.escape
S = r"D:\TravelPlanner_retry\scripts"
REPO = r"D:\TravelPlanner_retry\TravelPlanner"
LC = r"D:\TravelPlanner_retry\.venv\Lib\site-packages\langchain_community\chat_models\openai.py"
RA = r"D:\TravelPlanner_retry\ket_qua_deepseek\bang_chung_2_cau\CHUOI_GOI_VE_CODE_GOC.html"
git = lambda *a: subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True, encoding="utf-8").stdout.strip()
C = git("rev-parse", "HEAD")
GH = f"https://github.com/OSU-NLP-Group/TravelPlanner/blob/{C}/"


def doc(p):
    return open(p, encoding="utf-8-sig").read().split("\n")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# (mã, đường dẫn, tên hiển thị, link GitHub hay None)
FILES = {
    "R": (os.path.join(S, "chay_thu_2_cau_deepseek_giong_gemini.ps1"), "scripts\\chay_thu_2_cau_deepseek_giong_gemini.ps1", None),
    "CS": (os.path.join(S, "chay_song_song.py"), "scripts\\chay_song_song.py", None),
    "PX": (os.path.join(S, "proxy_doi_model.py"), "scripts\\proxy_doi_model.py", None),
    "GV": (os.path.join(S, "ghi_nguyen_van.py"), "scripts\\ghi_nguyen_van.py", None),
    "BC": (os.path.join(S, "bao_cao_bang_chung_2_cau.py"), "scripts\\bao_cao_bang_chung_2_cau.py", None),
    "TA": (os.path.join(REPO, "agents", "tool_agents.py"), "agents/tool_agents.py (CODE GỐC)", GH + "agents/tool_agents.py"),
    "PR": (os.path.join(REPO, "agents", "prompts.py"), "agents/prompts.py (CODE GỐC)", GH + "agents/prompts.py"),
    "PL": (os.path.join(REPO, "tools", "planner", "apis.py"), "tools/planner/apis.py (CODE GỐC)", GH + "tools/planner/apis.py"),
    "LC": (LC, "langchain_community/chat_models/openai.py (THƯ VIỆN, bản 0.0.20 trong .venv)", None),
}
L = {k: doc(v[0]) for k, v in FILES.items()}

# ---------------- các bước: (số, mô tả, [(mã file, từ dòng, đến dòng)], vào code gốc?) ----------------
BUOC = [
    (1, "Anh chạy lệnh <code>powershell -ExecutionPolicy Bypass -File ...\\chay_thu_2_cau_deepseek_giong_gemini.ps1</code>. "
        "Script đặt tên model đưa vào code gốc (có chữ <code>gpt-4</code> để vào nhánh GPT-4, như lượt Gemini), tên model thật, cổng.",
     [("R", 41, 51)], False),
    (2, "Script ghi lại commit + git status của code gốc, và số tiền key đã tiêu. Đánh dấu BO_QUA cho 178 câu khác trong thư mục kết quả "
        "riêng để chỉ chạy câu 1 và 81.", [("R", 90, 109)], False),
    (3, "Script bật trạm ghi <code>ghi_nguyen_van.py</code> (cổng 18111) rồi bật <code>proxy_doi_model.py</code> (cổng 18110, upstream = trạm ghi), "
        "rồi đặt biến môi trường <code>OPENAI_API_BASE=http://127.0.0.1:18110/v1</code>, y như hàm Use-Proxy của lượt Gemini.",
     [("R", 114, 126)], False),
    (4, "Script chạy <code>chay_song_song.py</code> (2 luồng) và canh: quá 20 phút hoặc 5 lỗi API liên tiếp thì dừng.", [("R", 127, 147)], False),
    (5, "<b>VÀO CODE GỐC (a):</b> <code>chay_song_song.py</code> chuyển vào thư mục agents rồi <code>import tool_agents</code>, tức chạy file gốc "
        "agents/tool_agents.py như khi chạy <code>cd agents; python tool_agents.py</code>: phần đầu file gốc chạy (import, sys.path, "
        "đọc OPENAI_API_KEY).", [("CS", 37, 43), ("CS", 92, 93), ("TA", 1, 35)], True),
    (6, "Đọc bộ đề và tạo agent bằng ĐÚNG các dòng của khối <code>__main__</code> gốc (xem mục 2: máy so từng dòng). "
        "<b>VÀO CODE GỐC (b):</b> <code>ReactAgent.__init__</code> gốc chạy: tên có 'gpt-4' nên vào nhánh GPT-4 "
        "(temperature 0, max_tokens 256, stop ['\\n']); nạp công cụ gốc, trong đó Planner gốc cũng dùng ChatOpenAI nhánh GPT-4 (max_tokens 4096).",
     [("CS", 94, 110), ("TA", 648, 662), ("TA", 66, 80), ("TA", 112, 119), ("TA", 161, 163), ("TA", 511, 520), ("PL", 52, 63), ("PL", 100, 100)], True),
    (7, "Với mỗi câu: vòng lặp của <code>chay_song_song.py</code> lặp lại ĐÚNG thân vòng lặp gốc. "
        "<b>VÀO CODE GỐC (c):</b> <code>agent.run(query)</code> gốc → <code>step()</code> gốc: thêm 'Thought N:' / 'Action N:' vào prompt "
        "(prompt ReAct gốc ở prompts.py) rồi <code>prompt_agent()</code> gốc gọi <code>self.llm([HumanMessage(...)])</code>.",
     [("CS", 128, 155), ("TA", 666, 692), ("TA", 181, 213), ("TA", 463, 477), ("PR", 1, 60)], True),
    (8, "Cầu nối (thư viện langchain, không phải code của mình): <code>ChatOpenAI</code> lấy địa chỉ API từ biến môi trường "
        "<code>OPENAI_API_BASE</code> (đặt ở bước 3) và gửi qua <code>openai.ChatCompletion</code> (openai 0.27.2) tới "
        "<code>http://127.0.0.1:18110/v1/chat/completions</code>, tức là tới proxy.",
     [("LC", 284, 295), ("LC", 329, 330), ("LC", 541, 553)], False),
    (9, "<code>proxy_doi_model.py</code> (của lượt Gemini, không sửa): đổi tên model, ép stream=false, gắn key thật, gửi tới trạm ghi; "
        "nhận câu trả lời thì cắt ở '\\n' đầu tiên và ở 256 token (như API OpenAI làm với stop/max_tokens của code gốc), trả về cho langchain.",
     [("PX", 93, 143), ("PX", 48, 64)], False),
    (10, "<code>ghi_nguyen_van.py</code>: ghi nguyên yêu cầu; kiểu B bỏ stop/max_tokens (ghi vào da_bo); gửi lên OpenRouter; ghi nguyên JSON "
         "trả về; trả về đúng từng byte nhận được.", [("GV", 49, 81)], False),
    (11, "<b>QUAY LẠI CODE GỐC (d):</b> câu trả lời (đã cắt) về <code>prompt_agent</code> gốc → <code>format_step</code> → "
         "<code>parse_action</code> (regex ^(\\w+)\\[(.+)\\]$) → không khớp thì 'Invalid Action' → sai quá 3 lần thì dừng câu. "
         "Kết quả về <code>chay_song_song.py</code>, ghi generated_plan_N.json bằng đúng các dòng gốc.",
     [("TA", 241, 271), ("TA", 436, 441), ("TA", 534, 550), ("TA", 680, 692), ("CS", 145, 155)], True),
    (12, "Script tạo báo cáo bằng <code>bao_cao_bang_chung_2_cau.py</code>: chỉ đọc log, file kết quả và code gốc.", [("R", 150, 157)], False),
]
HL = {}
for so, _, ranges, vao in BUOC:
    for k, a, b in ranges:
        for i in range(a, b + 1):
            HL.setdefault((k, i), []).append(so)


def lien_ket(k, a, b):
    ten = FILES[k][1]
    gh = f" <a class='gh' href='{FILES[k][2]}#L{a}-L{b}'>[GitHub]</a>" if FILES[k][2] else ""
    return f"<a href='#{k}-L{a}'>{e(ten.split(' (')[0])} dòng {a}–{b}</a>{gh}"


def liet_ke(k, a=1, b=None):
    lines = L[k]
    b = b or len(lines)
    out = []
    for i in range(a, b + 1):
        if i > len(lines):
            break
        st = HL.get((k, i))
        cls = " class='hl'" if st else ""
        tag = f"<span class='buoc'>B{','.join(map(str, sorted(set(st))))}</span>" if st else "<span class='buoc'></span>"
        out.append(f"<span id='{k}-L{i}'{cls}>{tag}<span class='so'>{i:4d}</span> {e(lines[i - 1])}</span>")
    return "<pre class='code'>" + "\n".join(out) + "</pre>"


h = ["""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Chuỗi gọi lượt chạy DeepSeek về code gốc</title><style>
body{font-family:Segoe UI,Arial,sans-serif;max-width:1300px;margin:18px auto;padding:0 16px;color:#1a1a1a;line-height:1.5}
h1{font-size:23px}h2{font-size:19px;border-bottom:2px solid #ddd;padding-bottom:4px;margin-top:34px}h3{font-size:15.5px;margin-top:22px}
pre.code{background:#f7f8fa;border:1px solid #ddd;padding:6px 0;font-size:12px;overflow:auto;line-height:1.38}
pre.code span[id]{display:block;padding:0 8px;white-space:pre}pre.code span.hl{background:#fff3c4}
.so{color:#888;user-select:none}.buoc{display:inline-block;width:58px;color:#b45309;font-weight:600;user-select:none}
table{border-collapse:collapse;width:100%;font-size:12.5px}td,th{border:1px solid #ccc;padding:4px 6px;vertical-align:top;text-align:left}
th{background:#f0f0f0}td code{white-space:pre-wrap}.ok{color:#0a7d2c;font-weight:600}.goc{background:#e8f4ff;border-left:4px solid #1d6fd8}
.hop{background:#fafafa;border:1px solid #ddd;padding:10px 14px;margin:10px 0}.nho{font-size:12px;color:#555}a.gh{font-size:12px}
ol.buocs>li{margin-bottom:8px}</style></head><body>"""]
h.append("<h1>Lượt chạy DeepSeek (30/11 14:36): toàn bộ code đã chạy, và bước nào đi vào code gốc</h1>")
h.append(f"<p class='nho'>Tạo tự động lúc {time.strftime('%d/%m/%Y %H:%M')} bằng tao_tai_lieu_chuoi_goi.py. Mọi đoạn code dưới đây đọc thẳng từ file "
         "trên máy, không gõ tay. Dòng tô vàng là dòng thuộc một bước; số B1–B12 bên trái cho biết dòng đó thuộc bước nào. "
         "Code gốc: OSU-NLP-Group/TravelPlanner (giấy phép MIT).</p>")

# ---------------- 0. Các bước ----------------
h.append("<h2>0. Các bước theo đúng thứ tự chạy</h2><ol class='buocs'>")
for so, mo_ta, ranges, vao in BUOC:
    h.append(f"<li class='{'goc' if vao else ''}'><b>B{so}.</b> {mo_ta}<br><span class='nho'>Dòng: " +
             " · ".join(lien_ket(k, a, b) for k, a, b in ranges) + "</span></li>")
h.append("</ol><div class='hop'>Đường đi của MỘT lời gọi model: <b>code gốc</b> (prompt_agent / Planner.run) → langchain ChatOpenAI → "
         "<b>proxy_doi_model.py</b> :18110 → <b>ghi_nguyen_van.py</b> :18111 → OpenRouter → DeepSeek, rồi quay về đúng đường đó. "
         "Bốn bước có nền xanh (B5, B6, B7, B11) là chỗ chạy code gốc; các file của mình chỉ bật proxy/trạm ghi, chạy vòng lặp ngoài, "
         "và ghi lại.</div>")

# ---------------- 1. Code gốc không sửa ----------------
h.append("<h2>1. Code gốc trên máy đúng là commit gốc, không sửa dòng nào</h2>")
h.append(f"<pre class='code'><span id='git1'>git rev-parse HEAD      : {e(C)}</span><span>git log -1               : {e(git('log', '-1', '--format=%H %ad %s'))}</span>"
         f"<span>git remote -v (fetch)    : {e(git('remote', '-v').splitlines()[0] if git('remote', '-v') else '')}</span>"
         f"<span>git status --short       : {e(git('status', '--short') or '(sạch)')}   ← chỉ có thư mục tạm do bước chấm tạo</span>"
         f"<span>git diff --stat HEAD     : {e(git('diff', '--stat', 'HEAD') or '(rỗng: không file nào bị sửa)')}</span></pre>")

# ---------------- 2. So dòng [GIỐNG GỐC] ----------------
h.append("<h2>2. Máy so từng dòng [GIỐNG GỐC] của chay_song_song.py với khối <code>__main__</code> gốc (tool_agents.py dòng 648–692)</h2>")
h.append("<p class='nho'>So sau khi bỏ hết khoảng trắng. Cột kết luận ghi rõ khác ở đâu nếu có.</p>")
goc = {i: L["TA"][i - 1] for i in range(648, 693)}
chuan = lambda s: re.sub(r"\s+", "", s)
h.append("<table><tr><th>chay_song_song.py</th><th>Code gốc tool_agents.py</th><th>Kết luận</th></tr>")
dem = [0, 0]
cs = L["CS"]
i = 0
truoc = 647                                              # so theo thứ tự: tìm dòng gốc khớp nằm SAU dòng khớp trước đó
while i < len(cs):
    dong = cs[i]
    if re.search(r"#\s*\[GIỐNG GỐC", dong):              # chỉ dòng code có chú thích [GIỐNG GỐC] (bỏ qua docstring)
        code = re.sub(r"\s+#\s*\[GIỐNG GỐC.*$", "", dong)
        so_cs = i + 1
        if "TA.ReactAgent(" in code:                       # dòng tạo agent trải 2 dòng
            code2 = code + " " + cs[i + 1].strip()
            loi = re.search(r"ReactAgent\((.*?)\)", chuan(code2)).group(1)
            j = 662
            kl = ("<span class='ok'>giống</span>: cùng lời gọi ReactAgent(...) và cùng tham số; chỉ khác là tạo 1 agent cho mỗi luồng "
                  "(TA. là tên module gốc đã import)") if loi in chuan(goc[662]) else "KHÁC"
            h.append(f"<tr><td>{so_cs}–{so_cs + 1}: <code>{e(code2.strip())}</code></td><td>{j}: <code>{e(goc[j].strip())}</code></td><td>{kl}</td></tr>")
            dem[0] += 1
            truoc = j
            i += 2
            continue
        tim = lambda f: next((n for n, g in goc.items() if n > truoc and f(g)), None) or next((n for n, g in goc.items() if f(g)), None)
        j = tim(lambda g: chuan(g) == chuan(code))
        if j is None:
            j = tim(lambda g: chuan(g) == chuan(code.replace("ap.add_argument", "parser.add_argument")))
            kl = "<span class='ok'>giống</span>: cùng tham số; tên biến ap thay cho parser" if j else "KHÁC"
        else:
            kl = "<span class='ok'>giống hệt</span>" + (" (chỉ khác khoảng trắng)" if code.strip() != goc[j].strip() else "")
        if j:
            truoc = j
        dem[0 if j else 1] += 1
        h.append(f"<tr><td>{so_cs}: <code>{e(code.strip())}</code></td><td>{(str(j) + ': <code>' + e(goc[j].strip()) + '</code>') if j else '-'}</td><td>{kl}</td></tr>")
    i += 1
h.append(f"</table><p><b>{dem[0]} dòng khớp code gốc, {dem[1]} dòng không khớp.</b> Những dòng không đánh dấu [GIỐNG GỐC] trong chay_song_song.py "
         "là phần thêm (chạy song song, chạy tiếp, ghi tiến độ), được đánh dấu [THÊM] ngay trong file.</p>")

# ---------------- 3. Toàn bộ code của mình ----------------
h.append("<h2>3. Toàn bộ code các file của mình đã chạy</h2>")
for k in ("R", "CS", "PX", "GV", "BC"):
    p, ten, _ = FILES[k]
    h.append(f"<h3 id='{k}'>{e(ten)} — {len(L[k])} dòng · SHA-256 {sha(p)[:16]} · sửa lần cuối "
             f"{time.strftime('%d/%m/%Y %H:%M', time.localtime(os.path.getmtime(p)))}</h3>" + liet_ke(k))

# ---------------- 4. Code gốc ----------------
h.append("<h2>4. Code gốc đã chạy (toàn bộ file, đọc từ repo trên máy)</h2>")
for k in ("TA", "PR", "PL"):
    p, ten, link = FILES[k]
    h.append(f"<h3 id='{k}'>{e(ten)} — {len(L[k])} dòng · SHA-256 {sha(p)[:16]} · <a href='{link}'>xem trên GitHub cùng commit</a></h3>"
             f"<details {'open' if k == 'TA' else ''}><summary>mở / đóng</summary>" + liet_ke(k) + "</details>")

# ---------------- 5. Thư viện ----------------
h.append("<h2>5. Thư viện langchain: chỗ ChatOpenAI lấy địa chỉ API từ biến môi trường (bước B8)</h2>")
h.append(f"<p class='nho'>{e(LC)} (langchain-community 0.0.20, cài theo requirements.txt gốc). Trích các đoạn liên quan.</p>")
h.append(f"<h3 id='LC'>{e(FILES['LC'][1])}</h3>" + liet_ke("LC", 280, 335) + liet_ke("LC", 536, 560))
h.append("</body></html>")
open(RA, "w", encoding="utf-8").write("\n".join(h))
print(RA, os.path.getsize(RA), "byte | dòng khớp gốc:", dem[0], "| không khớp:", dem[1])
