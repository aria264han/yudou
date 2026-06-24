import os
import json

WORKSHOP = "zhuanchang"
TASK_FILE = f"yudou/chejian/{WORKSHOP}/{WORKSHOP}_tasks.json"
SAVE_DIR = f"yudou/chejian/{WORKSHOP}"

def run_zhuanchang_worker():
    if not os.path.exists(TASK_FILE):
        return
    with open(TASK_FILE, "r", encoding="utf-8") as f:
        tasks = json.load(f)

    for task in tasks:
        time_point = task["time"].replace(":", "_")
        save_path = os.path.join(SAVE_DIR, f"{time_point}.json")
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(task, f, indent=4, ensure_ascii=False)
    print(f"🔀 [转场车间] 参数碎片已生成至 {SAVE_DIR}")

if __name__ == "__main__":
    run_zhuanchang_worker()