# RUN_LOG (phía E)

Sole-planning, strategy direct, tập validation (180 câu). Code gốc TravelPlanner, commit `98f73a461676cec96ee24eaf28476e6a0e5bf91e`, không sửa file nào trong repo. Các script E thêm nằm ngoài repo, ở `D:\TravelPlanner_retry\scripts\`.

## deepseek-v4-flash_low

Tên model trong code là `deepseek-v4.1-flash-reasoning-none`.

- **Ngày chạy:** 1/12/2026, 01:55–01:57 giờ VN. Chạy thử 3 câu (1, 81, 161) lúc 01:46.
- **Model ID:**
  - Gửi lên: `deepseek/deepseek-v4.1-flash-1017`, qua OpenRouter, ghim nhà cung cấp Fireworks, không cho chuyển nhà cung cấp khác.
  - API trả về: `deepseek/deepseek-v4.1-flash-1017`, nhà cung cấp Fireworks.
- **Tham số:** `reasoning: {"effort": "none"}`, temperature=0, max_tokens=4096. Mỗi câu 1 lời gọi, chạy 10 luồng.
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

## gemini-3.8-flash_low / gemini-3.8-flash_high

Chưa chạy.

## gpt-6-sol_low / gpt-6-sol_high

Chưa chạy.
