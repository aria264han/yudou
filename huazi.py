import os
import json
import subprocess
from shenmei import get_visual_params 

# 🌟 修改点：加入自动找路的指南针
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHEJIAN_DIR = os.path.join(BASE_DIR, "chejian")

# HUAZI_DIR (花字大厅): 存 JSON
HUAZI_DIR = os.path.join(CHEJIAN_DIR, "huazi")
TASK_FILE = os.path.join(HUAZI_DIR, "huazi_tasks.json")

# HUAZIKU_DIR (花字库): 存做出来的透明背景花字图片
HUAZIKU_DIR = os.path.join(HUAZI_DIR, "huaziku")
FONT_PATH = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"

def run_huazi_factory():
    if not os.path.exists(HUAZIKU_DIR):
        os.makedirs(HUAZIKU_DIR)
        
    if not os.path.exists(TASK_FILE):
        return

    with open(TASK_FILE, "r", encoding="utf-8") as f:
        tasks = json.load(f)

    production_log = []

    for task in tasks:
        raw_cmd = task["command"]
        # 提取「 」括号里的核心内容
        if "「" in raw_cmd and "」" in raw_cmd:
            text_content = raw_cmd.split("「")[1].split("」")[0]
        else:
            text_content = raw_cmd
        effect_name = raw_cmd.replace(" ", "_").replace("「", "").replace("」", "")
        # 图片存进花字库
        save_path = os.path.join(HUAZIKU_DIR, f"{effect_name}.png")
        
        if not os.path.exists(save_path):
            params = get_visual_params(text_content)
            bg_color = f"#{params['bg_color'][0]:02x}{params['bg_color'][1]:02x}{params['bg_color'][2]:02x}"
            font_size = params['font_size']
            
            print(f"🔠 [花字车间] 正在渲染: {effect_name}...")
            # subprocess.run (执行系统命令): 叫醒系统里的 FFmpeg 画画工具干活
            ffmpeg_cmd = [
            "ffmpeg", "-y", "-f", "lavfi", 
            # 🌟 c=white@0.0 表示背景是完全透明的，s=1080x300 建议宽一点防止字长了被截断
            "-i", f"color=c=white@0.0:s=1080x300:d=1", 
            "-vf", (
                f"drawtext=fontfile={FONT_PATH}:" # 指定画笔（字体）
                f"text='{text_content}':"        # 内容
                f"fontcolor=yellow:"             # 文字颜色（黄色更醒目）
                f"fontsize={font_size + 20}:"    # 字号（稍微大一点）
                f"x=(w-text_w)/2:y=(h-text_h)/2:" # 居中
                f"borderw=2:bordercolor=black"    # 加上黑色描边，防止字看不清
            ),
            "-frames:v", "1", save_path
        ]
            subprocess.run(ffmpeg_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # append (追加): 把干完的活儿写进日志
        production_log.append({
            "time": task["time"],
            "path": save_path
        })

    # 🌟 修改点：日志保存在花字大厅
    log_path = os.path.join(HUAZI_DIR, "huazishijian.json")
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(production_log, f, indent=4, ensure_ascii=False)
    print(f"✅ [花字车间] 生产报告已生成: {log_path}")

if __name__ == "__main__":
    run_huazi_factory()