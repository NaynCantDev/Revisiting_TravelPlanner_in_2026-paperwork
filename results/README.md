# Run outputs from the experiment side (RTi2026)

Everything here comes from runs of the ORIGINAL TravelPlanner code (OSU-NLP-Group/TravelPlanner,
commit 98f73a461676cec96ee24eaf28476e6a0e5bf91e, unmodified: `git diff` empty). Two modes:
two-stage (ReAct agent + Planner, folders `*_two-stage`) and sole-planning with the direct strategy
(folder `*_sole-planning`). The run scripts are on the private repo lmd962006/report_changes:
branch `origin` = original code; branches `gemini-3.8-flash` and `deepseek-v4.1-flash` = original
code + folder `rti2026_scripts/` only.

`.gitattributes` in this folder sets `* -text`: every file is stored byte for byte (Windows CRLF
kept), so the SHA-256 hashes listed in the evidence packs stay valid after a clone.

## Hand-over files for the paper

Every file below is made by a script from the run logs, with no model call, except the DeepSeek sections of
RUN_LOG.md (written by hand). The scripts are on the private repo (folder `rti2026_scripts/` of branch
`deepseek-v4.1-flash`).

| File | Content | Made by |
|---|---|---|
| table1_metrics.csv | the 6 metrics of each configuration, plus the GPT-4-Turbo 2024 row | tao_results_6_cau_hinh.py |
| table2_cost.csv | tokens, cost and time per query. The 4 average token columns have 2 decimals since 18/12/2026 (see below) | tao_results_6_cau_hinh.py |
| fig1_fpr_by_level.png, fig1_fpr_by_level.pdf | Final Pass Rate by difficulty (60 queries per level). Legend: low / high; no title. The PDF is vector, with real text | ve_fig1.py |
| per_query_deepseek-v4-flash_low.jsonl, per_query_deepseek-v4-flash_high.jsonl, per_query_gemini-3.8-flash_low.jsonl, per_query_gemini-3.8-flash_high.jsonl | one line per query: each constraint passed or failed, the reason, and final_pass | tao_results_6_cau_hinh.py (the two DeepSeek files: tao_results_deepseek.py, 2/12) |
| error_counts.csv | how many plans fail each of the 13 constraints, for each configuration | tao_phan_tich_loi.py |
| paired_low_high.csv, paired_low_high_idx.json | for the same query: passed by both levels, by one level only, or by neither; the JSON lists the query numbers | tao_phan_tich_loi.py |
| error_examples.md | 3 failed plans, chosen by a fixed rule (smallest query number that fits) (in Vietnamese) | tao_phan_tich_loi.py |
| parser_prompt_check.csv | one line per parse call: prompt tokens in the log minus tokens counted by us (o200k_base) | kiem_prompt_parser.py |
| openrouter_models_2026-12-03.json | OpenRouter's public data on google/gemini-3.8-flash and openai/gpt-6-sol: reasoning object, providers, prices, limits. A dated snapshot, kept as is; GPT-6 Sol was later dropped before any run | lay_thong_tin_openrouter.py |
| RUN_LOG.md | run date, model ID, parameters, errors, scores, differences from the plan (in Vietnamese) | Gemini, GPT and parser sections: tao_runlog_0412.py |

- These files cover sole-planning only. In this mode DeepSeek and Gemini 3.8 Flash have been run in full, both levels each.
  GPT-6 Sol was dropped before any run (Nayn's decision, 11/12/2026); its two empty "chưa chạy" rows were removed from
  the tables on 13/12/2026.
- table2_cost.csv, 18/12/2026: the 4 average token columns are stored with 2 decimals instead of 1. Table 2 of the paper
  rounds them to integers; with 1 decimal they were rounded twice. DeepSeek low visible output: 100,348 / 180 = 557.49,
  stored as 557.5, printed as 558; the correct value is 557. For 180 queries every average is k/180, so 2 decimals always
  round to the correct integer. No other value in the file changed.
- per_query_*.jsonl were scored with the original commonsense_constraint.py and hard_constraint.py and
  match eval.py exactly, for every constraint. error_counts.csv also matches the table printed by eval.py.
- The files use the configuration names of the plan; the folders use the names sent by the code:
  deepseek-v4-flash_low = reasoning-none, deepseek-v4-flash_high = reasoning-high.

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

## gemini-3.8-flash_sole-planning/ (copy of D:\TravelPlanner_retry\ket_qua_gemini_sole)

google/gemini-3.8-flash via OpenRouter, provider pinned to Google AI Studio, no fallback. 1 call per query, original
sole-planning code and prompt. Reasoning effort low / high, temperature NOT sent. Parser: the same as for DeepSeek, gpt-4o
through GitHub Copilot, called via 9router (the API returned gpt-4o-2024-11-20 in 180/180 calls).

- reasoning-low: run in full on 4/12/2026 (VN time), validation set, 180 queries. max_tokens 65,536; the answer is still
  cut at 4096 tokens. No answer reached either limit. Total cost 1.2988 USD.
- reasoning-high: run in full on 10/12/2026, 18:14-19:48 (VN time), validation set, 180 queries, 5 threads. max_tokens 65,536;
  the answer is still cut at 4096 tokens. No answer reached either limit: every call ended with finish_reason stop, the
  longest output (thinking included) was 56,847 tokens. Total cost 16.7623 USD, exactly the list price (0.75/3.75 USD per
  1M tokens in/out). This run used a different OpenRouter key from the low run; model, provider and price are the same.
  The 3-query trial of 3/12 (queries 1, 81, 161; max_tokens 36,864) is kept in reasoning-high/thu/.

Scores from the original eval.py (%):

| Folder | Delivery | Commonsense micro | Commonsense macro | Hard micro | Hard macro | Final |
|---|---:|---:|---:|---:|---:|---:|
| reasoning-low | 100.0 | 93.47 | 57.78 | 65.24 | 40.56 | 27.22 (49/180) |
| reasoning-high | 100.0 | 96.39 | 73.89 | 90.48 | 81.67 | 59.44 (107/180) |

- Thinking tokens at low: 0 in 179 of 180 queries; query 67 used 1,017.
- Thinking tokens at high: mean 22,933, standard deviation 8,468, min 4,176, max 56,571. 9 queries (11, 57, 73, 78, 81,
  101, 103, 110, 156) used more than 36,864 output tokens, the limit of the 3/12 trial.
- Same query, low vs high: 66 queries pass only at high, 8 only at low (exact McNemar test, p ≈ 1.8e-12).
- reasoning-high/proxy_sinh_validation.jsonl starts with 5 lines from a failed start at 17:52: HTTP 402 because the new key's
  account had no credit yet. No plan was written and nothing was billed. In those 5 error messages the OpenRouter user id
  is replaced by "[masked]"; every other byte of every file is as written by the run.
- The parse log has the query number (`idx`) in every line. GitHub did not block the parser in either run.
- thong_tin_openrouter_*.json (8/12 and 10/12/2026): OpenRouter's public model and endpoint data, saved by the
  check step of the run script (no key data).
- The folder layout is the same as for DeepSeek below.
- reasoning-low/thu/KET_LUAN_validation.json says CAN_XEM ("look at it"): the rule then asked for more than 0 thinking
  tokens at low. That rule changed on 3/12; the file is kept as evidence.

## deepseek-v4.1-flash_sole-planning/ (copy of D:\TravelPlanner_retry\ket_qua_deepseek_sole)

deepseek/deepseek-v4.1-flash-1017 via OpenRouter (provider pinned to Fireworks, no fallback),
1/12/2026 (VN time). Validation set, 180 queries, sole-planning, direct strategy, original Planner and
prompt. Parser for all 360 plans: gpt-4o through GitHub Copilot, called via 9router (the API returned gpt-4o-2024-11-20).

Scores from the original eval.py (%):

| Folder | Delivery | Commonsense micro | Commonsense macro | Hard micro | Hard macro | Final |
|---|---:|---:|---:|---:|---:|---:|
| reasoning-none | 100.0 | 83.75 | 22.22 | 59.52 | 43.89 | 8.33 (15/180) |
| reasoning-high | 100.0 | 84.86 | 18.89 | 78.10 | 77.22 | 17.22 (31/180) |

- reasoning-none: thinking off, temperature 0, max_tokens 4096.
- reasoning-high: thinking effort high, temperature NOT sent, max_tokens 36,864 (4096 + 32,768 for
  thinking). No answer hit the token limit in either run.
- Other differences from the plan (parser, runner, Python version, provider) are listed in RUN_LOG.md.

Inside each reasoning-* folder:
- sole-planning/validation/generated_plan_N.json: the plan of each query; tien_do_*.log: progress logs.
- tmp/ (parser output) and submission/ (the file that was scored).
- diem_validation.txt: full output of the original eval.py (UTF-16 text).
- nguyen_van_sinh_validation.jsonl: every reply of the model verbatim (OpenRouter generation ids included),
  with the request parameters and the last 300 characters of each prompt.
- proxy_sinh_validation.jsonl, proxy_parse_validation.jsonl: one line per call (time, HTTP code, usage).
- thu/, nguyen_van_thu_*, proxy_thu_*: 3-query trial before the full run.

Only in reasoning-high:
- thu_temperature0_0112/: earlier trial with temperature 0 (queries 1, 81, 161). Query 1 looped inside
  its thinking until the token limit. Not used for any score.
- loi_fireworks_502_0112/: the two empty plans (queries 132 and 136) from a Fireworks 502 error. Both
  queries were run again and the new plans are the ones scored.
