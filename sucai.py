import os
import json
import requests
from deep_translator import GoogleTranslator # 🌟 引入翻译库

PEXELS_API_KEY = "jliD8XIWLelZ5P7P7P5M5havIx8CRlVR79AMNm9q6PRXUqYA4JoYXBra"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SUCAI_DIR = os.path.join(BASE_DIR, "chejian", "sucai")
TASK_FILE = os.path.join(SUCAI_DIR, "sucai_tasks.json")
SUCAIKU_DIR = os.path.join(SUCAI_DIR, "sucaiku")

def translate_to_en(text):
    """将中文描述翻译成英文，并加上 China 限制词"""
    try:
        # 1. 翻译核心词
        translated = GoogleTranslator(source='zh-CN', target='en').translate(text)
        # 2. 强行注入 China 元素，确保视觉风格符合国内
        final_query = f"{translated}, China" 
        return final_query
    except Exception as e:
        print(f"⚠️ 翻译失败，回退原始搜索: {e}")
        return f"{text}, China"

def run_sucai_factory():
    if not os.path.exists(SUCAIKU_DIR): os.makedirs(SUCAIKU_DIR)
    if not os.path.exists(TASK_FILE): return

    with open(TASK_FILE, "r", encoding="utf-8") as f:
        tasks = json.load(f)

    for task in tasks:
        # 获取 parser 生成的中文关键词（用于命名）和描述（用于翻译搜索）
        raw_query = task["search_query"]
        file_keyword = task["keyword"] 
        
        save_path = os.path.join(SUCAIKU_DIR, f"{file_keyword}.mp4")
        
        # 校验：文件存在且大于 100KB 则跳过
        if os.path.exists(save_path) and os.path.getsize(save_path) > 100 * 1024:
            continue

        # 🌟 核心改进：翻译并美化搜索词
        en_query = translate_to_en(raw_query)
        print(f"🎬 [素材车间] 翻译搜索: '{raw_query}' -> '{en_query}'")
        
        headers = {"Authorization": PEXELS_API_KEY}
        # 增加 orientation=portrait 确保下到的是竖屏素材
        url = f"https://api.pexels.com/videos/search?query={requests.utils.quote(en_query)}&per_page=1&orientation=portrait"
        
        try:
            res = requests.get(url, headers=headers, timeout=15).json()
            if res.get("videos") and len(res["videos"]) > 0:
                # 挑出分辨率最好的
                video_files = res["videos"][0]["video_files"]
                best_video = sorted(video_files, key=lambda x: x['width'], reverse=True)[0]
                video_url = best_video["link"]
                
                print(f"   📥 正在下载符合中国元素的视频...")
                video_data = requests.get(video_url, timeout=30).content
                with open(save_path, "wb") as v_file:
                    v_file.write(video_data)
                print(f"   ✅ 已存为: {file_keyword}.mp4")
            else:
                print(f"   ❌ Pexels 没听懂这个词: {en_query}")
        except Exception as e:
            print(f"   💥 访问出错: {e}")

if __name__ == "__main__":
    run_sucai_factory()