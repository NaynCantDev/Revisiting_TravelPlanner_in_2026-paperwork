"""Chạy phần SINH của pipeline gốc TravelPlanner bằng nhiều luồng song song, có chạy tiếp.

Script này thay cho khối `if __name__ == '__main__':` ở cuối agents/tool_agents.py. File gốc KHÔNG bị sửa:
script import ReactAgent từ chính file gốc. Mỗi câu được xử lý ĐÚNG như vòng lặp gốc; các dòng chép nguyên văn
được đánh dấu [GIỐNG GỐC tool_agents.py]. Chỉ khác 4 điểm, đánh dấu [THÊM]:
  1. N luồng (mặc định 10) trong MỘT tiến trình. Mỗi luồng có một ReactAgent riêng (scratchpad, Notebook, Planner riêng)
     và lấy câu từ một hàng đợi chung. Dùng luồng thay vì nhiều tiến trình vì mỗi tiến trình phải nạp bảng flights
     (1,7 GB RAM), mà máy chỉ có 16 GB.
  2. Các bảng dữ liệu sandbox (flights, accommodations, restaurants, attractions, distance, cities) chỉ nạp MỘT lần
     và dùng chung, chỉ đọc. Các lớp này chỉ gán self.data lúc khởi tạo, không sửa khi chạy. Notebook và Planner
     không dùng chung.
  3. Chạy tiếp: câu nào đã có khoá '<model>_two-stage_results' trong generated_plan_N.json thì bỏ qua. File hỏng
     (bị tắt giữa lúc ghi) được đổi tên thành .hong_<giờ> rồi câu đó chạy lại từ đầu.
  4. Một câu bị lỗi ngoài ý muốn (exception) chỉ làm hỏng câu đó: lỗi được ghi vào log, luồng chạy câu tiếp theo, và
     lần chạy sau câu đó tự chạy lại. Code gốc thì dừng cả chương trình.

Chạy (chay_lai_goc.ps1 tự gọi, nhớ bật proxy trước):
  python -X utf8 chay_song_song.py --set_type validation --model_name travelplanner-via-gpt-4-branch
                                   --output_dir D:\\TravelPlanner_retry\\ket_qua\\two-stage --so_luong 10
  python -X utf8 chay_song_song.py ... --kiem_tra      # chỉ kiểm: nạp code, dữ liệu, 1 agent; KHÔNG gọi model
"""
import argparse
import importlib
import json
import os
import queue
import sys
import threading
import time
import traceback
from pathlib import Path

REPO = Path(r"D:\TravelPlanner_retry\TravelPlanner")
LOCK = threading.Lock()


def nap_code_goc():
    """Nạp agents/tool_agents.py như khi chạy `cd agents; python tool_agents.py` (các dòng sys.path và os.chdir ở
    đầu file gốc tính theo thư mục hiện tại)."""
    os.chdir(REPO / "agents")
    sys.path.insert(0, str(REPO / "agents"))
    import tool_agents
    return tool_agents


def dung_chung_du_lieu():
    """[THÊM 2] Instance đầu tiên của mỗi lớp nạp CSV; các instance sau dùng lại đúng các đối tượng đó."""
    for mod, cls in [("tools.flights.apis", "Flights"), ("tools.accommodations.apis", "Accommodations"),
                     ("tools.restaurants.apis", "Restaurants"), ("tools.attractions.apis", "Attractions"),
                     ("tools.googleDistanceMatrix.apis", "GoogleDistanceMatrix"), ("tools.cities.apis", "Cities")]:
        C = getattr(importlib.import_module(mod), cls)
        if getattr(C, "_dung_chung", False):
            continue
        orig, cache = C.__init__, {}

        def __init__(self, *a, __orig=orig, __cache=cache, **k):
            key = (a, tuple(sorted(k.items())))
            with LOCK:
                if key not in __cache:
                    __orig(self, *a, **k)
                    __cache[key] = dict(self.__dict__)
                else:
                    self.__dict__.update(__cache[key])
        C.__init__ = __init__
        C._dung_chung = True


def da_xong(path, key):
    """[THÊM 3] True nếu file đã có kết quả. File hỏng thì đổi tên để câu đó chạy lại từ đầu."""
    if not os.path.exists(path):
        return False
    try:
        with open(path) as f:
            return key in json.load(f)[-1]
    except Exception:
        moi = f"{path}.hong_{time.strftime('%Y%m%d_%H%M%S')}"
        os.replace(path, moi)
        print(f"[chạy tiếp] file hỏng, đã đổi tên: {moi}", flush=True)
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set_type", type=str, default="validation")                 # [GIỐNG GỐC tool_agents.py] cùng tham số
    ap.add_argument("--model_name", type=str, default="gpt-3.5-turbo-1106")       # [GIỐNG GỐC]
    ap.add_argument("--output_dir", type=str, default="./")                       # [GIỐNG GỐC]
    ap.add_argument("--so_luong", type=int, default=10)                             # [THÊM 1]
    ap.add_argument("--kiem_tra", action="store_true")                             # [THÊM] chỉ kiểm, không gọi model
    args = ap.parse_args()
    args.output_dir = os.path.abspath(args.output_dir)    # [THÊM] code gốc chdir vào agents/, nên đổi sang đường dẫn tuyệt đối

    TA = nap_code_goc()
    dung_chung_du_lieu()
    from datasets import load_dataset
    tools_list = ["notebook", "flights", "attractions", "accommodations", "restaurants", "googleDistanceMatrix", "planner", "cities"]  # [GIỐNG GỐC]
    if args.set_type == 'validation':                                                              # [GIỐNG GỐC]
        query_data_list = load_dataset('osunlp/TravelPlanner', 'validation')['validation']         # [GIỐNG GỐC]
    elif args.set_type == 'test':                                                                  # [GIỐNG GỐC]
        query_data_list = load_dataset('osunlp/TravelPlanner', 'test')['test']                     # [GIỐNG GỐC]
    numbers = [i for i in range(1, len(query_data_list) + 1)]                                      # [GIỐNG GỐC]

    out_dir = os.path.join(f'{args.output_dir}/{args.set_type}')
    os.makedirs(out_dir, exist_ok=True)                    # [THÊM] tạo trước một lần, để các luồng không tranh nhau tạo
    key = f'{args.model_name}_two-stage_results'
    con_lai = [n for n in numbers if not da_xong(os.path.join(f'{args.output_dir}/{args.set_type}/generated_plan_{n}.json'), key)]
    print(f"[chạy tiếp] tập {args.set_type}: {len(numbers)} câu, đã xong {len(numbers) - len(con_lai)}, còn {len(con_lai)}", flush=True)

    n_agent = 1 if args.kiem_tra else max(1, min(args.so_luong, len(con_lai)))
    agents = [TA.ReactAgent(None, tools=tools_list, max_steps=30, react_llm_name=args.model_name,  # [GIỐNG GỐC]
                            planner_llm_name=args.model_name) for _ in range(n_agent)]
    if args.kiem_tra:
        print(f"[kiểm tra] nạp code gốc, dữ liệu và {len(agents)} agent OK; LLM của agent: {type(agents[0].llm).__name__}; "
              f"KHÔNG gọi model. Câu đầu còn lại: {con_lai[:10]}", flush=True)
        return

    q = queue.Queue()
    for n in con_lai:
        q.put(n)
    dem = {"xong": len(numbers) - len(con_lai), "loi": 0}
    log_path = os.path.join(args.output_dir, f"tien_do_{args.set_type}.log")

    def ghi_log(dong):
        with LOCK:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(dong + "\n")
            print(dong, flush=True)

    def luong(k, agent):
        while True:
            try:
                number = q.get_nowait()
            except queue.Empty:
                return
            t0 = time.time()
            try:
                query = query_data_list[number - 1]['query']                                                  # [GIỐNG GỐC]
                if not os.path.exists(os.path.join(f'{args.output_dir}/{args.set_type}/generated_plan_{number}.json')):   # [GIỐNG GỐC]
                    result = [{}]                                                                             # [GIỐNG GỐC]
                else:                                                                                         # [GIỐNG GỐC]
                    result = json.load(open(os.path.join(f'{args.output_dir}/{args.set_type}/generated_plan_{number}.json')))  # [GIỐNG GỐC]
                while True:                                                                                   # [GIỐNG GỐC]
                    planner_results, scratchpad, action_log = agent.run(query)                                # [GIỐNG GỐC]
                    if planner_results != None:                                                               # [GIỐNG GỐC]
                        break                                                                                 # [GIỐNG GỐC]
                if planner_results == 'Max Token Length Exceeded.':                                           # [GIỐNG GỐC]
                    result[-1][f'{args.model_name}_two-stage_results_logs'] = scratchpad                      # [GIỐNG GỐC]
                    result[-1][f'{args.model_name}_two-stage_results'] = 'Max Token Length Exceeded.'         # [GIỐNG GỐC]
                    action_log[-1]['state'] = 'Max Token Length of Planner Exceeded.'                         # [GIỐNG GỐC]
                    result[-1][f'{args.model_name}_two-stage_action_logs'] = action_log                       # [GIỐNG GỐC]
                else:                                                                                         # [GIỐNG GỐC]
                    result[-1][f'{args.model_name}_two-stage_results_logs'] = scratchpad                      # [GIỐNG GỐC]
                    result[-1][f'{args.model_name}_two-stage_results'] = planner_results                      # [GIỐNG GỐC]
                    result[-1][f'{args.model_name}_two-stage_action_logs'] = action_log                       # [GIỐNG GỐC]
                with open(os.path.join(f'{args.output_dir}/{args.set_type}/generated_plan_{number}.json'), 'w') as f:  # [GIỐNG GỐC]
                    json.dump(result, f, indent=4)                                                            # [GIỐNG GỐC]
                with LOCK:
                    dem["xong"] += 1
                ghi_log(f"[{time.strftime('%d/%m %H:%M:%S')}] luồng {k}: xong câu {number} sau {time.time() - t0:.0f}s | "
                        f"đã xong {dem['xong']}/{len(numbers)}")
            except Exception as e:                                                                            # [THÊM 4]
                with LOCK:
                    dem["loi"] += 1
                ghi_log(f"[{time.strftime('%d/%m %H:%M:%S')}] luồng {k}: LỖI câu {number} ({type(e).__name__}: {e}); "
                        f"lần chạy sau sẽ làm lại câu này\n{traceback.format_exc(limit=3)}")

    threads = [threading.Thread(target=luong, args=(k, a), daemon=True) for k, a in enumerate(agents)]
    t_start = time.time()
    for t in threads:
        t.start()
    for t in threads:
        while t.is_alive():
            t.join(timeout=1)       # join có timeout để Ctrl+C dừng được ngay
    ghi_log(f"[{time.strftime('%d/%m %H:%M:%S')}] HẾT: đã xong {dem['xong']}/{len(numbers)}, lỗi {dem['loi']} câu "
            f"(chạy lại lệnh này để làm nốt), {(time.time() - t_start) / 60:.0f} phút")


if __name__ == "__main__":
    main()
