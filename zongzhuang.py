import os
import json
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHEJIAN_DIR = os.path.join(BASE_DIR, "chejian")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

def safe_read_json(file_path):
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def time_to_seconds(time_str):
    parts = time_str.strip().split(":")
    return int(parts[0]) * 60 + int(parts[1]) if len(parts) == 2 else 0

def get_time_param(workshop, time_point):
    # 此处逻辑建议保持：其他车间(zimu/texiao)仍可按时间点存储小的配置碎片
    time_safe = time_point.replace(":", "_")
    path = os.path.join(CHEJIAN_DIR, workshop, f"{time_safe}.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f: return json.load(f)
    return None

def build_and_render():
    print("\n🏗️ [总装厂] 关键词检索模式启动...")
    if not os.path.exists(OUTPUT_DIR): os.makedirs(OUTPUT_DIR)

    editly_config = {
        "outPath": os.path.join(OUTPUT_DIR, "output.mp4"),
        "width": 1080, "height": 1920, "fps": 30, "clips": []
    }

    # 读取索引
    sucai_tasks = safe_read_json(os.path.join(CHEJIAN_DIR, "sucai", "sucai_tasks.json"))
    tietu_shijian = safe_read_json(os.path.join(CHEJIAN_DIR, "tietu", "tietushijian.json"))
    huazi_shijian = safe_read_json(os.path.join(CHEJIAN_DIR, "huazi", "huazishijian.json"))

    for i, sucai in enumerate(sucai_tasks):
        start_str = sucai["time"].strip()
        keyword = sucai["keyword"] # 获取关键词
        global_start = time_to_seconds(start_str)
        
        # 时长计算
        if i + 1 < len(sucai_tasks):
            segment_duration = time_to_seconds(sucai_tasks[i+1]["time"].strip()) - global_start
        else:
            segment_duration = 4 
        if segment_duration <= 0: segment_duration = 3

        # 🌟 核心修改：通过关键词检索文件
        video_path = os.path.join(CHEJIAN_DIR, "sucai", "sucaiku", f"{keyword}.mp4")
        
        if not os.path.exists(video_path):
            print(f"⚠️ [跳过] 找不到素材文件: {video_path}")
            continue

        clip = {"duration": segment_duration, "layers": []}
        video_layer = {"type": "video", "path": video_path, "resizeMode": "cover"}
        
        # 适配其他车间参数 (用时间戳 ID 匹配)
        time_safe = start_str.replace(":", "_")
        
        texiao = get_time_param("texiao", time_safe)
        if texiao and "高斯模糊" in texiao.get("type", ""):
            video_layer["resizeMode"] = "contain-blur"
            
        yunjing = get_time_param("yunjing", time_safe)
        if yunjing and yunjing.get("type") != "无":
            video_layer["zoomDirection"] = yunjing["type"]
            
        clip["layers"].append(video_layer)

        # 贴图 & 花字
        for tietu in tietu_shijian:
            if tietu["time"] == start_str:
                clip["layers"].append({"type": "image", "path": tietu["path"], "resizeMode": "contain"})
        for huazi in huazi_shijian:
            if huazi["time"] == start_str:
                clip["layers"].append({"type": "image", "path": huazi["path"], "position": "bottom", "width": 0.8})

        # 字幕 & 转场
        zimu = get_time_param("zimu", time_safe)
        if zimu: clip["layers"].append({"type": "subtitle", "text": zimu["text"]})
        
        zhuanchang = get_time_param("zhuanchang", time_safe)
        if zhuanchang and zhuanchang.get("type") != "无":
            clip["transition"] = {"name": zhuanchang["type"], "duration": 0.5}

        editly_config["clips"].append(clip)

    config_path = os.path.join(BASE_DIR, "editly_config.json")
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(editly_config, f, indent=4, ensure_ascii=False)
        
    print(f"✅ 图纸就绪: {config_path}，调用渲染器...")
    subprocess.run(["xvfb-run", "-a", "editly", config_path], check=True)

if __name__ == "__main__":
    build_and_render()