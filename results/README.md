# Run outputs from the experiment side (RTi2026)

Everything here comes from runs of the ORIGINAL TravelPlanner code (OSU-NLP-Group/TravelPlanner,
commit 98f73a461676cec96ee24eaf28476e6a0e5bf91e, unmodified: `git diff` empty), two-stage mode
(ReAct agent + Planner). The run scripts are on the private repo lmd962006/report_changes:
branch `origin` = original code; branches `gemini-3.8-flash` and `deepseek-v4.1-flash` = original
code + folder `rti2026_scripts/` only.

`.gitattributes` in this folder sets `* -text`: every file is stored byte for byte (Windows CRLF
kept), so the SHA-256 hashes listed in the evidence packs stay valid after a clone.

## gemini-3.8-flash_two-stage/ (copy of D:\TravelPlanner_retry\ket_qua)

- Model `travelplanner` on the advisor's 9router server = Gemini 3.8 Flash with thinking (every 503
  error names antigravity/gemini-3.8-flash-medium). The model name contains "gpt-4", so the original
  GPT-4 branch is used: temperature 0, max_tokens 256, stop "\n". 9router ignores stop/max_tokens,
  so a local proxy (proxy_doi_model.py) cuts each reply at the first "\n" and at 256 tokens, as the
  OpenAI API would.
- Deviations to declare: the model thinks before answering; 9router injects a ~95-token system
  prompt ("You are Antigravity Agent..."); the server adds ~865 tokens to every call (content
  unknown); parsing used gh/gpt-4o (gpt-4o-2024-11-20) instead of gpt-4-1106-preview.
- two-stage/test/: queries 1-580 of 1000, generated 28/11 12:33-19:38 (from 19:38 the server
  answered 401). 100/580 have no plan, all at the 30-step limit. 171 parsed (queries 1-170 and 172);
  parsing stopped when gh/gpt-4o hit its rate limit.
- two-stage/validation/: queries 1-150 of 180, generated 29/11 18:14-19:50 (quota, then 401).
  28/150 have no plan, all at the 30-step limit. Not parsed yet. Missing queries 151-180 are all
  hard (10 five-day, 20 seven-day).
- diem_tam_test.txt: PROVISIONAL score of the 171 parsed test queries, computed with eval_score of
  the original eval.py. All 171 are easy queries, so Final 51.46% (subset) / 8.80% (over 1000) is
  NOT an official result.
- proxy_sinh_*.jsonl, proxy_parse_test.jsonl: one line per model call (time, HTTP code, usage,
  whether the reply was cut). No prompts, no keys. 9router adds a fake +2000 to prompt_tokens and
  total_tokens of every reply: real tokens = total_tokens - 2000 per successful call (test 85.21M,
  validation 21.96M).
- tmp/: parse intermediates. two-stage/tien_do_*.log: progress logs.
- Note: the docstring of proxy_doi_model.py (lines 7-9) says that not cutting stop/max_tokens is why
  an earlier pipeline scored 20.56 instead of 31.11. That was never tested in isolation (the two
  runs also used different parsers), so read it as a hypothesis. The file is kept unchanged because
  it is the file that ran.

## deepseek-v4.1-flash_two-stage/ (copy of D:\TravelPlanner_retry\ket_qua_deepseek)

deepseek/deepseek-v4.1-flash-1017 via OpenRouter, 30/11/2026, validation queries only. No query
produced a plan. Total OpenRouter cost of all DeepSeek runs: 0.168 USD.
- hong_1209_tra_loi_rong/: broken run 12:06-12:09. Our proxy forwarded stop "\n" and the provider
  returned 1,080 empty replies; its 180 plan files are garbage, kept for the record.
- thu/ and proxy_thu_validation.jsonl: trial 12:35-12:40 on queries 1, 81, 161. DeepSeek writes a
  whole Thought/Action/Observation trace starting from "Thought 1:"; the original code reads the
  first line as the action, so 12/12 actions were invalid and all 3 queries stopped early.
- bang_chung_2_cau/: evidence run 14:36-14:40 on queries 1 and 81 with the exact Gemini scripts,
  only the API changed. Mode A (request verbatim): 12/12 empty replies, because thinking uses up
  max_tokens 256. Mode B (stop and max_tokens dropped, as 9router does): every first line is
  "Thought 1: ...", an invalid action. ghi_nguyen_van.jsonl holds every request and response
  verbatim (generation ids can be checked on OpenRouter). BAO_CAO_BANG_CHUNG.html is the report,
  CHUOI_GOI_VE_CODE_GOC.html maps each call back to the original code, ma_nguon_da_chay/ holds the
  scripts that ran with their SHA-256.
- In thu/ and bang_chung_2_cau/*/two-stage/validation/, plan files whose result starts with
  "BO_QUA" are placeholders that made the runner skip the other queries. They are not results.
- bang_chung_thu_1235/: screenshots of the trial window.
