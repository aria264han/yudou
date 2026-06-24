import os
import json
import re
import re

def extract_visual_keyword(text):
    noise_words = ["最佳东方", "APP", "软件", "展示", "切换", "画面", "展示"]
    for word in noise_words:
        text = text.replace(word, "")
    clean_text = re.split(r'[，。；;、]', text)[0]
    return clean_text[:12].strip()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHEJIAN_DIR = os.path.join(BASE_DIR, "chejian")
WORKSHOPS = ["tietu", "huazi", "texiao", "zimu", "zhuanchang", "yunjing", "sucai"]

def slugify_keyword(text):
    """将中文描述转换为适合做文件名的简短关键词 (取前10位并清理特殊字符)"""
    # 只保留中文、字母、数字
    clean_text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]', '', text)
    return clean_text[:15] # 限制长度，防止文件名过长

def parse_and_distribute(storyboard_data):
    tasks = {shop: [] for shop in WORKSHOPS}
    
    for item in storyboard_data:
        time_range = item["time"]
        start_time = time_range.split("-")[0].strip() 
        
        # 1. 字幕
        if item["dialogue"] not in ["—", "无"]:
            tasks["zimu"].append({"time": start_time, "text": item["dialogue"]})
            
        # 2. 花字与贴图
        if item["graphics"] not in ["—", "无"]:
            parts = item["graphics"].split(";")
            for p in parts:
                p = p.strip()
                if "花字:" in p or "文字框" in p:
                    huazi_cmd = p.replace("花字:", "")
                    tasks["huazi"].append({"time": start_time, "command": huazi_cmd})
                elif "贴图:" in p:
                    tietu_keys = p.replace("贴图:", "").split(",")
                    for key in tietu_keys:
                        tasks["tietu"].append({"time": start_time, "keyword": key.strip()})
                        
        # 3-5. 转场、特效、运镜 (保持原样)
        if item["transition"] not in ["—", "无"]:
            tasks["zhuanchang"].append({"time": start_time, "type": item["transition"]})
        if item["effect"] not in ["—", "无"]:
            tasks["texiao"].append({"time": start_time, "type": item["effect"]})
        if "推" in item["shot"] or "拉" in item["shot"]:
            tasks["yunjing"].append({"time": start_time, "type": "zoomIn" if "推" in item["shot"] else "zoomOut"})
            
        # 6. 素材 (重点更新：增加 keyword)
        if item["background"] != "—" and item["background"] != "无":
            raw_description = item["background"]
            # 🌟 调用上面的清洗函数生成 keyword
            visual_keyword = extract_visual_keyword(raw_description)
            
            tasks["sucai"].append({
                "time": start_time, 
                "search_query": raw_description, # 原始长句给 sucai.py 去翻译搜索
                "keyword": visual_keyword        # 短词给 sucai.py 当文件名，给总装当索引
            })

    print("\n📦 开始派发生产任务...")
    for shop, task_list in tasks.items():
        if task_list: 
            file_path = os.path.join(CHEJIAN_DIR, shop, f"{shop}_tasks.json")
            # 确保目录存在
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(task_list, f, indent=4, ensure_ascii=False)
            print(f"  👉 [{shop.upper()}] 任务已更新: {file_path}")

def load_markdown_table(txt_path):
    storyboard_data = []
    if not os.path.exists(txt_path): return []
    with open(txt_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    for line in lines[2:]:
        line = line.strip()
        if not line or not line.startswith("|"): continue
        columns = [c.strip() for c in line.split("|")][1:-1]
        if len(columns) < 12: continue
        storyboard_data.append({
            "time": columns[0], "dialogue": columns[1], "background": columns[2],
            "shot": columns[4], "effect": columns[5], "transition": columns[7], "graphics": columns[11]
        })
    return storyboard_data

if __name__ == "__main__":
    txt_file = os.path.join(BASE_DIR, "storyboard.txt")
    real_data = load_markdown_table(txt_file)
    parse_and_distribute(real_data)