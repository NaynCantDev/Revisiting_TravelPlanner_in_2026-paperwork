# gemini-4-hydrogen_sole-planning_antigravity/

**Outside the plan.** Two runs of Gemini 4 Hydrogen (thinking high) in sole-planning mode, direct strategy, on the
validation set (180 queries). Both were made on 9/12/2026 through 9router -> Antigravity, not through OpenRouter as the
plan asks. They are not in table1, table2, fig1 or RUN_LOG.md, and W has not yet decided whether to use them.

## Route, and how it differs from the plan

- Model `ag/gemini-4-hydrogen-high` of 9router 0.5.128 (provider antigravity). The API returned the model name
  `gemini-4-hydrogen` in 180/180 calls of run1. Antigravity gives no version id.
- 9router adds an 89-token system prompt ("You are Antigravity Agent, ...") to every request. Check (kiem_prompt_ag.py):
  for queries 1, 2, 3, 90 and 180 of run2, Gemini API countTokens of (original prompt + that system prompt) equals
  the prompt tokens Antigravity reported.
- Temperature is not applied. 9router removes temperature, top_p and top_k for gemini-4 models, and the Gemini API
  documentation says that from Gemini 3.6 Flash on the API ignores these parameters. Two runs under the same
  conditions therefore differ by a few queries.
- max_tokens: Antigravity does not count thinking against it. In run2 (max_tokens 4096, as in the original code)
  147/180 calls thought more than 4,096 tokens and no answer was cut.
- No per-call cost (Antigravity quota). Token counts come from 9router's database (tokens_9router_db.csv), because the
  usage that 9router returns to the client adds 2,000 prompt tokens that were never sent.
- Parser: the same as for the other runs, gpt-4o through GitHub Copilot via 9router (`gh/gpt-4o`), temperature 0.
  The API returned gpt-4o-2024-11-20 in 180/180 calls of each run, and every parse log line has the query number.
- Others cannot rerun it as is: it needs a personal Antigravity account, and Antigravity changes its model list
  without notice (it dropped Gemini 3.8 Flash on 30/11/2026).
- As for every run here, these are validation-set scores, and we cannot rule out that the model saw
  TravelPlanner-like data in training.

## The two runs

| Folder | How | Plans (VN time) | Threads | max_tokens sent | Parse (VN time) |
|---|---|---|---:|---|---|
| run1_proxy_3_threads/ | chay_gemini_ag_sole.ps1: chay_sole_song_song.py (original sole_planning.py module) through our proxy proxy_9router_sole.py, which drops temperature | 9/12/2026 17:17-17:46 | 3 | 65,536; the answer is still cut at 4096 tokens as in the original code (none was cut) | 17:46-17:50 |
| run2_original_code/ | chay_nhu_bai_goc.ps1: the README command of the original code (sole_planning.py), calling 9router directly, no proxy of ours | 9/12/2026 19:34-20:58 | 1 | 4096 (original code; it sends temperature 0, which 9router removes) | 20:57-21:01 |

Run2 was made to check that the run1 score does not come from our scripts.

## Scores from the original eval.py (%)

| Run | Delivery | Commonsense micro | Commonsense macro | Hard micro | Hard macro | Final |
|---|---:|---:|---:|---:|---:|---:|
| run1 | 100.0 | 99.17 | 93.33 | 97.86 | 97.78 | 92.22 (166/180) |
| run2 | 100.0 | 99.51 | 96.11 | 99.29 | 98.89 | 95.00 (171/180) |

- By level (easy / medium / hard, 60 queries each): run1 57 / 56 / 53, run2 58 / 58 / 55.
- Same query, run1 vs run2: 163 pass in both, 3 only in run1 (80, 139, 164), 8 only in run2 (44, 78, 109, 110, 121,
  123, 128, 132), 6 in neither. Exact McNemar test p ≈ 0.23, so the 5-query gap is within sampling noise.
- The 6 queries failed in both runs fail the same constraint in both: 43 and 56 (easy, 7 days) Non-conf.
  Transportation, 77 and 126 Diverse Restaurants, 124 Budget, 180 Room Rule and Room Type.
- Failed constraints (number of queries):
  - run1: Diverse Restaurants 8, Non-conf. Transportation 2, Within Sandbox 2, Budget 1, Room Rule 1, Room Type 1;
  - run2: Diverse Restaurants 5, Non-conf. Transportation 2, Budget 1, Room Rule 1, Room Type 1.

Tokens per call, from 9router's database (the prompt includes the 89-token system prompt):

| Run | Calls | Prompt (mean) | Thinking (mean / max) | Answer (mean / max) | Calls thinking > 4,096 |
|---|---:|---:|---:|---:|---:|
| run1 | 180 | 7,401.6 | 6,407.4 / 17,720 | 452.9 / 734 | 149 |
| run2 | 180 | 7,401.6 | 6,387.4 / 16,420 | 451.5 / 726 | 147 |

All 361 hydrogen rows in the database (the 8/12 trial on query 1 and 2 x 180 calls) have status ok and the same
9router connection.

## Files

- per_query_run1.jsonl, per_query_run2.jsonl: one line per query, same format as ../per_query_*.jsonl (model_name is
  the run). Made with the original scoring functions; every count matches eval.py.
- compare_runs.csv: per query, pass or fail in each run and the failed constraints.
- tokens_9router_db.csv: one row per hydrogen call in 9router's database: UTC time, status, prompt, thinking and answer
  tokens, first 8 characters of 9router's connection id. No key and no account name.
- run1_proxy_3_threads/: copy of D:\TravelPlanner_retry\ket_qua_gemini_ag_sole\gemini-4-hydrogen\reasoning-high.
  - Same layout as ../gemini-3.8-flash_sole-planning/reasoning-*: plans, tmp/, submission/, diem_validation.txt
    (UTF-16), proxy logs and the verbatim log of every reply.
  - thu/, nguyen_van_thu_*, proxy_thu_* and proxy_parse_thu_*: the 1-query trial (query 1) of 8/12/2026.
- run2_original_code/: copy of D:\TravelPlanner_retry\ket_qua_nhu_bai_goc\tp-gemini-4-hydrogen-high\20261209_193407.
  - validation/generated_plan_N.json, tmp/, submission/, diem_validation.txt (UTF-8).
  - log_1..3_*.txt: the output of each step; proxy_parse*: the parse log.
  - LENH_DA_CHAY.txt: the commands run, with times and exit codes (keys masked).
- Every byte of both run folders is as written by the runs.

The scripts are on the private repo lmd962006/report_changes, folder `rti2026_scripts/` of branch
`deepseek-v4.1-flash`: chay_gemini_ag_sole.ps1, proxy_9router_sole.py and bao_cao_gemini_ag.py (run1),
chay_nhu_bai_goc.ps1 (run2), tao_ket_qua_hydrogen.py (the files above) and kiem_prompt_ag.py (the system prompt check).
