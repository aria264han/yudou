import os
import json

# 告诉机器我们各个车间和图库的具体位置
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHEJIAN_DIR = os.path.join(BASE_DIR, "chejian")

def run_shaixuan():
    print("🕵️‍♂️ [质检车间] 开始核对库存文件与时间表...")

    # ==========================================
    # 1. 筛选贴图 (Tietu)
    # ==========================================
    tietu_task_path = os.path.join(CHEJIAN_DIR, "tietu", "tietu_tasks.json")
    tietushijian_path = os.path.join(CHEJIAN_DIR, "tietu", "tietushijian.json")
    tietuku_dir = os.path.join(CHEJIAN_DIR, "tietu", "tietuku")

    tietu_valid_list = [] # 准备一个空本子，用来记查房通过的贴图

    # 如果有贴图任务单，就开始查
    if os.path.exists(tietu_task_path):
        with open(tietu_task_path, "r", encoding="utf-8") as f:
            tietu_tasks = json.load(f) # 把任务单读进脑子

        for task in tietu_tasks:
            # 拼出这个图片在电脑里的绝对路径
            img_path = os.path.join(tietuku_dir, f"{task['keyword']}.png")
            
            # 核对：如果在文件夹里真的找到了这张图
            if os.path.exists(img_path):
                # 就把它记入合格清单：什么时间出场，图片具体在哪
                tietu_valid_list.append({
                    "time": task["time"],
                    "path": img_path
                })
        
        # 把合格清单写进 tietushijian.json 这个文件里，留给总装厂用
        with open(tietushijian_path, "w", encoding="utf-8") as f:
            json.dump(tietu_valid_list, f, indent=4, ensure_ascii=False)
        print(f"  ✅ 贴图核对完毕，有效清单已存入: {tietushijian_path}")

    # ==========================================
    # 2. 筛选花字 (Huazi)
    # ==========================================
    huazi_task_path = os.path.join(CHEJIAN_DIR, "huazi", "huazi_tasks.json")
    huazishijian_path = os.path.join(CHEJIAN_DIR, "huazi", "huazishijian.json")
    huaziku_dir = os.path.join(CHEJIAN_DIR, "huazi", "huaziku")

    huazi_valid_list = [] # 准备一个空本子，用来记查房通过的花字

    if os.path.exists(huazi_task_path):
        with open(huazi_task_path, "r", encoding="utf-8") as f:
            huazi_tasks = json.load(f)

        for task in huazi_tasks:
            # 把命令（比如“警告_打死不能犯”）里的空格换成下划线，拼出图片名字
            effect_name = task["command"].replace(" ", "_")
            hz_path = os.path.join(huaziku_dir, f"{effect_name}.png")
            
            # 核对：如果在文件夹里真的找到了这张花字图
            if os.path.exists(hz_path):
                huazi_valid_list.append({
                    "time": task["time"],
                    "path": hz_path
                })
                
        # 保存花字合格清单
        with open(huazishijian_path, "w", encoding="utf-8") as f:
            json.dump(huazi_valid_list, f, indent=4, ensure_ascii=False)
        print(f"  ✅ 花字核对完毕，有效清单已存入: {huazishijian_path}")

if __name__ == "__main__":
    run_shaixuan()