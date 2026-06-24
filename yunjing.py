import os
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHEJIAN_DIR = os.path.join(BASE_DIR, "chejian")
TASK_FILE = os.path.join(CHEJIAN_DIR, "yunjing", "yunjing_tasks.json")
SAVE_DIR = os.path.join(CHEJIAN_DIR, "yunjing")

def run_yunjing_worker():
    if not os.path.exists(TASK_FILE):
        return
    with open(TASK_FILE, "r", encoding="utf-8") as f:
        tasks = json.load(f)

    for task in tasks:
        time_point = task["time"].replace(":", "_")
        save_path = os.path.join(SAVE_DIR, f"{time_point}.json")
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(task, f, indent=4, ensure_ascii=False)
    print(f"🎥 [运镜车间] 参数碎片已生成至 {SAVE_DIR}")

if __name__ == "__main__":
    run_yunjing_worker()