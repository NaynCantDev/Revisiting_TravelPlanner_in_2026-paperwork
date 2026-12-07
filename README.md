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

Bản dịch tiếng Việt sát nghĩa của paper để review, cập nhật ngày 4/12/2026 theo nhánh `w/analysis-4-12` (thêm kết quả Gemini 3.8 Flash low, phần Phân tích lỗi và Conclusion). Dịch sát từng câu, giữ thứ tự câu như bản LaTeX; thuật ngữ chính giữ tiếng Anh. `[cần kết quả]` = `\needresult`, `[Mention: …]` = `\mention`, `[TBD: …]` = `\TBD`. Bảng đánh số theo PDF (Bảng 1: mô hình, Bảng 2: kết quả chính, Bảng 3: chi phí, Bảng 4: tỉ lệ trượt từng ràng buộc). Bản LaTeX tiếng Anh là bản chính; khi bản tiếng Anh đổi thì cập nhật lại mục này.

### Revisiting TravelPlanner in 2026: How Far Have New LLMs Come in Travel Planning?
**(Nhìn lại TravelPlanner năm 2026: các LLM mới đã tiến được bao xa trong lập kế hoạch du lịch?)**

*Anonymous Authors (tác giả ẩn danh), Anonymous Institution (cơ quan ẩn danh)*

#### Tóm tắt (Abstract)

TravelPlanner là một benchmark về lập kế hoạch du lịch trong thế giới thực. Trong benchmark này, các language agent phải thỏa mãn cả nhu cầu của người dùng (hard constraints) lẫn các ràng buộc thường thức ngầm định (commonsense constraints).
Khi benchmark được công bố, GPT-4-Turbo chỉ đạt final pass rate 0,6% ở chế độ two-stage và 4,4% ở chế độ sole-planning trên tập validation [Xie et al., 2024].
Các mô hình ngôn ngữ lớn (LLM) mới hơn cho phép điều chỉnh mức suy luận (reasoning level). Tuy nhiên, các kết quả sole-planning mà chúng tôi tìm được chỉ bao gồm các mô hình đời trước, và chưa nghiên cứu nào chúng tôi đã xem so sánh các mức suy luận của cùng một mô hình trên final pass rate đầu-cuối (end-to-end).
Chúng tôi đánh giá lại Gemini 3.8 Flash, GPT-6 Sol và DeepSeek-V4.1-Flash ở chế độ sole-planning với chiến lược Direct trên 180 truy vấn validation. Mỗi mô hình được chạy ở một mức suy luận thấp (low) và một mức cao (high), và mọi kế hoạch được chấm bằng evaluator chính thức cùng một parser cố định duy nhất.
`[Mention: Đã chạy đến nay (RUN_LOG.md, 4/12): DeepSeek-V4.1-Flash low và high, Gemini 3.8 Flash low. Giữ danh sách mô hình khớp với các lượt chạy đã hoàn thành.]`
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
`[Mention: Đã chạy đến nay (RUN_LOG.md, 4/12): DeepSeek-V4.1-Flash low và high, Gemini 3.8 Flash low. Giữ danh sách mô hình khớp với các lượt chạy đã hoàn thành.]`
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
Kế hoạch được sinh bằng module sole-planning chưa chỉnh sửa của repo chính thức (commit `98f73a4`). Phần duy nhất chúng tôi thêm vào là một vòng lặp gửi truy vấn song song và một proxy chuyển tiếp từng yêu cầu tới API của mô hình; cả hai nằm ngoài mã nguồn của benchmark.
Mỗi mô hình và mức suy luận được chạy một lần trên cả 180 truy vấn.

Mã gốc đặt temperature bằng 0 và giới hạn output ở 4.096 token.
Reasoning token được tính vào giới hạn này¹. Vì vậy, khi mô hình có thể suy luận, chúng tôi nâng giới hạn lên nhưng vẫn cắt phần trả lời hiển thị ở 4.096 token, đếm bằng tokenizer `cl100k_base`.
Giới hạn là 36.864 token (4.096 cộng 32.768 cho phần suy luận) với DeepSeek-V4.1-Flash ở mức cao, và 65.536 token ở cả hai mức của Gemini 3.8 Flash. Con số 65.536 là độ dài output tối đa của Gemini 3.8 Flash².
DeepSeek-V4.1-Flash ở mức thấp, khi suy luận bị tắt, giữ nguyên giới hạn gốc.
Không phản hồi nào chạm tới giới hạn token của nó, và không câu trả lời hiển thị nào bị cắt.
Temperature bằng 0 chỉ được dùng cho DeepSeek-V4.1-Flash ở mức thấp.
Google ghi rằng Gemini 3.8 Flash bỏ qua tham số này, nên chúng tôi không gửi nó.
DeepSeek ghi rằng chế độ thinking của họ không hỗ trợ tham số này³. Ngoài ra, trong một lượt thử ba truy vấn với temperature bằng 0, mức cao đã suy luận liên tục ở một truy vấn cho tới khi chạm giới hạn token.
Do đó, hai mức của DeepSeek-V4.1-Flash khác nhau về temperature và ngân sách token chứ không chỉ về reasoning effort.
`[Mention: GPT-6 Sol chưa chạy. E (3/12): không nhà cung cấp nào nhận temperature; ở effort none, giá trị 0 được chấp nhận nhưng không có tác dụng. Bổ sung giới hạn và temperature của nó vào đây sau khi chạy.]`

> ¹ https://openrouter.ai/docs/guides/best-practices/reasoning-tokens, truy cập 2/12/2026.
> ² https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/guides/gemini-3-8-flash, truy cập 3/12/2026.
> ³ https://api-docs.deepseek.com/guides/thinking_mode, truy cập 2/12/2026.

##### 3.2. Mô hình và mức suy luận (Models and Reasoning Levels)
Chúng tôi đánh giá ba mô hình gần đây, mỗi mô hình ở hai mức suy luận (Bảng 1).
Với mỗi mô hình, mức thấp là thiết lập suy luận thấp nhất mà API chấp nhận, và mức cao là thiết lập có tên *high*.
Với Gemini 3.8 Flash, thinking level *minimal* không được hỗ trợ, nên mức thấp là *low*⁴.
Với GPT-6 Sol, mức thấp là reasoning effort *none*⁵.
`[Mention: GPT-6 Sol chưa chạy (RUN_LOG.md, 4/12): kiểm tra model ID, đường gọi và thiết lập suy luận thực tế được áp dụng khi E báo về.]`
Gemini 3.8 Flash và DeepSeek-V4.1-Flash được gọi qua gateway OpenRouter. Mỗi mô hình được ghim vào một nhà cung cấp duy nhất, lần lượt là Google AI Studio và Fireworks, và không được chuyển sang nhà cung cấp khác.
Với Gemini 3.8 Flash, OpenRouter ánh xạ mức reasoning effort được yêu cầu sang thinking level của Gemini.
Ở mức thấp, Gemini 3.8 Flash chỉ sinh reasoning token cho một trong 180 truy vấn (1.017 token), nên trên thực tế mô hình đã lập kế hoạch mà không suy luận.
DeepSeek-V4.1-Flash ở mức thấp đặt reasoning effort là *none*, tức tắt hẳn suy luận, và ở mức cao đặt là *high*.
Vì các thiết lập này không tương đương nhau giữa các nhà cung cấp, chúng tôi so sánh hai mức trong từng mô hình chứ không so giữa các mô hình, và dùng thống nhất thuật ngữ suy luận *low* và *high* trong toàn bài.
`[Mention: DeepSeek-V4-Pro là tùy chọn và chưa chạy; bỏ các dòng của nó nếu không chạy.]`

> ⁴ https://ai.google.dev/gemini-api/docs/generate-content/thinking, truy cập 30/11/2026.
> ⁵ https://developers.openai.com/api/docs/models/gpt-6-sol, truy cập 30/11/2026.

**Bảng 1.** Mô hình và thiết lập suy luận. Định danh (identifier) là định danh do API trả về lúc chạy. Cả hai mô hình đều được gọi qua OpenRouter; định danh được ghi không kèm tiền tố nhà cung cấp. DeepSeek-V4.1-Flash được chạy ngày 1/12/2026 (nhà cung cấp: Fireworks), Gemini 3.8 Flash (low) ngày 4/12/2026 (nhà cung cấp: Google AI Studio); ngày chạy khác: `[cần kết quả]`. Temperature và giới hạn output được nêu ở Mục 3.1. *Được OpenRouter ánh xạ sang thinking level của Gemini.

| Mô hình | Định danh API | Tham số | Low | High |
|---|---|---|:-:|:-:|
| Gemini 3.8 Flash | `gemini-3.8-flash` | reasoning effort* | low | high |
| GPT-6 Sol | `[cần kết quả]` | `reasoning.effort` | none | high |
| DeepSeek-V4.1-Flash | `deepseek-v4.1-flash-1017` | reasoning effort | none | high |
| DeepSeek-V4-Pro | `[cần kết quả]` | tùy chọn, chưa chạy | | |

##### 3.3. Parse và chấm điểm (Parsing and Evaluation)
Các mô hình viết kế hoạch bằng ngôn ngữ tự nhiên.
Giống pipeline gốc, một LLM parser chuyển mỗi kế hoạch sang định dạng có cấu trúc mà evaluator yêu cầu, rồi script đánh giá chính thức kiểm tra kế hoạch đã có cấu trúc đó.
Nghiên cứu gốc dùng GPT-4-Turbo làm parser [Xie et al., 2024], nhưng snapshot mô hình này (`gpt-4-1106-preview`) đã bị ngừng phục vụ từ ngày 23/10/2026⁶.
Vì vậy chúng tôi dùng GPT-4o (`gpt-4o-2024-11-20`) với temperature bằng 0 và prompt chuyển đổi gốc.
`[Mention: Parser được gọi qua API GitHub Copilot thông qua một gateway bên thứ ba (RUN_LOG, sửa 3/12). Kiểm tra của E: độ dài prompt API báo về trừ đi số token tự đếm là hằng số 2.011 ở cả 540 lời gọi parser. Một mức chênh không đổi loại trừ được nội dung thay đổi theo từng truy vấn, nhưng không loại trừ được một đoạn chữ cố định do gateway thêm vào; cần thống nhất cách viết và có nêu tên đường gọi hay không.]`
`[Mention: Đã xác nhận cùng parser cho Gemini low (RUN_LOG, 4/12); xác nhận cho GPT-6 Sol sau khi chạy.]`
Cả 540 kế hoạch đã chấm đến nay (360 của DeepSeek-V4.1-Flash và 180 của Gemini 3.8 Flash) đều được parse không lỗi, và không cần sửa tay.
Hai lời gọi ở mức cao bị lỗi từ phía nhà cung cấp; cả hai truy vấn được chạy lại và kế hoạch mới là kế hoạch được chấm.

> ⁶ https://developers.openai.com/api/docs/deprecations, truy cập 2/12/2026.

##### 3.4. Các chỉ số (Metrics)
Chúng tôi báo cáo sáu chỉ số của benchmark gốc [Xie et al., 2024].
*Delivery rate* là tỉ lệ truy vấn mà đầu ra sau parse là một kế hoạch không rỗng.
*Commonsense pass rate* và *hard constraint pass rate* đều được báo cáo ở hai dạng: micro pass rate là tỉ lệ ràng buộc đạt trên tổng số ràng buộc được kiểm tra, còn macro pass rate là tỉ lệ kế hoạch đạt mọi ràng buộc thuộc loại đó.
Các phép kiểm commonsense bao gồm tám khía cạnh; hard constraints là các nhu cầu người dùng nêu trong truy vấn.
*Final pass rate* (FPR) là tỉ lệ kế hoạch thỏa mọi commonsense và hard constraint, và là chỉ số chính của chúng tôi.
Để trả lời RQ2, chúng tôi còn ghi lại số token input, output và reasoning trả về kèm mỗi phản hồi, cùng chi phí bị tính cho mỗi lời gọi.
`[Mention: Gemini 3.8 Flash được tính tiền theo giá ưu đãi của Google (0,75/3,75 USD cho mỗi triệu token input/output, áp dụng đến 31/12/2026; RUN_LOG / table2_cost.csv). Thống nhất giữ chi phí bị tính thực tế hay báo thêm giá niêm yết chuẩn.]`

##### 3.5. Kết quả (Results)

**Bảng 2.** Kết quả sole-planning (%) trên tập validation của TravelPlanner (180 truy vấn) với chiến lược Direct. Dòng GPT-4-Turbo lấy từ Bảng 3 của [Xie et al., 2024]. Cột Commonsense và Hard cho micro và macro pass rate; cột Final là final pass rate.

| Mô hình | Suy luận | Delivery | CS Micro | CS Macro | Hard Micro | Hard Macro | Final |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|
| GPT-4-Turbo (2024) [Xie et al., 2024] | – | 100,0 | 80,4 | 17,2 | 47,1 | 22,2 | 4,4 |
| Gemini 3.8 Flash | low | 100,0 | 93,5 | 57,8 | 65,2 | 40,6 | 27,2 |
| Gemini 3.8 Flash | high | `[cần kết quả]` | | | | | |
| GPT-6 Sol | low | `[cần kết quả]` | | | | | |
| GPT-6 Sol | high | `[cần kết quả]` | | | | | |
| DeepSeek-V4.1-Flash | low | 100,0 | 83,8 | 22,2 | 59,5 | 43,9 | 8,3 |
| DeepSeek-V4.1-Flash | high | 100,0 | 84,9 | 18,9 | 78,1 | 77,2 | 17,2 |
| DeepSeek-V4-Pro | low | `[cần kết quả]` (tùy chọn) | | | | | |
| DeepSeek-V4-Pro | high | `[cần kết quả]` (tùy chọn) | | | | | |

**RQ1: Tiến bộ kể từ năm 2024.**
Bảng 2 so sánh mọi cấu hình với GPT-4-Turbo theo cùng giao thức sole-planning.
Mọi cấu hình đã chạy đến nay đều giao được kế hoạch cho mọi truy vấn và đều vượt mức 4,4% của GPT-4-Turbo [Xie et al., 2024].
Gemini 3.8 Flash ở mức thấp đạt final pass rate cao nhất, 27,2% (49 trên 180 truy vấn), dù mô hình chỉ suy luận ở đúng một truy vấn.
DeepSeek-V4.1-Flash đạt 8,3% ở mức thấp và 17,2% ở mức cao (15 và 31 truy vấn).
`[cần kết quả]`: Gemini 3.8 Flash high và GPT-6 Sol.
Hình 1 tách final pass rate theo mức độ khó.
Gemini 3.8 Flash ở mức thấp đạt 24 trên 60 truy vấn easy, 16 truy vấn medium và 9 truy vấn hard; DeepSeek-V4.1-Flash đạt 8, 3 và 4 ở mức thấp và 13, 9 và 9 ở mức cao.
Với cả hai mô hình, pass rate cao nhất ở các truy vấn easy.

**Hình 1.** Final pass rate trên tập validation của TravelPlanner theo mức độ khó (60 truy vấn mỗi mức); số trên đầu cột là số truy vấn đạt. `[cần kết quả]`: Gemini 3.8 Flash high và GPT-6 Sol.

**RQ2: Tác động của mức suy luận.**
Với DeepSeek-V4.1-Flash, chuyển từ mức thấp lên mức cao nâng final pass rate thêm 8,9 điểm.
Mức tăng chủ yếu đến từ hard constraints: macro pass rate của chúng tăng từ 43,9% lên 77,2%, trong khi commonsense macro pass rate giảm từ 22,2% xuống 18,9% (Bảng 2).
Ở mức cao, mô hình sinh trung bình 7.878 reasoning token mỗi truy vấn, và chi phí mỗi truy vấn tăng từ 0,0020 USD lên 0,0115 USD, tức khoảng 5,9 lần (Bảng 3).
`[cần kết quả]`: thay đổi về final pass rate và chi phí của Gemini 3.8 Flash và GPT-6 Sol.

**Bảng 3.** Số token và chi phí trung bình mỗi truy vấn cho bước sinh kế hoạch (không tính lời gọi parser). Cột Output chỉ đếm token của câu trả lời hiển thị; reasoning token được tính tiền như output token. Chi phí là số tiền bị tính cho mỗi lời gọi, đơn vị USD.

| Mô hình | Suy luận | Token input | Token output | Token reasoning | USD/truy vấn |
|---|---|:-:|:-:|:-:|:-:|
| Gemini 3.8 Flash | low | 7.322 | 458 | 6 | 0,0072 |
| Gemini 3.8 Flash | high | `[cần kết quả]` | | | |
| GPT-6 Sol | low | `[cần kết quả]` | | | |
| GPT-6 Sol | high | `[cần kết quả]` | | | |
| DeepSeek-V4.1-Flash | low | 6.095 | 558 | 0 | 0,0020 |
| DeepSeek-V4.1-Flash | high | 6.121 | 556 | 7.878 | 0,0115 |
| DeepSeek-V4-Pro | low | `[cần kết quả]` (tùy chọn) | | | |
| DeepSeek-V4-Pro | high | `[cần kết quả]` (tùy chọn) | | | |

##### 3.6. Phân tích lỗi (Error Analysis)
Để trả lời RQ3, Bảng 4 liệt kê tần suất mỗi ràng buộc bị vi phạm.
Evaluator chính thức chỉ kiểm tra hard constraints của một kế hoạch nếu kế hoạch đó qua được phép kiểm *Within Sandbox* và *Complete Information*. Vì vậy tỉ lệ của hard constraints được tính trên các kế hoạch đã được kiểm tra.

**Bảng 4.** Tỉ lệ trượt của từng ràng buộc (%), số kế hoạch trượt ghi trong ngoặc. Commonsense constraints được tính trên cả 180 kế hoạch; hard constraints chỉ tính trên các kế hoạch mà evaluator có kiểm tra, không tính các truy vấn mà ràng buộc không áp dụng. Chỉ hiển thị các cấu hình đã chạy.

| Loại | Ràng buộc | Gemini low | DeepSeek low | DeepSeek high |
|---|---|:-:|:-:|:-:|
| Hard | Budget | 49,7 (73) | 32,0 (47) | 2,8 (4) |
| | Room Rule | 4,8 (3) | 55,2 (32) | 3,3 (2) |
| | Room Type | 0,0 (0) | 8,9 (5) | 0,0 (0) |
| | Cuisine | 2,4 (1) | 22,0 (9) | 0,0 (0) |
| | Transportation | 0,0 (0) | 6,8 (3) | 0,0 (0) |
| Commonsense | Within Sandbox | 17,8 (32) | 17,2 (31) | 19,4 (35) |
| | Complete Information | 0,6 (1) | 1,7 (3) | 0,0 (0) |
| | Within Current City | 0,0 (0) | 0,0 (0) | 2,2 (4) |
| | Reasonable City Route | 0,0 (0) | 0,6 (1) | 5,0 (9) |
| | Diverse Restaurants | 0,6 (1) | 22,2 (40) | 66,1 (119) |
| | Diverse Attractions | 0,0 (0) | 0,0 (0) | 1,1 (2) |
| | Non-conf. Transportation | 10,6 (19) | 28,9 (52) | 25,6 (46) |
| | Minimum Nights Stay | 22,8 (41) | 59,4 (107) | 1,7 (3) |

**Hard constraints.**
Ngân sách (budget) là hard constraint bị vi phạm ở nhiều kế hoạch nhất với Gemini 3.8 Flash ở mức thấp (73 kế hoạch, 49,7% số kế hoạch được kiểm tra) và với DeepSeek-V4.1-Flash ở mức cao (4 kế hoạch).
Ở mức thấp, DeepSeek-V4.1-Flash vi phạm ngân sách ở 47 kế hoạch và quy định phòng (room rule) ở 32 kế hoạch, tức 55,2% số kế hoạch được kiểm tra có quy định phòng.
Với suy luận cao, DeepSeek-V4.1-Flash gần như loại bỏ vi phạm ở mọi hard constraint: vi phạm ngân sách giảm từ 47 xuống 4 kế hoạch, và vi phạm quy định phòng giảm từ 32 xuống 2.

**Commonsense constraints.**
Ở mức thấp, vi phạm commonsense thường gặp nhất của cả hai mô hình là *Minimum Nights Stay* (59,4% với DeepSeek-V4.1-Flash, 22,8% với Gemini 3.8 Flash). Ràng buộc này yêu cầu mỗi chỗ ở phải được đặt ít nhất bằng số đêm tối thiểu của nó.
Xie et al. [2024] mô tả ràng buộc này và ràng buộc ngân sách là các ràng buộc toàn cục (global constraints), đòi hỏi phải lập kế hoạch cho cả chuyến đi như một tổng thể.
Với suy luận cao, DeepSeek-V4.1-Flash chỉ vi phạm *Minimum Nights Stay* ở 3 kế hoạch, nhưng lặp lại nhà hàng (*Diverse Restaurants*) ở 66,1% số kế hoạch, so với 22,2% ở mức thấp.
Điều này lý giải vì sao commonsense macro pass rate của mô hình giảm, dù final pass rate tăng.
*Within Sandbox*, phép kiểm phát hiện thông tin không có trong sandbox, trượt ở 17,2% đến 19,4% số kế hoạch ở cả ba cấu hình và không giảm khi suy luận cao.

**Trượt sát nút và ví dụ.**
Nhiều kế hoạch trượt chỉ vi phạm một trong các ràng buộc được kiểm tra: 93 trong 131 kế hoạch trượt của Gemini 3.8 Flash (53 trong số đó chỉ trượt ngân sách), và 95 trong 149 kế hoạch trượt của DeepSeek-V4.1-Flash ở mức cao (69 trong số đó chỉ trượt *Diverse Restaurants*).
Với DeepSeek-V4.1-Flash, 27 truy vấn chỉ đạt ở mức cao, 11 truy vấn chỉ đạt ở mức thấp, và 4 truy vấn đạt ở cả hai mức.
Trong 10 trên 11 truy vấn chỉ đạt ở mức thấp, kế hoạch ở mức cao lặp lại một nhà hàng.
Ví dụ, với chuyến đi ba ngày một mình từ Detroit đến San Diego có ngân sách 3.000 USD, kế hoạch ở mức thấp tốn 3.126 USD, còn kế hoạch ở mức cao nằm trong ngân sách (2.925 USD) nhưng phục vụ cùng một nhà hàng hai lần.
`[cần kết quả]`: Gemini 3.8 Flash high và GPT-6 Sol; so sánh từng cặp cho Gemini.

---

#### 4. Kết luận (Conclusion)
Chúng tôi đã đánh giá lại các LLM gần đây trên TravelPlanner theo giao thức sole-planning gốc, với chiến lược Direct và evaluator chính thức.
Về RQ1, mọi cấu hình đã chạy đến nay đều vượt mức 4,4% của GPT-4-Turbo năm 2024. Cấu hình tốt nhất là Gemini 3.8 Flash ở mức thấp, đạt final pass rate 27,2%, nhưng vẫn thất bại ở gần ba trên bốn truy vấn validation.
`[cần kết quả]`: Gemini 3.8 Flash high và GPT-6 Sol.
Về RQ2, mức cao làm final pass rate của DeepSeek-V4.1-Flash tăng khoảng gấp đôi (từ 8,3% lên 17,2%) với chi phí mỗi truy vấn khoảng gấp 5,9 lần, và mức tăng tập trung ở hard constraints.
`[cần kết quả]`: Gemini 3.8 Flash và GPT-6 Sol.
Về RQ3, ngân sách và quy tắc số đêm tối thiểu, cả hai đều đòi hỏi lập kế hoạch cho cả chuyến đi như một tổng thể, vẫn là nguồn lỗi chính ở mức thấp. Suy luận cao loại bỏ phần lớn các vi phạm này với DeepSeek-V4.1-Flash nhưng khiến mô hình lặp lại nhà hàng. Tỉ lệ kế hoạch nhắc tới thông tin không có trong sandbox giữ ở mức 17–19% ở mọi cấu hình.
Nhiều kế hoạch trượt chỉ vi phạm một ràng buộc, điều này gợi ý rằng một bước kiểm tra đơn giản trên kế hoạch cuối có thể cứu được một phần trong số đó.
`[Mention: Câu cuối là diễn giải (chưa kiểm chứng); giữ làm hướng mở hoặc bỏ.]`

**Hạn chế (Limitations).**
Nghiên cứu của chúng tôi có một số hạn chế.
Thứ nhất, chúng tôi chỉ đánh giá chế độ sole-planning. Chế độ này đưa cho mô hình toàn bộ thông tin tham chiếu, nên không kiểm tra khả năng thu thập thông tin bằng công cụ.
Thứ hai, chúng tôi chỉ dùng 180 truy vấn validation. Với cỡ mẫu này, khoảng tin cậy 95% của một final pass rate quanh 17% rộng khoảng ±5,5 điểm, nên các chênh lệch nhỏ giữa các cấu hình cần được đọc thận trọng.
Thứ ba, mỗi cấu hình chỉ chạy một lần, và ở mức cao temperature được để theo mặc định của nhà cung cấp, nên chạy lại có thể cho kết quả khác.
Thứ tư, parser khác với parser dùng năm 2024 vì mô hình gốc không còn được phục vụ (Mục 3.3). Điều này có thể ảnh hưởng đến việc so sánh với baseline năm 2024.
Thứ năm, các mô hình được gọi qua một API gateway, DeepSeek-V4.1-Flash được một nhà cung cấp bên thứ ba phục vụ, và hai mức low, high của DeepSeek-V4.1-Flash còn khác nhau về temperature và ngân sách token (Mục 3.1).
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
