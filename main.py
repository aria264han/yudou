import os
import subprocess

def trigger_workers():
    """核心总指挥：完美嵌入筛选与总装步骤，让全链路闭环流水线精准流通"""
    print("\n🚀 [总指挥部] 正在依次唤醒各个车间，执行全链路流水线生产...")
    
    # 🌟 严格按照你梳理的工序：拆解 -> 筛选库资产 -> 车间各自生产 -> 终极总装视频
    scripts = [
        "parser.py",       # 1. 翻译官：先把9列大表格切碎成基础分类数据
        #"texiao.py",       # 5. 特效车间
        #"zhuanchang.py",   # 6. 转场车间
        #"yunjing.py",      # 7. 运镜车间
        #"zimu.py",         # 8. 字幕车间
        "sucai.py",        # 9. 素材车间
        #"tietu.py",        # 3. 贴图车间：读取筛选后的数据开始生产
        #"huazi.py",        # 4. 花字车间：读取筛选后的数据开始生产
        "zongzhuang.py"    # 10. 总装车间：等前面所有工位把带时间的零件备齐，最后一举合成视频！
    ]
    
    for script in scripts:
        if os.path.exists(script):
            print(f"👉 启动车间: {script}")
            # check=True 代表只要前面任何一个工位（比如筛选或贴图）掉链子报错，总装立刻停下，绝不带病交付
            subprocess.run(["python", script], check=True)
        else:
            print(f"⚠️ 找不到脚本 {script}，请确保它存在。")

if __name__ == "__main__":
    trigger_workers()