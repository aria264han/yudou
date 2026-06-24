# -*- coding: utf-8 -*-

"""
MOBANKU - 视频风格视觉配置中心
包含：色彩心理学映射、排版比例公式、以及视觉模板库
"""

class VideoDesignSystem:
    # 1. 核心调色盘 (参考短视频热门配色)
    PALETTE = {
        "warning_gold": {"bg": (255, 215, 0), "text": (0, 0, 0), "border": (0, 0, 0)},
        "danger_red": {"bg": (220, 20, 60), "text": (255, 255, 255), "border": (255, 255, 255)},
        "luxury_gold": {"bg": (184, 134, 11), "text": (255, 255, 255), "border": (218, 165, 32)},
        "tech_blue": {"bg": (0, 102, 204, 230), "text": (255, 255, 255), "border": (0, 255, 255)},
        "minimalist_white": {"bg": (255, 255, 255, 240), "text": (20, 20, 20), "border": (200, 200, 200)},
        "breaking_news": {"bg": (0, 0, 0), "text": (255, 255, 255), "border": (255, 0, 0)},
        "soft_green": {"bg": (144, 238, 144), "text": (0, 100, 0), "border": (0, 100, 0)}
    }

    # 2. 视觉模板库 (定义不同场景的贴图参数)
    TEMPLATES = {
        "HEADER_TITLE": {
            "style_key": "warning_gold",
            "font_size": 75,
            "padding": (50, 25),
            "border_width": 5,
            "radius": 15, # 圆角（如果tietu.py支持）
            "shadow": True
        },
        "SUB_CONTENT": {
            "style_key": "minimalist_white",
            "font_size": 45,
            "padding": (35, 15),
            "border_width": 0,
            "radius": 5,
            "shadow": False
        },
        "CRITICAL_ALERT": {
            "style_key": "danger_red",
            "font_size": 85,
            "padding": (60, 30),
            "border_width": 8,
            "radius": 0,
            "shadow": True
        }
    }

    # 3. 语义分析映射 (当分镜表出现这些词，自动调用对应模板)
    KEYWORD_MAP = {
        "warning": ["注意", "千万", "打死不能", "错误", "禁忌", "避坑", "防范"],
        "danger": ["开除", "走人", "封号", "红线", "出事", "坐牢", "破产"],
        "luxury": ["酒店", "尊享", "高端", "服务", "礼仪", "商务"],
        "tech": ["教程", "操作", "干货", "代码", "设置", "逻辑"],
        "news": ["突发", "第一线", "爆料", "最新", "揭秘"]
    }

def get_visual_params(sticker_text):
    """
    智能调参方法论：
    输入一段文字，返回该文字应该匹配的【所有绘图参数】
    """
    system = VideoDesignSystem()
    selected_tpl = system.TEMPLATES["SUB_CONTENT"].copy() # 默认值
    
    # A. 语义识别
    text_lower = sticker_text.lower()
    
    match_category = "default"
    for category, keywords in system.KEYWORD_MAP.items():
        if any(k in text_lower for k in keywords):
            match_category = category
            break
            
    # B. 根据语义选择基础风格
    if match_category == "warning":
        selected_tpl = system.TEMPLATES["HEADER_TITLE"].copy()
        selected_tpl["style_key"] = "warning_gold"
    elif match_category == "danger":
        selected_tpl = system.TEMPLATES["CRITICAL_ALERT"].copy()
        selected_tpl["style_key"] = "danger_red"
    elif match_category == "luxury":
        selected_tpl = system.TEMPLATES["HEADER_TITLE"].copy()
        selected_tpl["style_key"] = "luxury_gold"
    elif match_category == "news":
        selected_tpl = system.TEMPLATES["HEADER_TITLE"].copy()
        selected_tpl["style_key"] = "breaking_news"

    # C. 自动调参方法论：根据文字长度动态调整字号
    char_count = len(sticker_text)
    if char_count > 10:
        reduction = min(20, (char_count - 10) * 3)
        selected_tpl["font_size"] -= reduction

    # D. 【核心修改：统一键名以匹配 tietu.py】
    color_data = system.PALETTE[selected_tpl["style_key"]]
    
    # 我们在这里把名字改好，让 tietu.py 能找到它想要的
    final_params = {
        "bg_color": color_data["bg"],           # 原来的 bg 改名 bg_color
        "text_color": color_data["text"],       # 原来的 text 改名 text_color
        "border_color": color_data["border"],   # 原来的 border 改名 border_color
        "font_size": selected_tpl["font_size"],
        "padding": selected_tpl["padding"],
        "border_width": selected_tpl["border_width"]
    }
    
    return final_params

# 测试代码
if __name__ == "__main__":
    test_text = "酒店上班打死不能犯的错误"
    print(f"文字: {test_text}")
    print(f"生成的参数: {get_visual_params(test_text)}")