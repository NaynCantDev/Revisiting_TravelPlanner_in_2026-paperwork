# RUN_LOG (phía E)

Sole-planning, strategy direct, tập validation (180 câu). Code gốc TravelPlanner, commit `98f73a461676cec96ee24eaf28476e6a0e5bf91e`, không sửa file nào trong repo. Các script E thêm nằm ngoài repo, ở `D:\TravelPlanner_retry\scripts\`.

## deepseek-v4-flash_low

Tên model trong code là `deepseek-v4.1-flash-reasoning-none`.

- **Ngày chạy:** 1/12/2026, 01:55–01:57 giờ VN. Chạy thử 3 câu (1, 81, 161) lúc 01:46.
- **Model ID:**
  - Gửi lên: `deepseek/deepseek-v4.1-flash-1017`, qua OpenRouter, ghim nhà cung cấp Fireworks, không cho chuyển nhà cung cấp khác.
  - API trả về: `deepseek/deepseek-v4.1-flash-1017`, nhà cung cấp Fireworks.
- **Tham số:** `reasoning: {"effort": "none"}`, temperature=0, max_tokens=4096. Mỗi câu 1 lời gọi, chạy 10 luồng.
  - (Thêm 6/12) Temperature 0 có được gửi ở cả 180 lời gọi: thân request nguyên văn `reasoning-none/nguyen_van_sinh_validation.jsonl` ghi `"temperature": 0.0` ở 180/180 dòng. Trong log `reasoning-none/proxy_sinh_validation.jsonl` không có trường `temperature_gui`, chỉ vì lượt này chạy trước khi trường đó được thêm vào proxy (cũng ngày 1/12, trước lượt high). Thiếu trường đó không có nghĩa là temperature không được gửi.
- **Parser:** gpt-4o của GitHub Copilot, gọi qua 9router với tên `gh/gpt-4o` (API trả về `gpt-4o-2024-11-20` ở cả 180 câu), temperature 0. Chỉ có một đường này. (Sửa 2/12: trước đây ghi nhầm là "GitHub Models"; 9router không có đường GitHub Models.)
  - Đã parse xong 180/180 câu, chia hai đợt: 120 câu lúc 09:40–09:42 và 60 câu lúc 18:28–18:29.
  - Giữa hai đợt, GitHub chặn vì hết lượt (lỗi 429), bắt đầu lúc 09:42. 09:47 là lúc script tự dừng (5 phút không có lời gọi nào thành công), không phải lúc hết bị chặn; bị chặn bao lâu thì không biết. Các câu bị chặn được parse lại ở đợt sau.
- **Commit hash của repo TravelPlanner:** 98f73a461676cec96ee24eaf28476e6a0e5bf91e
- **Số query lỗi API:** 0
- **Số query parse lỗi:** 0.
  - Không câu nào parse ra None.
  - Số ngày trong JSON khớp plan gốc ở cả 180 câu.
  - Các chuyến bay trong JSON khớp plan gốc. Câu 55 có nhắc thêm chuyến F3847879, nhưng chỉ trong đoạn model tự phân tích các phương án, plan thật không dùng nên parser bỏ qua là đúng.
- **Điểm (`combination.py` và `eval.py` gốc, chấm lúc 18:29–18:34):**

| Delivery | Commonsense micro | Commonsense macro | Hard micro | Hard macro | Final Pass |
|---:|---:|---:|---:|---:|---:|
| 100.0 | 83.75 | 22.22 | 59.52 | 43.89 | 8.33 (15/180) |
- **`format_check.py` gốc (chạy 2/12 trên file nộp):** không lỗi.
- **Tổng thời gian sinh:** 1,9 phút.
- **Tổng chi phí:** 0,3516 USD, lấy từ `usage.cost` của OpenRouter. Lượt chạy thử tốn thêm 0,0073 USD.
- **Ghi chú:**
  - 0 câu có finish_reason length.
  - 0 câu trả lời dài quá 4096 token; dài nhất 3.274 token.
  - 0 câu có prompt vượt 12.000 token; dài nhất 10.824 token.

## deepseek-v4-flash_high

Tên model trong code là `deepseek-v4.1-flash-reasoning-high`.

- **Ngày chạy:** 1/12/2026, 09:02–09:15 giờ VN. Chạy lại 2 câu lúc 09:31. Chạy thử 3 câu (1, 81, 161) lúc 08:56.
- **Model ID:** giống cấu hình low.
- **Tham số:**
  - `reasoning: {"effort": "high"}`.
  - temperature: **không gửi**, nhà cung cấp dùng giá trị mặc định (OpenRouter ghi là 1.0). Code gốc vẫn gửi 0, nhưng proxy bỏ tham số này khi bật suy nghĩ, theo tài liệu DeepSeek: chế độ suy nghĩ không dùng temperature.
  - max_tokens gửi lên 36.864, gồm 4096 của code gốc cộng 32.768 cho phần suy nghĩ. Phần trả lời vẫn bị cắt về 4096 token.
  - Mỗi câu 1 lời gọi, chạy 10 luồng.
- **Parser:** giống cấu hình low (API trả về `gpt-4o-2024-11-20` ở cả 180 câu).
  - Đã parse xong 180/180 câu, chia hai đợt: 177 câu ngày 1/12 (từ 18:39) và 3 câu ngày 2/12 (11:26).
  - Giữa hai đợt, GitHub chặn vì hết lượt (lỗi 429), bắt đầu lúc 18:42 ngày 1/12. 18:47 là lúc script tự dừng (5 phút không có lời gọi nào thành công), không phải lúc hết bị chặn; bị chặn bao lâu thì không biết.
- **Commit hash của repo TravelPlanner:** 98f73a461676cec96ee24eaf28476e6a0e5bf91e
- **Số query lỗi API:** 2, là câu 132 và câu 136.
  - Hai lời gọi gửi lúc 09:10, lỗi về lúc 09:11:53 (câu 136) và 09:12:08 (câu 132): Fireworks trả 502 Internal server error khi đang sinh dở, OpenRouter báo finish_reason "error".
  - Hai lời gọi lỗi không bị tính tiền.
  - Đã chạy lại 2 câu này và đều ra plan.
- **Số query parse lỗi:** 0. Không câu nào parse ra None. Số ngày và các chuyến bay trong JSON khớp plan gốc ở cả 180 câu.
- **Điểm (`combination.py` và `eval.py` gốc, chấm ngày 2/12, 11:26–11:33):**

| Delivery | Commonsense micro | Commonsense macro | Hard micro | Hard macro | Final Pass |
|---:|---:|---:|---:|---:|---:|
| 100.0 | 84.86 | 18.89 | 78.10 | 77.22 | 17.22 (31/180) |

- **`format_check.py` gốc (chạy 2/12 trên file nộp):** không lỗi.
- **Tổng thời gian sinh:** 13 phút, cộng 1 phút chạy lại.
- **Tổng chi phí:** 2,0622 USD, trong đó 2 câu chạy lại tốn 0,0220 USD. Lượt chạy thử tốn thêm 0,0357 USD.
- **Ghi chú:**
  - Token suy nghĩ trung bình 7.878 mỗi câu, nhiều nhất 17.134.
  - 0 câu có finish_reason length.
  - 0 câu trả lời bị cắt về 4096 token.
  - Lượt chạy thử với temperature 0 (1/12 05:58, tốn 0,0745 USD): câu 1 lặp vòng trong phần suy nghĩ tới hết 36.864 token và không có câu trả lời. Vì vậy E đổi sang không gửi temperature khi bật suy nghĩ. Lượt thử đó được lưu riêng và không dùng để tính điểm.

## Kiểm prompt của parser (Bước 3b, 3/12)

**Kết quả: hiệu luôn bằng 2.011 ở cả 720/720 lời gọi parse. Không có chữ nào bị chèn vào prompt của parser.**

- Hằng số chênh lệch 2.011; trung bình 2.011,0; lệch chuẩn 0,0. Dưới ngưỡng 2.020 của W.
- Làm đúng cách W ghi (sắp xếp danh sách token đếm được và danh sách `prompt_tokens`, rồi trừ theo thứ hạng): 720 cặp, hiệu nhỏ nhất 2.011, lớn nhất 2.011, trung bình 2.011,0, lệch chuẩn 0,0. Cùng kết quả.
- Cách kiểm: dựng lại đúng prompt parse của từng câu (câu hệ thống + prompt chuyển đổi lấy từ hàm gốc + plan), đếm token bằng tiktoken với bộ từ vựng `o200k_base`, rồi lấy `prompt_tokens` trong `proxy_parse_validation.jsonl` (chỉ các lời gọi HTTP 200) trừ đi.
- 2.011 = 2.000 (số 9router cộng ảo vào mọi câu trả lời) + 11 (khung hội thoại 2 tin nhắn của OpenAI).
- Số lời gọi đã kiểm: `gemini-3.8-flash_low` 180, `gemini-3.8-flash_high` 180, `deepseek-v4-flash_low` 180, `deepseek-v4-flash_high` 180. Từng dòng ở `parser_prompt_check.csv`.
- Log của DeepSeek không ghi số câu, nên lời gọi được ghép với câu theo độ dài câu trả lời và giờ. 356 lời gọi chỉ có một cách ghép; 4 lời gọi (câu 23, 24, 124, 125 của low) là 2 cặp cùng độ dài, xong cùng lúc nên đổi chỗ được.
- 360 lời gọi (`gemini-3.8-flash_low`, `gemini-3.8-flash_high`) có sẵn số câu trong log, không phải ghép.
- Phần không thấy được: chuyện gì xảy ra bên trong máy chủ GitHub sau khi nhận prompt.
- Từ lần parse sau, proxy ghi sẵn số câu (`idx`) vào log (`proxy_parse_ghi_idx.py`).

## Chỗ khác với Doc (CLAUDE.md), áp dụng cho 2 cấu hình DeepSeek

| Mục trong Doc | Doc yêu cầu | E đã làm |
|---|---|---|
| 4, tên cấu hình | `deepseek-v4-flash_low` / `_high` | File và khoá JSON dùng `deepseek-v4.1-flash-reasoning-none` / `-high`. Bảng đối chiếu ở đầu mỗi mục |
| 4, cách gọi model | `deepseek-v4-flash` qua api.deepseek.com | `deepseek/deepseek-v4.1-flash-1017` qua OpenRouter, nhà cung cấp Fireworks |
| 4, temperature | gửi 0 nếu API nhận | low gửi 0; high không gửi (lý do ở mục high) |
| 5, runner | viết `run_sole.py`, không dùng `sole_planning.py` | Dùng module gốc `sole_planning.py` (cùng prompt, cùng Planner), thêm vòng lặp song song và proxy ngoài repo |
| 5, giới hạn token | `MAX_OUT = 32000` | low 4096; high 36.864 (4096 + 32.768 suy nghĩ). Không câu nào bị cắt |
| 2, môi trường | conda Python 3.9 cho parse và chấm | Python 3.11.9 (venv) cho cả sinh, parse và chấm |
| 6, parser | `gpt-4-1106-preview`, hoặc một model OpenAI rẻ | `gpt-4o` của GitHub Copilot, qua 9router. `gpt-4-1106-preview` đã ngừng từ 23/10/2026 (trang deprecations của OpenAI) |
| 8, ghi log | ghi RUN_LOG trước khi chạy | RUN_LOG được viết sau khi chạy |

## Chỗ khác với Doc (CLAUDE.md), áp dụng cho Gemini

| Mục trong Doc | Doc yêu cầu | E đã làm (lượt thử) hoặc sẽ làm (180 câu) |
|---|---|---|
| 4, mức suy nghĩ | `thinking_level` minimal / high; không nhận minimal thì dùng low | `reasoning.effort` low / high qua OpenRouter. Google ghi 3.8 Flash không có minimal, gửi lên sẽ báo lỗi (https://aistudio.google.com/docs/models/gemini-3.8-flash) |
| 4, cách gọi model | gọi thẳng API Google | Qua OpenRouter, ghim Google AI Studio, không cho chuyển |
| 4, temperature | 0 nếu API nhận | Không gửi ở cả hai mức, vì Google bỏ qua tham số này |
| 5, giới hạn token | `MAX_OUT = 32000` | Lượt thử 36.864; chạy đủ 65.536 (W 3/12). Phần trả lời vẫn cắt về 4096 |
| Kế hoạch 2/12, Bước 1 điều kiện 2 | token suy nghĩ lớn hơn 0 ở cả hai mức | W đổi ngày 3/12: low được phép bằng 0, high phải cao rõ rệt so với low |

## gemini-3.8-flash_low

Tên model trong code là `gemini-3.8-flash-reasoning-low`. Log nằm ở `gemini-3.8-flash_sole-planning/reasoning-low/`.

- **Ngày chạy (giờ VN):** 4/12/2026, 09:44–09:52 (180 lời gọi). Chạy 2 luồng.
- **Đường chạy:** sole-planning, strategy direct. `chay_sole_song_song.py` gọi module gốc `tools/planner/sole_planning.py`, mỗi câu 1 lời gọi, không dùng công cụ nào.
- **Model ID:**
  - Gửi lên: `google/gemini-3.8-flash`, qua OpenRouter, ghim nhà cung cấp `google-ai-studio`, `allow_fallbacks: false`.
  - API trả về ở cả 180 lời gọi: `google/gemini-3.8-flash`, nhà cung cấp Google AI Studio.
- **Tham số:** `reasoning: {"effort": "low"}`; temperature **không gửi** (code gốc vẫn gửi 0, proxy bỏ); `max_tokens` 65.536, phần trả lời cắt về 4096 token như code gốc.
- **Parser:** gpt-4o của GitHub Copilot, gọi qua 9router với tên `gh/gpt-4o`, temperature 0. API trả về `gpt-4o-2024-11-20` ở 180 lời gọi, trên tổng 180 lời gọi thành công.
  - Log có số câu (`idx`) ở 180/180 lời gọi.
  - Parse được 180 câu: 4/12/2026, 09:56–10:00.
  - GitHub không chặn lần nào.
- **Commit hash của repo TravelPlanner:** 98f73a461676cec96ee24eaf28476e6a0e5bf91e
- **Số query lỗi API:** 0
- **Số query parse lỗi:** 0.
  - Câu có plan mà JSON rỗng: không có. Số ngày trong JSON khác plan gốc [câu, plan, JSON]: không có.
  - Chuyến bay có trong JSON mà plan không có: không có. Chuyến bay có trong plan mà JSON không có (phải xem tay): không có.
- **Điểm (`combination.py` và `eval.py` gốc):**

| Delivery | Commonsense micro | Commonsense macro | Hard micro | Hard macro | Final Pass |
|---:|---:|---:|---:|---:|---:|
| 100.0 | 93.47 | 57.78 | 65.24 | 40.56 | 27.22 (49/180) |

- **`format_check.py` gốc trên file nộp:** không lỗi (180 plan).
- **Tổng thời gian sinh:** 8,2 phút.
- **Tổng chi phí:** 1,2988 USD cho 180 lời gọi ra plan (`usage.cost` của OpenRouter).
- **Ghi chú:**
  - Token suy nghĩ trung bình 5,7 mỗi câu, nhiều nhất 1.017; 179/180 câu có 0 token suy nghĩ. Câu có suy nghĩ: 67 (1.017 token).
  - Câu chạm trần `max_tokens` (finish_reason length): không có. Câu trả lời bị cắt về 4096 token: không có; dài nhất 762 token.
  - Câu không có plan: không có. 'Max Token Length Exceeded.': không có (prompt dưới 12.000 token theo cách đếm của code gốc; prompt giống DeepSeek, dài nhất 10.824).

## gemini-3.8-flash_high

Tên model trong code là `gemini-3.8-flash-reasoning-high`. Log nằm ở `gemini-3.8-flash_sole-planning/reasoning-high/`.

- **Ngày chạy (giờ VN):** 10/12/2026, 17:52 (5 lời gọi); 10/12/2026, 18:14–19:48 (180 lời gọi). Chạy 5 luồng.
- **Đường chạy:** sole-planning, strategy direct. `chay_sole_song_song.py` gọi module gốc `tools/planner/sole_planning.py`, mỗi câu 1 lời gọi, không dùng công cụ nào.
- **Model ID:**
  - Gửi lên: `google/gemini-3.8-flash`, qua OpenRouter, ghim nhà cung cấp `google-ai-studio`, `allow_fallbacks: false`.
  - API trả về ở cả 180 lời gọi: `google/gemini-3.8-flash`, nhà cung cấp Google AI Studio.
- **Tham số:** `reasoning: {"effort": "high"}`; temperature **không gửi** (code gốc vẫn gửi 0, proxy bỏ); `max_tokens` 65.536, phần trả lời cắt về 4096 token như code gốc.
- **Parser:** gpt-4o của GitHub Copilot, gọi qua 9router với tên `gh/gpt-4o`, temperature 0. API trả về `gpt-4o-2024-11-20` ở 180 lời gọi, trên tổng 180 lời gọi thành công.
  - Log có số câu (`idx`) ở 180/180 lời gọi.
  - Parse được 180 câu: 10/12/2026, 20:59–21:02.
  - GitHub không chặn lần nào.
- **Commit hash của repo TravelPlanner:** 98f73a461676cec96ee24eaf28476e6a0e5bf91e
- **Số lời gọi lỗi API:** 5. Các câu này đã được chạy lại và đều có kết quả:
  - 2026-12-10 17:52:08: câu không rõ, HTTP 402, finish_reason None, không bị tính tiền. {"error":{"message":"This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 10666. To increase, visit ht
  - 2026-12-10 17:52:08: câu không rõ, HTTP 402, finish_reason None, không bị tính tiền. {"error":{"message":"This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 10666. To increase, visit ht
  - 2026-12-10 17:52:08: câu không rõ, HTTP 402, finish_reason None, không bị tính tiền. {"error":{"message":"This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 10666. To increase, visit ht
  - 2026-12-10 17:52:08: câu không rõ, HTTP 402, finish_reason None, không bị tính tiền. {"error":{"message":"This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 10666. To increase, visit ht
  - 2026-12-10 17:52:08: câu không rõ, HTTP 402, finish_reason None, không bị tính tiền. {"error":{"message":"This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 10666. To increase, visit ht
  - 5 lời gọi HTTP 402 ở trên: OpenRouter từ chối trước khi gọi model vì tài khoản không đủ tiền giữ chỗ cho `max_tokens`; chưa ghi plan nào, không tính tiền. Lượt được chạy lại sau khi nạp tiền. Trong bản đẩy lên GitHub, user id OpenRouter trong các thông báo lỗi này được thay bằng `[masked]`.
- **Số query parse lỗi:** 0.
  - Câu có plan mà JSON rỗng: không có. Số ngày trong JSON khác plan gốc [câu, plan, JSON]: không có.
  - Chuyến bay có trong JSON mà plan không có: không có. Chuyến bay có trong plan mà JSON không có (phải xem tay): không có.
- **Điểm (`combination.py` và `eval.py` gốc):**

| Delivery | Commonsense micro | Commonsense macro | Hard micro | Hard macro | Final Pass |
|---:|---:|---:|---:|---:|---:|
| 100.0 | 96.39 | 73.89 | 90.48 | 81.67 | 59.44 (107/180) |

- **`format_check.py` gốc trên file nộp:** không lỗi (180 plan).
- **Tổng thời gian sinh:** 0,0 + 93,8 phút.
- **Tổng chi phí:** 16,7623 USD cho 180 lời gọi ra plan (`usage.cost` của OpenRouter). Lời gọi lỗi không bị tính tiền.
- **Ghi chú:**
  - Token suy nghĩ trung bình 22.933 mỗi câu, nhiều nhất 56.571; 0/180 câu có 0 token suy nghĩ.
  - Câu chạm trần `max_tokens` (finish_reason length): không có. Câu trả lời bị cắt về 4096 token: không có; dài nhất 747 token.
  - Câu không có plan: không có. 'Max Token Length Exceeded.': không có (prompt dưới 12.000 token theo cách đếm của code gốc; prompt giống DeepSeek, dài nhất 10.824).
  - 9 câu dùng hơn 36.864 token ra (trần của lượt thử 3/12, trước khi W chốt 65.536): câu 11, 57, 73, 78, 81, 101, 103, 110, 156; nhiều nhất 56.847 token.
  - Lượt này dùng một key OpenRouter khác lượt low (key riêng của E). Model, nhà cung cấp và giá như cũ.

## gemini-3.8-flash: lượt thử 3 câu ở mỗi mức (3/12)

Lượt thử trước khi chạy đủ 180 câu. Đã chạy đủ: low, high (mục riêng ở trên). 

Tên model trong code là `gemini-3.8-flash-reasoning-low` và `gemini-3.8-flash-reasoning-high`. Log nằm ở `gemini-3.8-flash_sole-planning/` (file `*_thu_*` và thư mục `thu/`).

- **Đường chạy:** sole-planning, strategy direct, không phải two-stage. `chay_sole_song_song.py` gọi module gốc `tools/planner/sole_planning.py` (Planner và prompt gốc), mỗi câu đúng 1 lời gọi, không dùng công cụ nào. Giống DeepSeek.
- **Ngày chạy thử (giờ VN):** low 3/12/2026 01:02:34; high 3/12/2026 04:25:37.
- **Model ID:**
  - Gửi lên: `google/gemini-3.8-flash`, qua OpenRouter, ghim nhà cung cấp `google-ai-studio`, `allow_fallbacks: false`.
  - API trả về ở cả 6 lời gọi: `google/gemini-3.8-flash`, nhà cung cấp Google AI Studio, hạng `default` (không phải flex hay priority). Tên đầy đủ trong khối suy nghĩ: `google/gemini-3.8-flash-20260902|google-ai-studio`.
- **Object `reasoning`** (GET /api/v1/models, lấy 2026-12-03 16:02:48 giờ VN, file `openrouter_models_2026-12-03.json`):

```json
{"mandatory": true, "default_enabled": true, "supported_efforts": ["high", "medium", "low"], "default_effort": "medium"}
```

  - Tên chuẩn của OpenRouter: `google/gemini-3.8-flash-20260902`. Nhà cung cấp đã ghim: 0.75 / 3.75 USD mỗi triệu token vào / ra, ra tối đa 65.536 token.
- **Tham số đã gửi ở lượt thử:** low `reasoning: {"effort": "low"}`, high `reasoning: {"effort": "high"}`; `max_tokens` 36.864 ở cả hai mức, phần trả lời cắt về 4096 token như code gốc.
  - **Khi chạy đủ 180 câu: `max_tokens` 65.536 ở cả hai mức** (W 3/12), phần trả lời vẫn cắt về 4096. 65.536 = 4096 + 61.440. Câu nào chạm 65.536 thì giữ plan đó, ghi số câu vào đây, không chạy lại.
- **Temperature: không gửi ở cả hai mức.** Code gốc vẫn gửi 0, proxy bỏ (6/6 request không có temperature). Google ghi 3.8 Flash bỏ qua tham số này:
  - "These parameters are ignored by the backend" (https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/guides/gemini-3-8-flash, bản cập nhật 2026-12-01)
  - Gemini API, là đường Google AI Studio đang dùng: temperature, top_p, top_k "deprecated and ignored" (https://aistudio.google.com/docs/whats-new-gemini-3.6)
- **Từng lời gọi:**

| Mức | Câu | Token vào | Token ra (gồm suy nghĩ) | Token suy nghĩ | Khối suy nghĩ (byte) | Tiền (USD) | Giây | finish_reason | Mã OpenRouter |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| low | 1 | 4.255 | 276 | 0 | 175 | 0,00422625 | 4,23 | stop | `gen-1796234554-qUbFj8qCVeZVcg0DM8Q4` |
| low | 81 | 7.384 | 466 | 0 | 175 | 0,00728550 | 5,63 | stop | `gen-1796234554-lXkPLooR1UW4kqKKlnCd` |
| low | 161 | 10.186 | 644 | 0 | 175 | 0,01005450 | 5,99 | stop | `gen-1796234554-r8pcncFMkrw5sRGKKCNL` |
| **low** | trung bình | 7.275 | 462 | **0** | 175 | 0,00718875 | 5,28 | | |
| high | 1 | 4.255 | 22.617 | 22.339 | 89.416 | 0,08800500 | 152,36 | stop | `gen-1796246737-NIwvAqzgEgMB453VDlQa` |
| high | 81 | 7.384 | 25.417 | 24.946 | 91.622 | 0,10085175 | 160,68 | stop | `gen-1796246737-t13eCG7PugFoZOTrXYxb` |
| high | 161 | 10.186 | 20.052 | 19.469 | 74.898 | 0,08283450 | 117,91 | stop | `gen-1796246737-q1IC5UpL0RKQGsocSyKr` |
| **high** | trung bình | 7.275 | 22.695 | **22.251** | 85.312 | 0,09056375 | 143,65 | | |

  - *Khối suy nghĩ* là phần suy nghĩ Google gửi kèm câu trả lời ở dạng mã hoá (`reasoning_details`, loại `reasoning.encrypted`). Số byte đếm sau khi giải base64, chỉ tính phần trước dấu chấm (phần sau dấu chấm là nhãn OpenRouter thêm vào).
  - Ở low khối này chỉ 175 byte ở cả 3 câu; ở high là 74.898 đến 91.622 byte. Hai con số (token suy nghĩ và kích thước khối) cùng nói: low không suy nghĩ, high suy nghĩ rất dài.
- **Điều kiện của Bước 1** (W 3/12: low được phép có 0 token suy nghĩ, chỉ cần high cao rõ rệt so với low):
  - model và nhà cung cấp trả về đúng: đạt;
  - token suy nghĩ trung bình: high 22.251, low 0: đạt;
  - finish_reason stop ở 6/6 lời gọi, 0 câu trả lời rỗng, 0 câu bị cắt về 4096: đạt;
  - prompt dưới 12.000 token theo cách đếm của code gốc (dài nhất 10.824, như DeepSeek): đạt.
  - File `thu/KET_LUAN_validation.json` của low ghi `CAN_XEM` vì lúc đó điều kiện cũ đòi low lớn hơn 0. Giữ nguyên làm bằng chứng.
- **Chi phí chạy thử:** low 0,02156625 USD, high 0,27169125 USD (`usage.cost` của OpenRouter).
- **Ước tính 180 câu:** low khoảng 1,3 USD, high khoảng 13 đến 16 USD. W dự trù 1,2 và 6,5 USD.
  - 16,3 USD = trung bình 3 câu thử nhân 180.
  - 12,9 USD = như trên, nhưng tính rằng 3 câu thử nặng hơn trung bình. Với DeepSeek high, 3 câu này dùng trung bình 10.207 token suy nghĩ, cả 180 câu chỉ 7.878.
  - Chỉ dựa trên 3 câu nên có thể lệch nhiều.
- **Parser, commit:** giống DeepSeek (`gh/gpt-4o` của GitHub Copilot qua 9router; commit 98f73a461676cec96ee24eaf28476e6a0e5bf91e). Lượt thử không parse, không chấm.

## gpt-6-sol_low / gpt-6-sol_high

**Đã bỏ trước khi chạy** (Nayn quyết định 11/12): không chạy câu nào, kể cả chạy thử.

Mới kiểm trước (Bước 0.2 đến 0.4), chỉ bằng GET /models và /endpoints, lúc 2026-12-03 16:02:48 giờ VN (file `openrouter_models_2026-12-03.json`):

- Object `reasoning`:

```json
{"mandatory": false, "default_enabled": true, "supported_efforts": ["max", "xhigh", "high", "medium", "low", "none"], "default_effort": "medium"}
```

- Có mức `none`: đạt. Không bắt buộc suy nghĩ (`mandatory: false`): đạt.
- Tên gửi lên: `openai/gpt-6-sol` (tên chuẩn `openai/gpt-6-sol-20260922`). `openai/gpt-sol` không có trong danh sách: đạt.
- Nhà cung cấp sẽ ghim: `openai` (OpenAI), 2 / 10 USD mỗi triệu token vào / ra, ra tối đa 128.000 token. Các nhà khác có trong danh sách: `openai/flex`, `amazon-bedrock/global`, `azure`, `openai/fast`.
- Temperature: không nhà cung cấp nào nhận tham số này. OpenRouter tự bỏ tham số mà nhà cung cấp không nhận, không báo lỗi. Vậy nếu gửi 0 ở mức none thì cũng không có tác dụng; khi chạy phải ghi rõ điều này.
