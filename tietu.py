import os
import json
import requests

PIXABAY_API_KEY = "56417229-55003c9fa002a6e2a5b776728"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHEJIAN_DIR = os.path.join(BASE_DIR, "chejian")

# TIETU_DIR (贴图大厅): 用来放 json 生产单
TIETU_DIR = os.path.join(CHEJIAN_DIR, "tietu")
TASK_FILE = os.path.join(TIETU_DIR, "tietu_tasks.json")

# TIETUKU_DIR (贴图库): 专门存下载的 png 图片
TIETUKU_DIR = os.path.join(TIETU_DIR, "tietuku")

def run_tietu_factory():
    # os.makedirs (制作目录): 建图片仓库
    if not os.path.exists(TIETUKU_DIR):
        os.makedirs(TIETUKU_DIR)
        
    if not os.path.exists(TASK_FILE):
        return

    with open(TASK_FILE, "r", encoding="utf-8") as f:
        tasks = json.load(f)

    # production_log (生产日志): 准备好空本子，准备记账
    production_log = []

    for task in tasks:
        keyword = task["keyword"]
        # save_path (保存路径): 图片进 tietuku
        save_path = os.path.join(TIETUKU_DIR, f"{keyword}.png")
        
        if not os.path.exists(save_path):
            print(f"🖼️ [贴图车间] 正在 Pixabay 下载: {keyword}...")
            url = f"https://pixabay.com/api/?key={PIXABAY_API_KEY}&q={requests.utils.quote(keyword)}&image_type=illustration"
            
            try:
                res = requests.get(url).json()
                if res.get("hits"):
                    img_url = res["hits"][0]["largeImageURL"]
                    # requests.get().content: 从网上把图片的二进制肉体拽下来
                    img_data = requests.get(img_url).content
                    with open(save_path, "wb") as img_file:
                        img_file.write(img_data)
            except Exception as e:
                print(f"下载 {keyword} 失败: {e}")
                continue 
        
        if os.path.exists(save_path):
            production_log.append({
                "time": task["time"],
                "path": save_path
            })

    # 🌟 修改点：log_path (日志路径) 放在 TIETU_DIR 大厅里，不进仓库
    log_path = os.path.join(TIETU_DIR, "tietushijian.json")
    # json.dump (写出JSON): 记账完成，盖章保存
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(production_log, f, indent=4, ensure_ascii=False)
    print(f"✅ [贴图车间] 生产报告已生成: {log_path}")

if __name__ == "__main__":
    run_tietu_factory()