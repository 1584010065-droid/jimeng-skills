#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
即梦AI 4.0 提示词优化模块
根据场景自动优化和扩充提示词
参考官方提示词手册优化
"""

# ==================== 场景关键词映射 ====================
SCENE_KEYWORDS = {
    # 风景类
    "风景": {
        "suffix": "风景摄影，层次分明，大气磅礴，氛围感，8k画质",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "风景摄影"
    },
    "夜景": {
        "suffix": "夜景摄影，灯光效果，氛围感，浪漫，梦幻，8k画质",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "夜景摄影"
    },
    "日落": {
        "suffix": "夕阳，余晖，暖色调，氛围感，剪影，电影质感",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "电影质感"
    },
    "日出": {
        "suffix": "晨光，柔和，金色调，希望，氛围感，丁达尔光",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "自然光"
    },
    "城市": {
        "suffix": "城市摄影，城市天际线，现代建筑，灯光，氛围感",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "城市摄影"
    },
    "大海": {
        "suffix": "海洋，波光粼粼，壮阔，氛围感，8k画质",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "风景摄影"
    },
    "森林": {
        "suffix": "自然，茂密，氛围感，绿色系，风景摄影",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "风景摄影"
    },
    "山脉": {
        "suffix": "壮阔，云海，层次分明，大气磅礴，风景摄影",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "风景摄影"
    },
    
    # 人物类
    "人物": {
        "suffix": "人像摄影，细节丰富，8k画质，专业摄影",
        "aspect": "3:2",
        "width": 2496,
        "height": 1664,
        "style": "人像摄影"
    },
    "美女": {
        "suffix": "人像摄影，精致五官，气质优雅，氛围感，8k画质",
        "aspect": "3:2",
        "width": 2496,
        "height": 1664,
        "style": "人像摄影"
    },
    "帅哥": {
        "suffix": "人像摄影，精致五官，立体感，氛围感，8k画质",
        "aspect": "3:2",
        "width": 2496,
        "height": 1664,
        "style": "人像摄影"
    },
    "女孩": {
        "suffix": "人像摄影，甜美，清新，氛围感，8k画质",
        "aspect": "3:2",
        "width": 2496,
        "height": 1664,
        "style": "人像摄影"
    },
    "男孩": {
        "suffix": "人像摄影，帅气，氛围感，8k画质",
        "aspect": "3:2",
        "width": 2496,
        "height": 1664,
        "style": "人像摄影"
    },
    "宝宝": {
        "suffix": "可爱，萌娃，天真，纯净，温馨，儿童摄影",
        "aspect": "4:3",
        "width": 2304,
        "height": 1728,
        "style": "儿童摄影"
    },
    "宝宝照": {
        "suffix": "可爱，萌娃，天真，纯净，温馨，儿童摄影",
        "aspect": "4:3",
        "width": 2304,
        "height": 1728,
        "style": "儿童摄影"
    },
    "写真": {
        "suffix": "人像摄影，写真摄影风格，细节丰富，8k画质",
        "aspect": "3:2",
        "width": 2496,
        "height": 1664,
        "style": "写真摄影"
    },
    
    # 艺术风格类
    "海报": {
        "suffix": "商业海报设计，专业视觉设计，构图精美，视觉冲击力",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "商业设计"
    },
    "插画": {
        "suffix": "精美插画，艺术感，细节丰富，8k画质",
        "aspect": "4:3",
        "width": 2304,
        "height": 1728,
        "style": "插画"
    },
    "油画": {
        "suffix": "油画质感，印象派，笔触，色彩浓郁，艺术感",
        "aspect": "4:3",
        "width": 2304,
        "height": 1728,
        "style": "油画"
    },
    "水彩": {
        "suffix": "水彩画，清新，柔和，透明感，艺术感",
        "aspect": "4:3",
        "width": 2304,
        "height": 1728,
        "style": "水彩画"
    },
    "古风": {
        "suffix": "中国古风，水墨意境，传统美学，古典美",
        "aspect": "3:2",
        "width": 2496,
        "height": 1664,
        "style": "古风摄影"
    },
    "汉服": {
        "suffix": "汉服造型，传统服饰，古典美，古风摄影",
        "aspect": "3:2",
        "width": 2496,
        "height": 1664,
        "style": "古风摄影"
    },
    "漫画": {
        "suffix": "漫画风格，分格漫画，线条流畅，动漫感",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "分格漫画"
    },
    "二次元": {
        "suffix": "日漫风格，二次元，美少女，精致",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "日漫"
    },
    "赛博朋克": {
        "suffix": "赛博朋克，霓虹灯光，未来科技感，赛博都市",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "赛博朋克"
    },
    "机甲": {
        "suffix": "机械装甲，机甲战士，金属质感，细节丰富",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "3D建模"
    },
    "盲盒": {
        "suffix": "盲盒玩具，BJD风格，精致可爱，潮流玩具",
        "aspect": "1:1",
        "width": 2048,
        "height": 2048,
        "style": "盲盒"
    },
    "粘土": {
        "suffix": "粘土风格，微距镜头，超轻粘土，立体感",
        "aspect": "4:3",
        "width": 2304,
        "height": 1728,
        "style": "粘土"
    },
    "表情包": {
        "suffix": "表情包，搞怪，有趣，漫画风格",
        "aspect": "1:1",
        "width": 2048,
        "height": 2048,
        "style": "表情包"
    },
    
    # 建筑室内类
    "建筑": {
        "suffix": "建筑设计，建筑摄影，透视，8k画质",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "建筑摄影"
    },
    "室内": {
        "suffix": "室内设计，家居设计，氛围感，8k画质",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "室内设计"
    },
    "装修": {
        "suffix": "室内设计，现代简约，温馨，8k画质",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "室内设计"
    },
    "家居": {
        "suffix": "家居设计，温馨，舒适，现代简约",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "家居设计"
    },
    
    # 产品商业类
    "产品": {
        "suffix": "产品摄影，商业拍摄，专业灯光，8k画质",
        "aspect": "1:1",
        "width": 2048,
        "height": 2048,
        "style": "产品摄影"
    },
    "电商": {
        "suffix": "电商主图，白底，高清，简洁，商业摄影",
        "aspect": "1:1",
        "width": 2048,
        "height": 2048,
        "style": "电商主图"
    },
    "logo": {
        "suffix": "品牌标识，简洁，现代化，专业",
        "aspect": "1:1",
        "width": 1024,
        "height": 1024,
        "style": "品牌设计"
    },
    "包装": {
        "suffix": "包装设计，视觉设计，创意，潮流",
        "aspect": "4:3",
        "width": 2304,
        "height": 1728,
        "style": "包装设计"
    },
    
    # 动物类
    "猫": {
        "suffix": "猫咪，萌宠，可爱，动物摄影，细节丰富",
        "aspect": "4:3",
        "width": 2304,
        "height": 1728,
        "style": "动物摄影"
    },
    "狗": {
        "suffix": "狗狗，萌宠，忠诚，动物摄影，细节丰富",
        "aspect": "4:3",
        "width": 2304,
        "height": 1728,
        "style": "动物摄影"
    },
    "宠物": {
        "suffix": "萌宠，可爱，温馨，动物摄影，细节丰富",
        "aspect": "4:3",
        "width": 2304,
        "height": 1728,
        "style": "动物摄影"
    },
    
    # 食物类
    "美食": {
        "suffix": "美食摄影，食欲，细节，商业摄影，8k画质",
        "aspect": "4:3",
        "width": 2304,
        "height": 1728,
        "style": "美食摄影"
    },
    "食物": {
        "suffix": "美食摄影，食欲，细节，商业摄影，8k画质",
        "aspect": "4:3",
        "width": 2304,
        "height": 1728,
        "style": "美食摄影"
    },
    
    # 抽象艺术类
    "抽象": {
        "suffix": "抽象艺术，现代感，色彩鲜明，构成主义",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "抽象艺术"
    },
    "背景": {
        "suffix": "背景图，简洁，氛围感，高清",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "背景图"
    },
    "壁纸": {
        "suffix": "手机壁纸，氛围感，简约，高清，竖版构图",
        "aspect": "9:16",
        "width": 1440,
        "height": 2560,
        "style": "手机壁纸"
    },
    "头像": {
        "suffix": "头像，精致，简洁，潮流风格",
        "aspect": "1:1",
        "width": 1024,
        "height": 1024,
        "style": "头像"
    },
    
    # 影视相关
    "电影": {
        "suffix": "电影质感，电影海报， cinematography，剧情感",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "电影质感"
    },
    "分镜": {
        "suffix": "电影分镜，故事感，镜头语言， cinematography",
        "aspect": "16:9",
        "width": 2560,
        "height": 1440,
        "style": "电影分镜"
    },
    "绘本": {
        "suffix": "儿童绘本，童话风格，故事感，插画风格",
        "aspect": "4:3",
        "width": 2304,
        "height": 1728,
        "style": "儿童绘本"
    },
}

# ==================== 官方推荐风格词 ====================
OFFICIAL_STYLES = {
    # 热门风格
    "古早风": "古早风",
    "民国": "民国",
    "虚幻引擎5": "虚幻引擎5",
    "克苏鲁": "克苏鲁",
    "新艺术": "新艺术风格",
    "城市摄影": "城市摄影",
    "纪实摄影": "纪实摄影",
    "轻胶感": "轻胶感",
    "野生动物摄影": "野生动物摄影",
    "构成主义": "构成主义",
    "抽象主义": "抽象主义",
    "电影质感": "电影质感",
    "定格动画": "定格动画",
    
    # 摄影风格
    "古风摄影": "古风摄影",
    "CCD": "CCD风格",
    "胶片": "胶片摄影",
    "人文摄影": "人文摄影",
    "户外摄影": "户外摄影",
    "富士拍摄": "富士胶片感",
    "单色摄影": "单色摄影",
    "小清新": "小清新风格",
    "写真摄影": "写真摄影",
    "fashion": "时尚摄影",
    "街头摄影": "街头摄影",
    "老照片": "老照片风格",
    "汽车摄影": "汽车摄影",
    "夜景摄影": "夜景摄影",
    "风景摄影": "风景摄影",
    
    # 潮流风格
    "Riso": "Riso印刷风格",
    "皮影": "皮影风格",
    "盲盒": "盲盒风格",
    "故障风": "故障艺术",
    "分格漫画": "分格漫画",
    "Q版": "Q版",
    "美式复古": "美式复古",
    "蒸汽朋克": "蒸汽朋克",
    "BJD": "BJD风格",
    "波西米亚": "波西米亚风格",
    "千禧": "千禧风格",
    "黑暗恐怖": "黑暗恐怖",
    "国风": "国风",
    "中世纪": "中世纪风格",
    "魂系游戏": "魂系游戏风格",
    "超级英雄": "超级英雄风格",
    "蜡笔画": "蜡笔画",
    "90年代游戏": "90年代游戏风格",
    "港风": "港风",
    "赛博朋克": "赛博朋克",
    
    # 艺术风格
    "山水画": "山水画",
    "皴法": "皴法",
    "花鸟画": "花鸟画",
    "仕女图": "仕女图",
    "工笔风": "工笔画风格",
    "浮世绘": "浮世绘",
    "文艺复兴": "文艺复兴",
    "巴洛克": "巴洛克风格",
    "新古典主义": "新古典主义",
    "古典主义": "古典主义",
    "象征主义": "象征主义",
    "洛可可": "洛可可风格",
    "浮雕": "浮雕效果",
    "大师素描": "大师素描",
    "速写": "速写",
    "雕塑": "雕塑",
    "肖像画": "肖像画",
    "印象派": "印象派",
    "拼贴艺术": "拼贴艺术",
    "大师版画": "大师版画",
    "超写实": "超写实主义",
    "立体主义": "立体主义",
    "孟菲斯": "孟菲斯风格",
}

# ==================== 光影效果 ====================
LIGHTING_EFFECTS = {
    "暖色调": "暖色调",
    "冷色调": "冷色调",
    "逆光": "逆光",
    "侧光": "侧光",
    "侧逆光": "侧逆光",
    "柔光": "柔光",
    "夕阳": "夕阳",
    "剪影": "剪影",
    "轮廓光": "轮廓光",
    "窗光": "窗光",
    "发丝光": "发丝光",
    "火光": "火光",
    "底光": "底光",
    "舞台光": "舞台光",
    "丁达尔光": "丁达尔光",
    "高饱和": "高饱和",
    "低饱和": "低饱和",
    "亮调": "亮调",
    "暗调": "暗调",
    "低对比": "低对比度",
    "高对比": "高对比度",
    "硬光": "硬光",
    "闪光灯": "闪光灯",
}

# ==================== 视角/景别 ====================
VIEW_ANGLE = {
    "正面": "正面平视",
    "侧面": "侧面视角",
    "背面": "背面视角",
    "斜侧": "斜侧视角",
    "俯视": "俯视",
    "仰视": "仰视",
    "四分之三": "四分之三侧",
    "远景": "远景",
    "全景": "全景",
    "中景": "中景",
    "近景": "近景",
    "特写": "特写",
    "大特写": "大特写",
}

# ==================== 材质效果 ====================
MATERIALS = {
    "粘土": "粘土",
    "毛绒": "毛绒",
    "毛毡": "毛毡",
    "透明": "透明",
    "颗粒": "颗粒感",
    "磨砂": "磨砂",
    "凝胶": "凝胶",
    "石头": "石头",
    "金属": "金属",
    "玻璃": "玻璃",
    "大理石": "大理石",
    "沙子": "沙子",
    "羊毛": "羊毛",
    "牛仔": "牛仔布",
    "泡沫": "泡沫",
    "亚克力": "亚克力",
    "塑料": "塑料",
    "薄纱": "薄纱",
    "皮革": "皮革",
    "竹编": "竹编",
    "藤编": "藤编",
    "树脂": "树脂",
    "超轻粘土": "超轻粘土",
    "陶瓷": "陶瓷",
    "水泥": "水泥",
    "混凝土": "混凝土",
    "石膏": "石膏",
}


def optimize_prompt(user_prompt: str) -> str:
    """
    优化用户提示词（基于官方文档）
    
    Args:
        user_prompt: 用户输入的原始提示词
    
    Returns:
        str: 优化后的提示词
    """
    if not user_prompt or not user_prompt.strip():
        return "精美的图片，8k画质，高清，细节丰富"
    
    prompt = user_prompt.strip()
    
    # 检查是否用户已经给了很详细的提示词
    quality_words = ["8k", "高清", "细节", "专业", "电影感", "高品质", "大师级", "摄影", 
                     "风格", "质感", "构图", "光影", "色调", "视角"]
    has_quality = any(word in prompt for word in quality_words)
    
    # 查找匹配的场景关键词
    matched_scene = None
    for keyword, config in SCENE_KEYWORDS.items():
        if keyword in prompt:
            matched_scene = config
            break
    
    # 如果找到匹配场景且提示词不够详细，则添加后缀
    if matched_scene and not has_quality:
        if len(prompt) < 20:
            prompt = prompt + "，" + matched_scene["suffix"]
        else:
            # 提取质量相关的后缀
            quality_suffix = matched_scene["suffix"].split("，")[-2:]
            prompt = prompt + "，" + "，".join(quality_suffix)
    
    # 如果没有任何匹配，添加通用质量修饰
    if not matched_scene and not has_quality:
        if len(prompt) < 15:
            prompt = prompt + "，8k画质，高清，细节丰富"
    
    return prompt


def suggest_size(user_prompt: str) -> dict:
    """
    根据提示词内容智能推荐尺寸（基于官方文档）
    
    Args:
        user_prompt: 用户输入的提示词
    
    Returns:
        dict: 包含 width, height, aspect, preset 的字典
    """
    # 默认尺寸
    default = {
        "width": 2560,
        "height": 1440,
        "aspect": "16:9",
        "preset": "16:9"
    }
    
    if not user_prompt or not user_prompt.strip():
        return default
    
    prompt = user_prompt.strip()
    
    # 匹配场景关键词
    for keyword, config in SCENE_KEYWORDS.items():
        if keyword in prompt:
            return {
                "width": config["width"],
                "height": config["height"],
                "aspect": config["aspect"],
                "preset": config["aspect"],
                "style": config.get("style", "")
            }
    
    # 默认返回16:9宽屏
    return default


import re

def parse_user_request(user_input: str) -> dict:
    """
    解析用户请求，提取关键信息
    
    Args:
        user_input: 用户输入的原始文本
    
    Returns:
        dict: 包含 prompt, width, height, aspect, force_single 等信息
    """
    result = {
        "prompt": user_input,
        "width": None,
        "height": None,
        "aspect": None,
        "preset": None,
        "force_single": False,
        "scale": 0.5,
    }
    
    if not user_input:
        return result
    
    input_lower = user_input.lower()
    
    # 检测单图/多图
    single_keywords = ["单图", "一张", "1张", "单独", "一张图", "single", "一张"]
    multi_keywords = ["多图", "几张", "几张图", "多张", "4张", "5张", "6张", "9张", "组图"]
    
    if any(kw in input_lower for kw in single_keywords):
        result["force_single"] = True
    if any(kw in input_lower for kw in multi_keywords):
        # 提取数量
        count_match = re.search(r'(\d+)\s*张', user_input)
        if count_match:
            result["count"] = int(count_match.group(1))
    
    # 检测尺寸/比例
    aspect_patterns = [
        (r'16:9', {"width": 2560, "height": 1440, "preset": "16:9"}),
        (r'4:3', {"width": 2304, "height": 1728, "preset": "4:3"}),
        (r'3:2', {"width": 2496, "height": 1664, "preset": "3:2"}),
        (r'21:9', {"width": 3024, "height": 1296, "preset": "21:9"}),
        (r'1:1', {"width": 2048, "height": 2048, "preset": "1:1"}),
        (r'9:16', {"width": 1440, "height": 2560, "preset": "9:16"}),
        (r'竖版|竖屏', {"width": 1440, "height": 2560, "preset": "9:16"}),
        (r'横版|横屏|宽屏', {"width": 2560, "height": 1440, "preset": "16:9"}),
        (r'方版|方图', {"width": 2048, "height": 2048, "preset": "1:1"}),
    ]
    
    for pattern, size_info in aspect_patterns:
        if re.search(pattern, input_lower):
            result.update(size_info)
            break
    
    # 检测分辨率关键词
    resolution_patterns = [
        (r'4k', {"width": 4096, "height": 4096, "preset": "4k"}),
        (r'2k', {"width": 2048, "height": 2048, "preset": "2k"}),
        (r'1k', {"width": 1024, "height": 1024, "preset": "1k"}),
    ]
    
    for pattern, size_info in resolution_patterns:
        if re.search(pattern, input_lower):
            result.update(size_info)
            break
    
    # 检测风格关键词
    for keyword, style in OFFICIAL_STYLES.items():
        if keyword in input_lower or keyword in user_input:
            result["style"] = style
            break
    
    return result


if __name__ == "__main__":
    # 测试
    test_prompts = [
        "深圳夜景",
        "生成一张美女照片",
        "生成5张赛博朋克海报",
        "可爱的小猫咪",
        "产品图",
        "古风美女",
        "粘土风格的照片",
        "电影质感",
    ]
    
    print("=" * 60)
    print("即梦AI 4.0 提示词优化测试")
    print("=" * 60)
    
    for p in test_prompts:
        parsed = parse_user_request(p)
        optimized = optimize_prompt(p)
        size = suggest_size(p)
        print(f"\n原始: {p}")
        print(f"解析: 单图={parsed['force_single']}, 尺寸={parsed.get('preset', 'auto')}, 风格={parsed.get('style', 'auto')}")
        print(f"优化: {optimized}")
        print(f"建议尺寸: {size['aspect']} ({size['width']}x{size['height']})")
