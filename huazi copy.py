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
        
        # 1. 提取实际要显示的文字
        match = re.search(r'「(.+)」', raw_cmd)
        text_content = match.group(1) if match else raw_cmd
        
        # 2. 🌟 调用审美中心：获取该文字对应的【智能参数】
        # shenmei.py 会根据文字内容自动返回 bg_color, text_color, font_size 等
        params = get_visual_params(text_content)
        
        # 3. 将 RGB 元组转换成 FFmpeg 识别的颜色格式 (例如: #ff0000)
        def rgb_to_hex(rgb):
            return f"0x{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"

        # 如果颜色包含 Alpha 通道 (4个值)，处理一下
        bg_color_hex = rgb_to_hex(params['bg_color'])
        text_color_hex = rgb_to_hex(params['text_color'])
        
        # 4. 构造文件名
        file_name = re.sub(r'[^\w\s]', '', text_content).replace(" ", "_")
        save_path = os.path.join(HUAZIKU_DIR, f"{file_name}.png")

        # 5. 🌟 对接 FFmpeg：把审美中心的参数全部装上去
        FONT_PATH = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
        
        ffmpeg_cmd = [
            "ffmpeg", "-y", "-f", "lavfi", 
            # 使用审美中心给出的 bg_color
            "-i", f"color=c={bg_color_hex}@0.3:s=1080x300:d=1", # @0.3 是半透明背景
            "-vf", (
                f"drawtext=fontfile={FONT_PATH}:text='{text_content}':"
                f"fontcolor={text_color_hex}:"             # 审美中心给的字色
                f"fontsize={params['font_size'] + 20}:"    # 审美中心给的字号
                f"x=(w-text_w)/2:y=(h-text_h)/2:"
                f"borderw={params['border_width']}:bordercolor=black" # 审美中心给的边框
            ),
            "-frames:v", "1", save_path
        ]
        
        subprocess.run(ffmpeg_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"✅ [花字智能渲染] {text_content} (样式匹配成功)")
        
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