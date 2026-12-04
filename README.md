# Revisiting TravelPlanner in 2026 — paper workspace

LaTeX sources for a short paper that re-evaluates recent LLMs on the TravelPlanner benchmark (sole-planning mode, Direct strategy, validation set). **Status: draft.**

## Structure

| Path | Content |
|---|---|
| `main.tex` | Entry point (`llncs` class, anonymous submission) |
| `sections/` | Abstract, Introduction, Related Work, Experiments, Conclusion |
| `tables/` | Tables (to be generated from `results/` once results are available) |
| `refs.bib` | Bibliography (entries copied from official sources) |
| `results/` | Experiment outputs handed over by the experiment side |
| `.claude/skills/academic-humanizer/` | Editing skill (MIT, from `AIScientists-Dev/academic-humanizer`) |

## Build

`llncs.cls` and `splncs04.bst` are not included. Open the Overleaf template
"Springer Nature Lecture Notes in Computer Science" and upload these sources, or copy the two files from the template next to `main.tex`, then run `latexmk -pdf main.tex`.

Placeholders: `\needresult` (red) marks numbers that must come from `results/`; `\mention{...}` (blue) marks sentences that still need verification; `\TBD{...}` marks unwritten parts.

## Workflow

Work on a personal branch and open a pull request into `main`; do not commit directly to `main`.

## Vietnamese meaning

Bản dịch tiếng Việt sát nghĩa của paper để review, dịch từ `main` tại commit `7e0086e` (đã gồm PR #2), ngày 4/12/2026. Dịch sát từng câu, giữ thứ tự câu như bản LaTeX; thuật ngữ chính giữ tiếng Anh. `[cần kết quả]` = `\needresult`, `[Mention: …]` = `\mention`, `[TBD: …]` = `\TBD`. Bảng đánh số theo PDF (Bảng 1: mô hình, Bảng 2: kết quả chính, Bảng 3: chi phí). Bản LaTeX tiếng Anh là bản chính; khi bản tiếng Anh đổi thì cập nhật lại mục này.

### Revisiting TravelPlanner in 2026: How Far Have New LLMs Come in Travel Planning?
**(Nhìn lại TravelPlanner năm 2026: các LLM mới đã tiến được bao xa trong lập kế hoạch du lịch?)**

*Anonymous Authors (tác giả ẩn danh), Anonymous Institution (cơ quan ẩn danh)*

#### Tóm tắt (Abstract)

TravelPlanner là một benchmark về lập kế hoạch du lịch trong thế giới thực. Trong benchmark này, các language agent phải thỏa mãn cả nhu cầu của người dùng (hard constraints) lẫn các ràng buộc thường thức ngầm định (commonsense constraints).
Khi benchmark được công bố, GPT-4-Turbo chỉ đạt final pass rate 0,6% ở chế độ two-stage và 4,4% ở chế độ sole-planning trên tập validation [Xie et al., 2024].
Các mô hình ngôn ngữ lớn (LLM) mới hơn cho phép điều chỉnh mức suy luận (reasoning level). Tuy nhiên, các kết quả sole-planning mà chúng tôi tìm được chỉ bao gồm các mô hình đời trước, và chưa nghiên cứu nào chúng tôi đã xem so sánh các mức suy luận của cùng một mô hình trên final pass rate đầu-cuối (end-to-end).
Chúng tôi đánh giá lại Gemini 3.8 Flash, GPT-6 Sol và DeepSeek-V4.1-Flash ở chế độ sole-planning với chiến lược Direct trên 180 truy vấn validation. Mỗi mô hình được chạy ở một mức suy luận thấp (low) và một mức cao (high), và mọi kế hoạch được chấm bằng evaluator chính thức cùng một parser cố định duy nhất.
`[Mention: Mới chạy DeepSeek-V4.1-Flash (RUN_LOG.md, 2/12); giữ danh sách mô hình khớp với các lượt chạy đã hoàn thành.]`
Cấu hình tốt nhất đạt final pass rate `[cần kết quả]`%, so với 4,4% năm 2024.
Chuyển từ mức suy luận thấp sang cao làm final pass rate thay đổi `[cần kết quả]` điểm, trong khi dùng số token mỗi truy vấn gấp `[cần kết quả]` lần.
Phần lớn các lỗi còn lại liên quan đến các ràng buộc `[cần kết quả]`.
Các kết quả này cho thấy các LLM hiện nay thu hẹp được bao nhiêu khoảng cách ban đầu khi toàn bộ thông tin cần thiết được đưa trực tiếp cho mô hình.
`[Mention: Câu S5 (thông điệp) là placeholder; chỉ hoàn thiện sau khi có kết quả.]`
Chúng tôi công bố mã nguồn và kết quả từng truy vấn để hỗ trợ việc tái lập.

**Từ khóa (Keywords):** TravelPlanner · LLM agents · Planning · Reasoning effort · Benchmark re-evaluation

---

#### 1. Giới thiệu (Introduction)

Lập kế hoạch cho một chuyến đi nhiều ngày đòi hỏi agent phải thu thập thông tin về phương tiện di chuyển, chỗ ở, ăn uống và điểm tham quan, rồi kết hợp chúng thành một lịch trình tôn trọng cả nhu cầu mà người đi đã nêu lẫn các quy tắc thường thức ngầm định.
TravelPlanner [Xie et al., 2024] biến bối cảnh này thành một benchmark cho language agent.
Benchmark cung cấp một sandbox với các công cụ (tools) trên gần bốn triệu bản ghi dữ liệu và 1.225 truy vấn được tuyển chọn kèm kế hoạch tham chiếu. Trong đó 180 truy vấn tạo thành tập validation và 1.000 truy vấn tạo thành tập test.
Mỗi kế hoạch được kiểm tra theo nhu cầu của người dùng, gọi là hard constraints, và theo các commonsense constraints.

Đánh giá gốc cho thấy nhiệm vụ này vượt xa khả năng của các language agent thời đó.
Ở chế độ two-stage, nơi agent phải tự thu thập thông tin bằng công cụ trước, GPT-4-Turbo chỉ tạo được kế hoạch thỏa mọi ràng buộc cho 0,6% truy vấn validation [Xie et al., 2024].
Vì vậy các tác giả còn đưa ra chế độ sole-planning. Chế độ này cung cấp trực tiếp thông tin cần thiết cho agent và loại bỏ nhu cầu gọi công cụ.
Ngay cả ở chế độ đã được đơn giản hóa này, GPT-4-Turbo với chiến lược Direct cũng chỉ đạt final pass rate 4,4% [Xie et al., 2024].

Từ đó đến nay, các nhà cung cấp LLM đã ra mắt những mô hình mà lượng suy luận nội bộ (internal reasoning) có thể đặt được lúc suy luận (inference time), ví dụ qua một thinking level hoặc một tham số reasoning effort.
Các mô hình này là ứng viên tự nhiên cho một nhiệm vụ đòi hỏi theo dõi nhiều ràng buộc tương tác với nhau.
`[Mention: Lập luận của tác giả, chưa có nguồn hỗ trợ; bổ sung trích dẫn hoặc viết lại thành động lực (quyết định 30/11: giữ kèm mention).]`
Tuy nhiên, các kết quả sole-planning mà chúng tôi tìm được chỉ bao gồm các mô hình đời trước như o1-preview và DeepSeek-R1 [Hao et al., 2025; Lu et al., 2025], và không nghiên cứu nào chúng tôi đã xem so sánh các mức suy luận của cùng một mô hình trên final pass rate end-to-end (Mục 2).
Thiếu các kết quả như vậy thì không rõ riêng các mô hình mới đã thu hẹp được bao nhiêu khoảng cách ban đầu, khi không có solver bên ngoài [Hao et al., 2025], critic [Gundawar et al., 2024] hay huấn luyện riêng cho nhiệm vụ [Zhu et al., 2025].

Bài báo này đánh giá lại các LLM gần đây trên TravelPlanner theo đúng giao thức sole-planning gốc.
Chúng tôi chạy Gemini 3.8 Flash, GPT-6 Sol và DeepSeek-V4.1-Flash, mỗi mô hình ở một mức suy luận thấp và một mức cao, trên 180 truy vấn validation với chiến lược Direct. Mọi kế hoạch được chấm bằng evaluator chính thức cùng một parser cố định duy nhất.
`[Mention: Mới chạy DeepSeek-V4.1-Flash (RUN_LOG.md, 2/12); giữ danh sách mô hình khớp với các lượt chạy đã hoàn thành.]`
Chúng tôi trả lời ba câu hỏi nghiên cứu:
- **RQ1:** Các LLM hiện nay đạt final pass rate bao nhiêu, so với GPT-4-Turbo năm 2024 trong cùng cấu hình?
- **RQ2:** Mức suy luận cao cải thiện bao nhiêu so với mức thấp, và tốn thêm bao nhiêu token và tiền?
- **RQ3:** Các LLM hiện nay vẫn vi phạm ràng buộc nào thường xuyên nhất: commonsense hay hard constraint, và đặc biệt là ràng buộc ngân sách (budget)?

Đóng góp của chúng tôi như sau.
(1) Chúng tôi báo cáo kết quả sole-planning cập nhật cho `[cần kết quả]` cấu hình mô hình trên tập validation của TravelPlanner, đặt cạnh các baseline năm 2024 (Bảng 2).
(2) Chúng tôi định lượng tác động của mức suy luận lên cả final pass rate lẫn chi phí mỗi truy vấn (Bảng 3).
(3) Chúng tôi phân tích những ràng buộc nào vẫn là nguồn lỗi chính (Mục 3.6).
(4) Chúng tôi công bố mã nguồn và kết quả từng truy vấn.
`[Mention: Link mã nguồn phải được ẩn danh khi nộp review (ví dụ anonymous.4open.science).]`

Phần còn lại của bài được tổ chức như sau.
Mục 2 điểm lại các công trình liên quan, Mục 3 mô tả thiết lập thực nghiệm và kết quả, và Mục 4 kết luận.

---

#### 2. Các công trình liên quan (Related Work)

##### 2.1. Benchmark TravelPlanner
TravelPlanner [Xie et al., 2024] đánh giá language agent ở hai chế độ.
Ở chế độ two-stage, agent thu thập thông tin bằng công cụ rồi mới viết kế hoạch. Ở chế độ sole-planning, thông tin cần thiết được đưa sẵn cho agent và chỉ bước lập kế hoạch được đánh giá.
Trong nghiên cứu gốc, final pass rate tốt nhất trên tập validation là 0,6% ở chế độ two-stage và 4,4% ở chế độ sole-planning, cả hai đều do GPT-4-Turbo đạt được [Xie et al., 2024].

##### 2.2. Cải thiện khả năng lập kế hoạch bằng thành phần bên ngoài hoặc huấn luyện
Một số nghiên cứu tiếp theo nâng pass rate bằng cách thêm các thành phần bao quanh LLM.
Hao et al. [2025] để LLM dịch truy vấn thành một bài toán thỏa mãn ràng buộc (constraint satisfaction problem), được giải bằng một SMT solver, và báo cáo success rate 93,9% trên TravelPlanner.
Gundawar et al. [2024] áp dụng framework LLM-Modulo, trong đó các critic kiểm tra từng kế hoạch ứng viên và trả phản hồi cho LLM. Ở chế độ sole-planning trên tập validation, cách này nâng final pass rate của GPT-4-Turbo từ 4,4% lên 20,6%.
Lu et al. [2025] chia truy vấn thành các nhiệm vụ con được lập kế hoạch song song rồi gộp lại, cũng trong bối cảnh sole-planning.
Thay vì thêm thành phần bên ngoài, Zhu et al. [2025] huấn luyện các mô hình nhỏ hơn bằng agentic reinforcement learning. Planner-R1 của họ đạt final pass rate 56,9% trên bảng xếp hạng test (test leaderboard) trong bối cảnh dùng công cụ (tool-use).
Các phương pháp này thay đổi hệ thống bao quanh mô hình, nên kết quả của chúng không cho thấy bản thân các mô hình nền đã tiến bộ bao nhiêu.

##### 2.3. Các đánh giá trên mô hình mới hơn
Đến nay, các mô hình mới hơn chủ yếu chỉ được báo cáo như baseline trong các nghiên cứu nói trên.
Khi được cung cấp đủ mọi thông tin cần thiết, OpenAI o1-preview tìm được kế hoạch hợp lệ trong 10% trường hợp [Hao et al., 2025], và DeepSeek-R1 với chiến lược Direct đạt final pass rate 17,8% trên tập validation [Lu et al., 2025].
Trong bối cảnh dùng công cụ trên test leaderboard, GPT-5 và o3, cả hai đều với reasoning effort cao, đạt lần lượt 21,2% và 11,3% [Zhu et al., 2025].
Zhang et al. [2026] theo một hướng khác: họ đánh giá riêng từng năng lực con như trích xuất ràng buộc, sinh kế hoạch và sửa lỗi, có cung cấp cho mô hình ngữ cảnh trung gian chuẩn (oracle). Ở nhiệm vụ sinh kế hoạch với TravelPlanner, mô hình tốt nhất là Gemini 3 Pro thành công trong 43% trường hợp.
Không nghiên cứu nào trong số này đánh giá các mô hình được xét trong bài này, và không nghiên cứu nào so sánh các mức suy luận khác nhau của cùng một mô hình trên final pass rate end-to-end.
Nghiên cứu của chúng tôi lấp khoảng trống này theo giao thức sole-planning gốc.

---

#### 3. Đánh giá thực nghiệm (Experimental Evaluation)

##### 3.1. Thiết lập (Setup)
Chúng tôi dùng dữ liệu và mã nguồn chính thức của TravelPlanner [Xie et al., 2024].
Mọi thực nghiệm chạy trên tập validation, gồm 180 truy vấn: 20 truy vấn cho mỗi tổ hợp độ dài chuyến đi (3, 5 hoặc 7 ngày) và mức độ khó (easy, medium hoặc hard) [Xie et al., 2024].
Truy vấn easy chủ yếu bị ràng buộc bởi ngân sách cho một người đi.
Truy vấn medium thêm một hard constraint nữa về ẩm thực (cuisine), loại phòng (room type) hoặc quy định phòng (room rule), và có từ hai đến tám người đi.
Truy vấn hard có thêm yêu cầu về phương tiện di chuyển và chứa ba hard constraint [Xie et al., 2024].

Chúng tôi theo chế độ sole-planning, trong đó thông tin tham chiếu (reference information) đã thu thập cho mỗi truy vấn được đưa cho mô hình cùng với truy vấn, nên không cần gọi công cụ.
Chúng tôi dùng chiến lược Direct với planner prompt gốc của benchmark, để prompt giống hệt với các baseline sole-planning năm 2024.
Kế hoạch được sinh bằng module sole-planning chưa chỉnh sửa của repo chính thức (commit `98f73a4`). Phần duy nhất chúng tôi thêm vào là một vòng lặp gửi truy vấn song song và một proxy chuyển tiếp từng yêu cầu tới API của mô hình, và cả hai nằm ngoài mã nguồn của benchmark.
Mỗi mô hình và mức suy luận được chạy một lần trên cả 180 truy vấn.

Mã gốc đặt temperature bằng 0 và giới hạn output ở 4.096 token.
Chúng tôi giữ nguyên cả hai thiết lập này ở mức suy luận thấp.
Ở mức cao, reasoning token được tính vào giới hạn output¹. Vì vậy, với DeepSeek-V4.1-Flash, chúng tôi cộng thêm 32.768 token cho phần suy luận vào giới hạn gốc (tổng cộng 36.864 token), trong khi phần trả lời hiển thị vẫn bị cắt ở 4.096 token.
Không phản hồi nào ở cả hai mức chạm tới giới hạn token của nó.
Ở mức cao, chúng tôi không đặt temperature: DeepSeek ghi rằng chế độ thinking của họ không hỗ trợ tham số này², và trong một lượt thử ba truy vấn với temperature bằng 0, mô hình đã suy luận liên tục ở một truy vấn cho tới khi chạm giới hạn token.
Do đó, hai mức của DeepSeek-V4.1-Flash khác nhau về temperature và ngân sách token chứ không chỉ về reasoning effort.
`[Mention: Chờ các lượt chạy đủ (RUN_LOG, lượt thử Gemini 3/12; trả lời của E 3/12): Gemini 3.8 Flash bỏ qua temperature (Google) và dùng giới hạn 65.536 token ở cả hai mức, và cho 0 reasoning token ở mức low trên 3 truy vấn thử; với GPT-6 Sol không nhà cung cấp nào nhận temperature, và ở effort none giá trị 0 được chấp nhận nhưng không có tác dụng. Khái quát lại đoạn này sau khi chạy.]`

> ¹ https://openrouter.ai/docs/guides/best-practices/reasoning-tokens, truy cập 2/12/2026.
> ² https://api-docs.deepseek.com/guides/thinking_mode, truy cập 2/12/2026.

##### 3.2. Mô hình và mức suy luận (Models and Reasoning Levels)
Chúng tôi đánh giá ba mô hình gần đây, mỗi mô hình ở hai mức suy luận (Bảng 1).
Với mỗi mô hình, mức thấp là thiết lập suy luận thấp nhất mà API chấp nhận, và mức cao là thiết lập có tên *high*.
Với Gemini 3.8 Flash, thinking level *minimal* không được hỗ trợ, nên mức thấp là *low*³.
Với GPT-6 Sol, mức thấp là reasoning effort *none*⁴.
`[Mention: Gemini 3.8 Flash và GPT-6 Sol chưa chạy (RUN_LOG.md, 2/12): kiểm tra model ID, đường gọi và thiết lập suy luận thực tế được áp dụng khi E báo về.]`
DeepSeek-V4.1-Flash được gọi qua gateway OpenRouter, với Fireworks là nhà cung cấp duy nhất được phép.
Mức thấp của nó đặt reasoning effort là *none*, tức tắt hẳn suy luận, và mức cao đặt effort là *high*.
Vì các thiết lập này không tương đương nhau giữa các nhà cung cấp, chúng tôi so sánh hai mức trong từng mô hình chứ không so giữa các mô hình, và dùng thống nhất thuật ngữ suy luận *low* và *high* trong toàn bài.
`[Mention: DeepSeek-V4-Pro là tùy chọn và chưa chạy; bỏ các dòng của nó nếu không chạy.]`

> ³ https://ai.google.dev/gemini-api/docs/generate-content/thinking, truy cập 30/11/2026.
> ⁴ https://developers.openai.com/api/docs/models/gpt-6-sol, truy cập 30/11/2026.

**Bảng 1.** Mô hình và thiết lập suy luận. Định danh (identifier) là định danh do API trả về lúc chạy. DeepSeek-V4.1-Flash được chạy ngày 1/12/2026 qua OpenRouter (nhà cung cấp: Fireworks); ngày chạy của các mô hình khác: `[cần kết quả]`. Temperature và giới hạn output được nêu ở Mục 3.1. *Được OpenRouter ánh xạ sang thinking level của Gemini.

| Mô hình | Định danh API | Tham số | Low | High |
|---|---|---|:-:|:-:|
| Gemini 3.8 Flash | `[cần kết quả]` | reasoning effort* | low | high |
| GPT-6 Sol | `[cần kết quả]` | `reasoning.effort` | none | high |
| DeepSeek-V4.1-Flash | `deepseek-v4.1-flash-1017` | reasoning effort | none | high |
| DeepSeek-V4-Pro | `[cần kết quả]` | tùy chọn, chưa chạy | | |

##### 3.3. Parse và chấm điểm (Parsing and Evaluation)
Các mô hình viết kế hoạch bằng ngôn ngữ tự nhiên.
Giống pipeline gốc, một LLM parser chuyển mỗi kế hoạch sang định dạng có cấu trúc mà evaluator yêu cầu, rồi script đánh giá chính thức kiểm tra kế hoạch đã có cấu trúc đó.
Nghiên cứu gốc dùng GPT-4-Turbo làm parser [Xie et al., 2024], nhưng snapshot mô hình này (`gpt-4-1106-preview`) đã bị ngừng phục vụ từ ngày 23/10/2026⁵.
Vì vậy chúng tôi dùng GPT-4o (`gpt-4o-2024-11-20`) với temperature bằng 0 và prompt chuyển đổi gốc.
`[Mention: Parser được gọi qua API GitHub Copilot thông qua một gateway bên thứ ba (RUN_LOG, sửa 3/12). Chỉ giữ cụm "prompt chuyển đổi gốc" nếu kiểm tra của E (file kế hoạch, Bước 3b) cho thấy gateway không thêm gì vào prompt; quyết định có nêu tên đường gọi hay không.]`
`[Mention: Xác nhận với E rằng các lượt chạy Gemini và GPT dùng cùng parser.]`
Cả 360 kế hoạch của DeepSeek-V4.1-Flash đều được parse không lỗi, và không cần sửa tay.
Hai lời gọi ở mức cao bị lỗi từ phía nhà cung cấp; cả hai truy vấn được chạy lại và kế hoạch mới là kế hoạch được chấm.

> ⁵ https://developers.openai.com/api/docs/deprecations, truy cập 2/12/2026.

##### 3.4. Các chỉ số (Metrics)
Chúng tôi báo cáo sáu chỉ số của benchmark gốc [Xie et al., 2024].
*Delivery rate* là tỉ lệ truy vấn mà đầu ra sau parse là một kế hoạch không rỗng, đúng định dạng mong đợi.
*Commonsense pass rate* và *hard constraint pass rate* đều được báo cáo ở hai dạng: micro pass rate là tỉ lệ ràng buộc đạt trên tổng số ràng buộc được kiểm tra, còn macro pass rate là tỉ lệ kế hoạch đạt mọi ràng buộc thuộc loại đó.
Các phép kiểm commonsense bao gồm tám khía cạnh; hard constraints là các nhu cầu người dùng nêu trong truy vấn.
*Final pass rate* (FPR) là tỉ lệ kế hoạch thỏa mọi commonsense và hard constraint, và là chỉ số chính của chúng tôi.
Để trả lời RQ2, chúng tôi còn ghi lại số token input, output và reasoning trả về kèm mỗi phản hồi, cùng chi phí bị tính cho mỗi lời gọi.
`[Mention: Cách tính giá cho Gemini và GPT (chi phí bị tính thực tế hay giá niêm yết, giá ưu đãi của Gemini đến 31/12/2026) sẽ thống nhất khi chạy các mô hình đó.]`

##### 3.5. Kết quả (Results)

**Bảng 2.** Kết quả sole-planning (%) trên tập validation của TravelPlanner (180 truy vấn) với chiến lược Direct. Dòng GPT-4-Turbo lấy từ Bảng 3 của [Xie et al., 2024]. Cột Commonsense và Hard cho micro và macro pass rate; cột Final là final pass rate.

| Mô hình | Suy luận | Delivery | CS Micro | CS Macro | Hard Micro | Hard Macro | Final |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|
| GPT-4-Turbo (2024) [Xie et al., 2024] | – | 100,0 | 80,4 | 17,2 | 47,1 | 22,2 | 4,4 |
| Gemini 3.8 Flash | low | `[cần kết quả]` | | | | | |
| Gemini 3.8 Flash | high | `[cần kết quả]` | | | | | |
| GPT-6 Sol | low | `[cần kết quả]` | | | | | |
| GPT-6 Sol | high | `[cần kết quả]` | | | | | |
| DeepSeek-V4.1-Flash | low | 100,0 | 83,8 | 22,2 | 59,5 | 43,9 | 8,3 |
| DeepSeek-V4.1-Flash | high | 100,0 | 84,9 | 18,9 | 78,1 | 77,2 | 17,2 |
| DeepSeek-V4-Pro | low | `[cần kết quả]` (tùy chọn) | | | | | |
| DeepSeek-V4-Pro | high | `[cần kết quả]` (tùy chọn) | | | | | |

**RQ1: Tiến bộ kể từ năm 2024.**
Bảng 2 so sánh mọi cấu hình với GPT-4-Turbo theo cùng giao thức sole-planning.
DeepSeek-V4.1-Flash giao được kế hoạch cho mọi truy vấn và đạt final pass rate 8,3% ở mức thấp và 17,2% ở mức cao (15 và 31 trên 180 truy vấn), so với 4,4% của GPT-4-Turbo [Xie et al., 2024].
`[cần kết quả]`: Gemini 3.8 Flash và GPT-6 Sol; cấu hình tốt nhất nói chung.
Hình 1 tách final pass rate theo mức độ khó.
Ở mức cao, DeepSeek-V4.1-Flash đạt 13 trên 60 truy vấn easy và 9 truy vấn ở mỗi nhóm medium và hard, so với 8, 3 và 4 ở mức thấp.

**Hình 1.** Final pass rate trên tập validation của TravelPlanner theo mức độ khó (60 truy vấn mỗi mức); số trên đầu cột là số truy vấn đạt. `[cần kết quả]`: Gemini 3.8 Flash và GPT-6 Sol.
*(Hình hiện tại là bản của E, mới có DeepSeek.)*

**RQ2: Tác động của mức suy luận.**
Với DeepSeek-V4.1-Flash, chuyển từ mức thấp lên mức cao nâng final pass rate thêm 8,9 điểm.
Mức tăng chủ yếu đến từ hard constraints: macro pass rate của chúng tăng từ 43,9% lên 77,2%, trong khi commonsense macro pass rate giảm từ 22,2% xuống 18,9% (Bảng 2).
Ở mức cao, mô hình sinh trung bình 7.878 reasoning token mỗi truy vấn, và chi phí mỗi truy vấn tăng từ 0,0020 USD lên 0,0115 USD, tức khoảng 5,9 lần (Bảng 3).
`[cần kết quả]`: thay đổi về final pass rate và chi phí của Gemini 3.8 Flash và GPT-6 Sol.

**Bảng 3.** Số token và chi phí trung bình mỗi truy vấn cho bước sinh kế hoạch (không tính lời gọi parser). Cột Output chỉ đếm token của câu trả lời hiển thị; reasoning token được tính tiền như output token. Chi phí là số tiền bị tính cho mỗi lời gọi, đơn vị USD.

| Mô hình | Suy luận | Token input | Token output | Token reasoning | USD/truy vấn |
|---|---|:-:|:-:|:-:|:-:|
| Gemini 3.8 Flash | low | `[cần kết quả]` | | | |
| Gemini 3.8 Flash | high | `[cần kết quả]` | | | |
| GPT-6 Sol | low | `[cần kết quả]` | | | |
| GPT-6 Sol | high | `[cần kết quả]` | | | |
| DeepSeek-V4.1-Flash | low | 6.095 | 558 | 0 | 0,0020 |
| DeepSeek-V4.1-Flash | high | 6.121 | 556 | 7.878 | 0,0115 |
| DeepSeek-V4-Pro | low | `[cần kết quả]` (tùy chọn) | | | |
| DeepSeek-V4-Pro | high | `[cần kết quả]` (tùy chọn) | | | |

##### 3.6. Phân tích lỗi (Error Analysis)
`[TBD: RQ3: các ràng buộc bị vi phạm nhiều nhất theo từng cấu hình (commonsense hay hard, đặc biệt là budget); 2–3 kế hoạch sai; so sánh mức low và high.]`

---

#### 4. Kết luận (Conclusion)
Chúng tôi đã đánh giá lại các LLM gần đây trên TravelPlanner theo giao thức sole-planning gốc, với chiến lược Direct và evaluator chính thức.
Về RQ1, DeepSeek-V4.1-Flash đạt final pass rate 17,2% ở mức suy luận cao, so với 4,4% của GPT-4-Turbo năm 2024, nhưng vẫn thất bại ở hơn bốn trên năm truy vấn validation.
`[cần kết quả]`: Gemini 3.8 Flash và GPT-6 Sol.
Về RQ2, mức cao làm final pass rate của DeepSeek-V4.1-Flash tăng khoảng gấp đôi (từ 8,3% lên 17,2%) với chi phí mỗi truy vấn khoảng gấp 5,9 lần, và mức tăng tập trung ở hard constraints.
`[cần kết quả]`: Gemini 3.8 Flash và GPT-6 Sol.
Về RQ3, `[TBD: các loại lỗi chính từ phần phân tích lỗi (Mục 3.6), dự kiến làm ngày 3–4/12]`.

**Hạn chế (Limitations).**
Nghiên cứu của chúng tôi có một số hạn chế.
Thứ nhất, chúng tôi chỉ đánh giá chế độ sole-planning. Chế độ này đưa cho mô hình toàn bộ thông tin tham chiếu, nên không kiểm tra khả năng thu thập thông tin bằng công cụ.
Thứ hai, chúng tôi chỉ dùng 180 truy vấn validation. Với cỡ mẫu này, khoảng tin cậy 95% của một final pass rate quanh 17% rộng khoảng ±5,5 điểm, nên các chênh lệch nhỏ giữa các cấu hình cần được đọc thận trọng.
Thứ ba, mỗi cấu hình chỉ chạy một lần, và ở mức cao temperature được để theo mặc định của nhà cung cấp, nên chạy lại có thể cho kết quả khác.
Thứ tư, parser khác với parser dùng năm 2024 vì mô hình gốc không còn được phục vụ (Mục 3.3). Điều này có thể ảnh hưởng đến việc so sánh với baseline năm 2024.
Thứ năm, DeepSeek-V4.1-Flash được một nhà cung cấp bên thứ ba phục vụ qua một API gateway, và hai mức low, high của nó còn khác nhau về temperature và ngân sách token (Mục 3.1).
`[Mention: Rà lại danh sách này khi chạy xong Gemini và GPT; bổ sung mọi điểm sai khác được ghi trong RUN_LOG.md.]`

**Hướng nghiên cứu tiếp theo (Future work).**
Hướng tiếp theo gồm đánh giá cùng các mô hình này ở chế độ two-stage, nơi chúng phải tự thu thập thông tin bằng công cụ; nộp kết quả trên tập test lên bảng xếp hạng chính thức; và mở rộng so sánh sang nhiều mô hình hơn.

---

#### Lời cảm ơn (Acknowledgements)
Các tác giả đã dùng Claude (Anthropic), một mô hình ngôn ngữ lớn, để soạn thảo và biên tập văn bản của bài báo này và để đối chiếu các con số được báo cáo với các file kết quả.
Các tác giả đã rà soát toàn bộ nội dung, con số và tài liệu tham khảo, và chịu hoàn toàn trách nhiệm về bài báo.
`[Mention: Tác giả xác nhận câu chữ và quyết định có nêu phiên bản mô hình hay không.]`

#### Công bố xung đột lợi ích (Disclosure of Interests)
Các tác giả không có xung đột lợi ích nào cần công bố liên quan đến nội dung của bài báo này.
`[Mention: Tác giả xác nhận (câu mặc định của template).]`

#### Tài liệu tham khảo (giữ nguyên, không dịch)
- Xie et al., 2024. TravelPlanner: A Benchmark for Real-World Planning with Language Agents. ICML 2024 (PMLR 235).
- Hao et al., 2025. Large Language Models Can Solve Real-World Planning Rigorously with Formal Verification Tools. NAACL 2025.
- Gundawar et al., 2024. Robust Planning with LLM-Modulo Framework: Case Study in Travel Planning. arXiv:2405.20625.
- Zhu et al., 2025. Planner-R1: Reward Shaping Enables Efficient Agentic RL with Smaller LLMs. arXiv:2509.25779.
- Lu et al., 2025. Decompose, Plan in Parallel, and Merge: A Novel Paradigm for Large Language Models based Planning with Multiple Constraints. arXiv:2506.02683.
- Zhang et al., 2026. Revisiting the Travel Planning Capabilities of Large Language Models. arXiv:2605.03308.
