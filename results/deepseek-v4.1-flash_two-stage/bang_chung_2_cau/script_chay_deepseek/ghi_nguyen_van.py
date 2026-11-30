"""Trạm GHI NGUYÊN VĂN, đặt giữa proxy_doi_model.py (proxy của lượt Gemini, giữ nguyên) và OpenRouter. Viết ngày 30/11/2026.
Mục đích: có bằng chứng nguyên văn DeepSeek trả về gì cho từng lời gọi của code gốc (proxy_doi_model.py không ghi nội dung).

Mỗi lời gọi được ghi một dòng JSONL vào --log, gồm:
  yeu_cau : body proxy_doi_model.py gửi tới (đủ cả prompt), đúng như nhận được;
  da_bo   : các trường đã bỏ trước khi gửi lên (chỉ ở kiểu nhu_9router);
  tra_ve  : body OpenRouter trả về, nguyên văn (nội dung, phần suy nghĩ nếu có, finish_reason, nhà cung cấp, usage).
KHÔNG ghi key (header Authorization chỉ được chuyển tiếp, không ghi).

Hai kiểu (--kieu):
  nguyen_ban  : chuyển tiếp NGUYÊN body, không sửa gì. = "đúng script Gemini, chỉ đổi API".
  nhu_9router : bỏ `stop` và `max_tokens` rồi mới chuyển tiếp. Lượt Gemini đi qua 9router, mà 9router/Antigravity BỎ QUA
                hai trường này (ghi ở đầu proxy_doi_model.py); OpenRouter thì làm theo. Kiểu này cho DeepSeek đúng điều kiện
                lượt Gemini đã có. Việc cắt ở '\\n' và 256 token vẫn do proxy_doi_model.py làm ở máy, như lượt Gemini.
Chạy: python ghi_nguyen_van.py --port 18111 --kieu nguyen_ban --log ...\\ghi_nguyen_van.jsonl
"""
import argparse
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import requests

ARGS = None
LOCK = threading.Lock()


def ghi(rec):
    with LOCK:
        with open(ARGS.log, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _send(self, code, body: bytes, ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        t0 = time.time()
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        rec = {"t": time.strftime("%Y-%m-%d %H:%M:%S"), "kieu": ARGS.kieu, "path": self.path}
        try:
            body = json.loads(raw or b"{}")
        except Exception:
            rec.update({"loi": "body không phải JSON"})
            ghi(rec)
            self._send(400, b'{"error":{"message":"ghi_nguyen_van: body is not JSON"}}')
            return
        rec["yeu_cau"] = json.loads(json.dumps(body))
        gui = dict(body)
        if ARGS.kieu == "nhu_9router":
            rec["da_bo"] = {k: gui.pop(k) for k in ("stop", "max_tokens") if k in gui}
        url = ARGS.upstream.rstrip("/") + self.path
        hdr = {"Content-Type": "application/json"}
        if self.headers.get("Authorization"):
            hdr["Authorization"] = self.headers["Authorization"]          # chỉ chuyển tiếp, không ghi
        try:
            r = requests.post(url, headers=hdr, json=gui, timeout=ARGS.timeout)
        except Exception as e:
            rec.update({"http": 502, "loi": type(e).__name__, "giay": round(time.time() - t0, 2)})
            ghi(rec)
            self._send(502, json.dumps({"error": {"message": f"ghi_nguyen_van: upstream {type(e).__name__}"}}).encode())
            return
        rec.update({"http": r.status_code, "giay": round(time.time() - t0, 2)})
        try:
            rec["tra_ve"] = r.json()
        except Exception:
            rec["tra_ve_text"] = r.text[:20000]
        ghi(rec)
        self._send(r.status_code, r.content, r.headers.get("content-type", "application/json"))


def main():
    global ARGS
    import sys
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--upstream", default="https://openrouter.ai/api/v1")
    ap.add_argument("--kieu", choices=["nguyen_ban", "nhu_9router"], required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--timeout", type=int, default=900)
    ARGS = ap.parse_args()
    Path(ARGS.log).parent.mkdir(parents=True, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", ARGS.port), Handler)
    print(f"ghi_nguyen_van: 127.0.0.1:{ARGS.port} -> {ARGS.upstream} | kiểu {ARGS.kieu} | log {ARGS.log}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
