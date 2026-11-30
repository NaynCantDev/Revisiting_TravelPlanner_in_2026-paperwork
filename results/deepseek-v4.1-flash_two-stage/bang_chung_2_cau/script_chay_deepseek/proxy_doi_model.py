"""Proxy OpenAI-compatible nhỏ, chạy trên máy (127.0.0.1), để code GỐC của TravelPlanner gọi được 9router mà KHÔNG phải sửa code.

Vì sao cần:
  * Code gốc (agents/tool_agents.py) chỉ tạo LLM cho các tên model định sẵn. Tên chứa 'gpt-4' thì dùng ChatOpenAI với
    temperature=0, max_tokens=256, stop=['\\n'] (đúng thiết lập GPT-4 trong bài). Tên "travelplanner" không rơi vào nhánh
    nào nên code gốc không chạy được.
  * 9router/Antigravity BỎ QUA `stop` và `max_tokens`. Code gốc lại dựa vào API (OpenAI) để cắt ở dấu xuống dòng.
    Không cắt thì mỗi bước ReAct dính cả phần model viết thừa; đây chính là lỗi khiến pipeline của Hoàng đạt 20,56
    so với 31,11.
  * Server của chú mặc định trả về dạng stream (SSE) nếu không ghi rõ "stream": false.

Proxy làm ĐÚNG 4 việc, không đụng vào nội dung prompt:
  1. Thay tên model trong request bằng --model (ví dụ "travelplanner"). Mọi tên đều được thay.
  2. Ép "stream": false.
  3. Gắn key thật của upstream (đọc từ file .env theo tên biến --key-env; không in key ra đâu cả).
  4. Làm đúng như API OpenAI: cắt nội dung trả về ở chuỗi `stop` đầu tiên (bỏ chính chuỗi stop), và cắt theo
     `max_tokens` (đếm bằng tiktoken cl100k_base). finish_reason đổi theo ("stop" / "length").
Mỗi request được ghi một dòng vào --log (JSONL): giờ, model yêu cầu, model upstream trả về, mã HTTP, độ trễ, usage,
có cắt stop hay max_tokens không. Không ghi key, không ghi nội dung prompt.

Chạy (script chay_lai_goc.ps1 tự gọi):
  python proxy_doi_model.py --port 18080 --upstream http://159.223.34.167:20128/v1 --env-file D:\\claudecodetravel\\.env
                            --key-env CHU_9ROUTER_API_KEY --model travelplanner --log ket_qua\\proxy_sinh.jsonl
"""
import argparse
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import requests

ARGS = None
KEY = None
ENC = None
LOCK = threading.Lock()


def load_key(env_file, name):
    from dotenv import dotenv_values
    v = (dotenv_values(env_file).get(name) or "").strip()
    if not v:
        raise SystemExit(f"Không thấy biến {name} trong {env_file}.")
    return v


def cut_stop(text, stops):
    best = None
    for s in stops or []:
        if s:
            i = text.find(s)
            if i != -1 and (best is None or i < best):
                best = i
    return (text[:best], True) if best is not None else (text, False)


def cut_tokens(text, n):
    global ENC
    if ENC is None:
        import tiktoken
        ENC = tiktoken.get_encoding("cl100k_base")
    toks = ENC.encode(text)
    return (ENC.decode(toks[:n]), True) if len(toks) > n else (text, False)


def log(rec):
    with LOCK:
        with open(ARGS.log, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *a):      # tắt log mặc định ra màn hình
        pass

    def _send(self, code, body: bytes, ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        try:
            r = requests.get(ARGS.upstream.rstrip("/") + self.path.replace("/v1", "", 1), headers={"Authorization": f"Bearer {KEY}"}, timeout=60)
            self._send(r.status_code, r.content, r.headers.get("content-type", "application/json"))
        except Exception as e:
            self._send(502, json.dumps({"error": {"message": f"proxy: {type(e).__name__}"}}).encode())

    def do_POST(self):
        t0 = time.time()
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        rec = {"t": time.strftime("%Y-%m-%d %H:%M:%S"), "path": self.path}
        try:
            body = json.loads(raw or b"{}")
        except Exception:
            self._send(400, b'{"error":{"message":"proxy: body is not JSON"}}')
            return
        rec["model_yeu_cau"] = body.get("model")
        body["model"] = ARGS.model
        body["stream"] = False
        stops = body.get("stop")
        stops = [stops] if isinstance(stops, str) else (stops or [])
        max_tokens = body.get("max_tokens")
        url = ARGS.upstream.rstrip("/") + self.path.replace("/v1", "", 1)
        try:
            r = requests.post(url, headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
                              json=body, timeout=ARGS.timeout)
        except Exception as e:
            rec.update({"http": 502, "loi": type(e).__name__, "giay": round(time.time() - t0, 2)})
            log(rec)
            self._send(502, json.dumps({"error": {"message": f"proxy: upstream {type(e).__name__}"}}).encode())
            return
        rec.update({"http": r.status_code, "giay": round(time.time() - t0, 2)})
        if r.status_code != 200 or "json" not in (r.headers.get("content-type") or ""):
            rec["loi"] = r.text[:300]
            log(rec)
            self._send(r.status_code, r.content, r.headers.get("content-type", "application/json"))
            return
        d = r.json()
        rec["model_upstream"] = d.get("model")
        rec["usage"] = d.get("usage")
        cut_s = cut_t = False
        for ch in d.get("choices") or []:
            msg = ch.get("message") or {}
            text = msg.get("content") or ""
            rec["ky_tu_goc"] = len(text)
            if ARGS.emulate_stop and stops:
                text, cut_s = cut_stop(text, stops)
                if cut_s:
                    ch["finish_reason"] = "stop"
            if ARGS.emulate_max_tokens and isinstance(max_tokens, int):
                text, cut_t = cut_tokens(text, max_tokens)
                if cut_t:
                    ch["finish_reason"] = "length"
            msg["content"] = text
            rec["ky_tu_tra"] = len(text)
        rec.update({"cat_stop": cut_s, "cat_max_tokens": cut_t})
        log(rec)
        self._send(200, json.dumps(d, ensure_ascii=False).encode("utf-8"))


def main():
    global ARGS, KEY
    import sys
    for s in (sys.stdout, sys.stderr):          # Windows ghi ra file/pipe bằng cp1252: ép UTF-8 để in tiếng Việt không lỗi
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=18080)
    ap.add_argument("--upstream", required=True)
    ap.add_argument("--env-file", required=True)
    ap.add_argument("--key-env", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--no-emulate-stop", dest="emulate_stop", action="store_false")
    ap.add_argument("--no-emulate-max-tokens", dest="emulate_max_tokens", action="store_false")
    ARGS = ap.parse_args()
    KEY = load_key(ARGS.env_file, ARGS.key_env)
    Path(ARGS.log).parent.mkdir(parents=True, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", ARGS.port), Handler)
    print(f"proxy: 127.0.0.1:{ARGS.port} -> {ARGS.upstream} | model -> {ARGS.model} | cắt stop={ARGS.emulate_stop} "
          f"max_tokens={ARGS.emulate_max_tokens} | log {ARGS.log}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
