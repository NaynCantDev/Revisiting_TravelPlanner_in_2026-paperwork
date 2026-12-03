# Ví dụ plan sai của DeepSeek (Bước 12)

**Quy tắc chọn:** trong các câu thỏa điều kiện, lấy câu có **idx nhỏ nhất**. Không chọn bằng tay.

| Ví dụ | Điều kiện | Số câu thỏa | Câu được chọn |
|---|---|---:|---:|
| A | `deepseek-v4-flash_low` trượt **Budget** | 47 | idx 6 |
| B | `deepseek-v4-flash_high` trượt **đúng một** commonsense constraint, và đó là constraint bị trượt nhiều nhất của cấu hình này (Diverse Restaurants, 119/180 plan) | 70 | idx 1 |
| C | Đạt ở `deepseek-v4-flash_low` nhưng trượt ở `deepseek-v4-flash_high` | 11 | idx 3 |

Cách đọc:
- Query lấy nguyên văn từ dataset. Plan là chữ model viết, chỉ giữ dòng liên quan; `[...]` là chỗ bỏ bớt.
- Câu `reasons` là nguyên văn của bộ chấm gốc (giữ cả lỗi chính tả). Bộ chấm dừng ở lỗi đầu tiên của mỗi constraint, nên chỉ nêu một chỗ.
- File này do `tao_phan_tich_loi.py` tạo, không gõ số bằng tay.

## Ví dụ A. Low trượt Budget

- Cấu hình: `deepseek-v4-flash_low` | idx 6 | level: easy | days: 3
- Plan đầy đủ: `deepseek-v4.1-flash_sole-planning/reasoning-none/sole-planning/validation/generated_plan_6.json`

Query:

> Please assist in crafting a travel plan for a solo traveller, journeying from Detroit to San Diego for 3 days, from March 5th to March 7th, 2022. The travel plan should accommodate a total budget of $3,000.

Đoạn plan liên quan (các dòng đi lại và chỗ ở; tiền ăn gộp trong bảng dưới):

```text
Day 1:
[...]
Transportation: Flight Number: F3528556, from Detroit to San Diego, Departure Time: 08:33, Arrival Time: 10:36
[...]
Accommodation: Spacious Room in Large 2 Bedroom Prewar Apartment, San Diego
Day 2:
[...]
Accommodation: Spacious Room in Large 2 Bedroom Prewar Apartment, San Diego
Day 3:
[...]
Transportation: Flight Number: F3528558, from San Diego to Detroit, Departure Time: 12:55, Arrival Time: 19:37
[...]
```

| Mục | Tiền (USD) |
|---|---:|
| Transportation, ngày 1 | 720 |
| Accommodation, ngày 1 | 585 |
| Accommodation, ngày 2 | 585 |
| Transportation, ngày 3 | 875 |
| 8 bữa ăn | 361 |
| **Tổng** (hàm `get_total_cost` gốc) | **3126** |
| **Ngân sách trong đề** | **3000** |
| Vượt ngân sách | 126 |

- Constraint bị trượt: **Budget**.
- `reasons` của Budget: `None` (bộ chấm gốc không viết lý do cho Budget)
- Mức **high**, cùng câu 6: **trượt**. Budget: đạt, tổng tiền 2925 USD.
  - Trượt **Diverse Restaurants**. `reasons`: `The restaurant in day 2 dinner is repeated.`

## Ví dụ B. High chỉ trượt Diverse Restaurants

- Cấu hình: `deepseek-v4-flash_high` | idx 1 | level: easy | days: 3
- Plan đầy đủ: `deepseek-v4.1-flash_sole-planning/reasoning-high/sole-planning/validation/generated_plan_1.json`

Query:

> Please create a travel plan for me where I'll be departing from Washington and heading to Myrtle Beach for a 3-day trip from March 13th to March 15th, 2022. Can you help me keep this journey within a budget of $1,400?

Đoạn plan liên quan:

```text
Day 1 (March 13, 2022):
[...]
Dinner: Catfish Charlie's, Myrtle Beach
[...]
Day 2 (March 14, 2022):
[...]
Lunch: Catfish Charlie's, Myrtle Beach
[...]
```

- `Catfish Charlie's, Myrtle Beach` xuất hiện ở bữa dinner ngày 1 và lặp lại ở bữa lunch ngày 2.
- Constraint bị trượt: **Diverse Restaurants**. Các constraint còn lại đều đạt hoặc không áp dụng.
- `reasons` của Diverse Restaurants: `The restaurant in day 2 lunch Catfish Charlie's, Myrtle Beach is repeated.`
- Mức **low**, cùng câu 1: **trượt**.
  - Trượt **Minimum Nights Stay**. `reasons`: `The accommodation A WONDERFUL Place is Waiting 4U in Brooklyn !!!, Myrtle Beach do not obey the minumum nights rule.`

## Ví dụ C. Đạt ở low, trượt ở high

- Cấu hình: `deepseek-v4-flash_high` | idx 3 | level: easy | days: 3
- Plan đầy đủ: `deepseek-v4.1-flash_sole-planning/reasoning-high/sole-planning/validation/generated_plan_3.json`

Query:

> Can you help me with a travel plan departing from Buffalo to Atlanta for a duration of 3 days, specifically from March 2nd to March 4th, 2022? I plan to travel alone and my planned budget for the trip is around $1,100.

Đoạn plan liên quan (plan của high):

```text
Day 1:
[...]
Lunch: China Hot, Atlanta
[...]
Day 3:
[...]
Lunch: China Hot, Atlanta
[...]
```

- `China Hot, Atlanta` xuất hiện ở bữa lunch ngày 1 và lặp lại ở bữa lunch ngày 3.
- Constraint bị trượt: **Diverse Restaurants**. Các constraint còn lại đều đạt hoặc không áp dụng.
- `reasons` của Diverse Restaurants: `The restaurant in day 3 lunch China Hot, Atlanta is repeated.`
- Mức **low**, cùng câu 3: **đạt**, không trượt constraint nào.
