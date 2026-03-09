#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
即梦AI 4.0 图片生成脚本
支持文生图、图生图，多图输出，自定义分辨率
集成智能提示词优化功能
"""
import json
import datetime
import hashlib
import hmac
import time
import requests
import os
import sys
import argparse

# 导入提示词优化模块
from prompt_optimizer import optimize_prompt, suggest_size, parse_user_request


# ==================== 配置区域 ====================
AK = os.environ.get('VOLCENGINE_AK', os.environ.get('VOLCENGINE_ACCESS_KEY', ''))
SK = os.environ.get('VOLCENGINE_SK', os.environ.get('VOLCENGINE_SECRET_KEY', ''))

HOST = "visual.volcengineapi.com"
ENDPOINT = "https://visual.volcengineapi.com"
REGION = "cn-north-1"
SERVICE = "cv"
WORKSPACE = os.path.expanduser("~/.openclaw/workspace")

# 确保workspace目录存在
os.makedirs(WORKSPACE, exist_ok=True)
# ==================== 配置结束 ====================


# 预设尺寸
PRESET_SIZES = {
    "1:1": {"width": 2048, "height": 2048},
    "4:3": {"width": 2304, "height": 1728},
    "3:2": {"width": 2496, "height": 1664},
    "16:9": {"width": 2560, "height": 1440},
    "21:9": {"width": 3024, "height": 1296},
    "1k": {"width": 1024, "height": 1024},
    "2k": {"width": 2048, "height": 2048},
    "4k": {"width": 4096, "height": 4096},
}


def sign(key, msg):
    """HMAC-SHA256签名"""
    return hmac.new(key, msg.encode('utf-8'), hashlib.sha256).digest()


def get_signature_key(key, dateStamp, regionName, serviceName):
    """获取签名字符串"""
    kDate = sign(key.encode('utf-8'), dateStamp)
    kRegion = sign(kDate, regionName)
    kService = sign(kRegion, serviceName)
    kSigning = sign(kService, 'request')
    return kSigning


def format_query(parameters):
    """格式化查询参数"""
    request_parameters_init = ''
    for key in sorted(parameters):
        request_parameters_init += key + '=' + parameters[key] + '&'
    return request_parameters_init[:-1]


def sign_v4_request(access_key, secret_key, service, req_query, req_body):
    """生成火山引擎V4签名并发送请求"""
    if not access_key or not secret_key:
        return {"error": "请设置VOLCENGINE_AK和VOLCENGINE_SK环境变量", "code": -1}

    t = datetime.datetime.utcnow()
    current_date = t.strftime('%Y%m%dT%H%M%SZ')
    datestamp = t.strftime('%Y%m%d')

    canonical_uri = '/'
    canonical_querystring = req_query
    signed_headers = 'content-type;host;x-content-sha256;x-date'
    payload_hash = hashlib.sha256(req_body.encode('utf-8')).hexdigest()
    content_type = 'application/json'

    canonical_headers = (
        f'content-type:{content_type}\n'
        f'host:{HOST}\n'
        f'x-content-sha256:{payload_hash}\n'
        f'x-date:{current_date}\n'
    )

    canonical_request = (
        f'POST\n'
        f'{canonical_uri}\n'
        f'{canonical_querystring}\n'
        f'{canonical_headers}\n'
        f'{signed_headers}\n'
        f'{payload_hash}'
    )

    algorithm = 'HMAC-SHA256'
    credential_scope = f'{datestamp}/{REGION}/{service}/request'

    string_to_sign = (
        f'{algorithm}\n'
        f'{current_date}\n'
        f'{credential_scope}\n'
        f'{hashlib.sha256(canonical_request.encode("utf-8")).hexdigest()}'
    )

    signing_key = get_signature_key(secret_key, datestamp, REGION, service)
    signature = hmac.new(signing_key, string_to_sign.encode('utf-8'), hashlib.sha256).hexdigest()

    authorization_header = (
        f'{algorithm} '
        f'Credential={access_key}/{credential_scope}, '
        f'SignedHeaders={signed_headers}, '
        f'Signature={signature}'
    )

    headers = {
        'X-Date': current_date,
        'Authorization': authorization_header,
        'X-Content-Sha256': payload_hash,
        'Content-Type': content_type
    }

    request_url = ENDPOINT + '?' + canonical_querystring

    try:
        r = requests.post(request_url, headers=headers, data=req_body, timeout=30)
        resp_str = r.text.replace("\\u0026", "&")
        return json.loads(resp_str)
    except Exception as err:
        return {"error": str(err), "code": -1}


def text_to_image(prompt: str,
                  width: int = None,
                  height: int = None,
                  scale: float = 0.5,
                  image_urls: list = None,
                  force_single: bool = False,
                  size: int = None):
    """文生图/图生图
    
    Args:
        prompt: 图片描述
        width: 图片宽度（可选，与height同时设置才生效）
        height: 图片高度（可选，与width同时设置才生效）
        scale: 文本影响程度 0-1
        image_urls: 图生图输入图片
        force_single: 是否强制只生成1张图片
        size: 图片面积（可选，width/height优先级更高）
    """
    query_params = {
        'Action': 'CVSync2AsyncSubmitTask',
        'Version': '2022-08-31',
    }
    formatted_query = format_query(query_params)

    body_params = {
        "req_key": "jimeng_t2i_v40",
        "prompt": prompt,
        "scale": scale,
        "force_single": force_single,
    }

    # 设置尺寸（width/height优先）
    if width and height:
        body_params["width"] = width
        body_params["height"] = height
    elif size:
        body_params["size"] = size

    if image_urls:
        body_params["image_urls"] = image_urls

    formatted_body = json.dumps(body_params)
    return sign_v4_request(AK, SK, SERVICE, formatted_query, formatted_body)


def query_task(task_id: str):
    """查询任务状态"""
    query_params = {
        'Action': 'CVSync2AsyncGetResult',
        'Version': '2022-08-31',
    }
    formatted_query = format_query(query_params)

    body_params = {
        "req_key": "jimeng_t2i_v40",
        "task_id": task_id,
        "req_json": json.dumps({"return_url": True})
    }

    formatted_body = json.dumps(body_params)
    return sign_v4_request(AK, SK, SERVICE, formatted_query, formatted_body)


def wait_for_result(task_id: str, max_wait: int = 300, interval: int = 5):
    """等待任务完成"""
    elapsed = 0
    while elapsed < max_wait:
        result = query_task(task_id)
        
        # 检查错误
        if result.get("code") != 10000:
            return result
        
        status = result.get("data", {}).get("status", "unknown")
        
        if status == "done":
            return result
        elif status == "failed":
            return {"error": "图片生成失败", "code": -1}
        
        time.sleep(interval)
        elapsed += interval
    
    return {"error": "等待超时", "code": -1}


def download_image(url: str, filename: str = None) -> str:
    """下载图片到workspace目录，自动压缩大文件以适配飞书限制"""
    MAX_SIZE = 10 * 1024 * 1024  # 10MB，飞书图片限制
    
    if not filename:
        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"jimeng_{timestamp}.jpg"
    
    filepath = os.path.join(WORKSPACE, filename)
    
    try:
        response = requests.get(url, timeout=60)
        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            # 检查文件大小，超过限制则自动压缩
            file_size = os.path.getsize(filepath)
            if file_size > MAX_SIZE:
                print(f"图片过大 ({file_size/1024/1024:.1f}MB)，自动压缩...")
                filepath = compress_image(filepath)
            
            return filepath
        else:
            print(f"下载失败: HTTP {response.status_code}")
            return None
    except Exception as e:
        print(f"下载失败: {e}")
        return None


def compress_image(filepath: str, max_size_mb: int = 9) -> str:
    """压缩图片确保不超过指定大小"""
    from PIL import Image
    
    max_size = max_size_mb * 1024 * 1024
    img = Image.open(filepath)
    
    # 转换为 RGB 模式（如果是 RGBA）
    if img.mode in ('RGBA', 'P'):
        img = img.convert('RGB')
    
    # 逐步降低质量和尺寸直到符合要求
    quality = 95
    scale = 1.0
    
    output_path = filepath
    
    while os.path.getsize(output_path) > max_size and quality > 50:
        # 降低质量
        quality -= 10
        new_path = filepath.replace('.jpg', '_compressed.jpg')
        img.save(new_path, 'JPEG', quality=quality)
        output_path = new_path
    
    # 如果还是太大，降低分辨率
    while os.path.getsize(output_path) > max_size and scale > 0.3:
        scale -= 0.1
        new_w = int(img.width * scale)
        new_h = int(img.height * scale)
        resized = img.resize((new_w, new_h), Image.LANCZOS)
        new_path = filepath.replace('.jpg', '_compressed.jpg')
        resized.save(new_path, 'JPEG', quality=85)
        output_path = new_path
    
    final_size = os.path.getsize(output_path)
    print(f"压缩完成: {final_size/1024/1024:.1f}MB")
    
    # 删除原文件（如果压缩后生成了新文件）
    if output_path != filepath and os.path.exists(filepath):
        os.remove(filepath)
    
    return output_path


def generate_image(prompt: str, 
                   width: int = None, 
                   height: int = None,
                   scale: float = 0.5,
                   image_urls: list = None,
                   force_single: bool = False,
                   size: int = None,
                   auto_download: bool = True,
                   output_count: int = None):
    """生成图片主函数
    
    Args:
        prompt: 图片描述
        width: 图片宽度
        height: 图片高度
        scale: 文本影响程度 0-1
        image_urls: 图生图输入图片
        force_single: 是否强制只生成1张图片
        size: 图片面积
        auto_download: 是否自动下载图片
        output_count: 期望输出图片数量（用于验证）
    
    Returns:
        dict: 包含 image_urls, local_paths 等信息
    """
    print(f"正在生成图片: {prompt[:50]}...")
    if width and height:
        print(f"尺寸: {width}x{height} (16:9)")
    elif size:
        print(f"面积: {size}")
    if force_single:
        print("模式: 单图输出")
    
    # 提交任务
    result = text_to_image(prompt, width, height, scale, image_urls, force_single, size)
    
    if result.get("code") != 10000:
        error_msg = result.get("message", result.get("error", "未知错误"))
        print(f"提交任务失败: {error_msg}")
        return result
    
    task_id = result.get("data", {}).get("task_id")
    if not task_id:
        return {"error": "未获取到task_id", "code": -1}
    
    print(f"任务ID: {task_id}, 等待生成中...")
    
    # 等待结果
    final_result = wait_for_result(task_id)
    
    if final_result.get("code") == 10000:
        image_urls = final_result.get("data", {}).get("image_urls", [])
        if image_urls:
            actual_count = len(image_urls)
            print(f"✓ 生成完成，共 {actual_count} 张图片")
            
            result = {
                "image_urls": image_urls,
                "count": actual_count,
                "code": 10000
            }
            
            # 自动下载
            if auto_download:
                print("正在下载图片...")
                local_paths = []
                for i, url in enumerate(image_urls):
                    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
                    filename = f"jimeng_{timestamp}_{i+1}.jpg"
                    filepath = download_image(url, filename)
                    if filepath:
                        local_paths.append(filepath)
                        print(f"  ✓ [{i+1}/{actual_count}] {filepath}")
                    else:
                        print(f"  ✗ [{i+1}/{actual_count}] 下载失败")
                
                result["local_paths"] = local_paths
                result["local_count"] = len(local_paths)
            
            return result
    
    return final_result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='即梦AI 4.0 图片生成')
    parser.add_argument('prompt', nargs='?', help='图片描述（可选，不填则使用智能提示词）')
    parser.add_argument('--width', type=int, help='图片宽度 (如: 2560)')
    parser.add_argument('--height', type=int, help='图片高度 (如: 1440)')
    parser.add_argument('--size', type=int, help='图片面积 (如: 2048x2048=4194304)')
    parser.add_argument('--scale', type=float, default=0.5, help='文本影响程度 0-1 (默认0.5)')
    parser.add_argument('--image-urls', help='图生图输入图片URL（逗号分隔）')
    parser.add_argument('--single', action='store_true', help='强制只生成1张图片')
    parser.add_argument('--no-download', action='store_true', help='不自动下载图片')
    parser.add_argument('--preset', choices=list(PRESET_SIZES.keys()), help='预设尺寸 (16:9, 4:3, 21:9, 1k, 2k, 4k)')
    parser.add_argument('--no-optimize', action='store_true', help='禁用智能提示词优化')
    
    args = parser.parse_args()
    
    # ========== 智能提示词优化 ==========
    user_prompt = args.prompt or "精美的图片"
    
    # 解析用户请求，提取尺寸等参数
    parsed = parse_user_request(user_prompt)
    
    # 如果用户没有明确指定尺寸，使用智能推荐的尺寸
    width = args.width
    height = args.height
    if not width and not height and not args.preset:
        # 使用智能推荐的尺寸
        recommended = suggest_size(user_prompt)
        width = recommended["width"]
        height = recommended["height"]
        print(f"🎨 智能推荐尺寸: {recommended['aspect']} ({width}x{height})")
    
    # 处理预设尺寸
    if args.preset and args.preset in PRESET_SIZES:
        width = PRESET_SIZES[args.preset]["width"]
        height = PRESET_SIZES[args.preset]["height"]
        print(f"使用预设尺寸: {args.preset} = {width}x{height}")
    
    # 智能优化提示词
    if not args.no_optimize:
        optimized_prompt = optimize_prompt(user_prompt)
        if optimized_prompt != user_prompt:
            print(f"📝 提示词优化:")
            print(f"   原始: {user_prompt}")
            print(f"   优化: {optimized_prompt}")
            final_prompt = optimized_prompt
        else:
            final_prompt = user_prompt
    else:
        final_prompt = user_prompt
    
    # 判断是否单图（用户明确指定或智能判断）
    force_single = args.single
    if not force_single and parsed.get('force_single'):
        force_single = True
        print("🖼️ 智能判断: 单图输出")
    
    image_urls = args.image_urls.split(',') if args.image_urls else None
    
    result = generate_image(
        final_prompt, 
        width, 
        height,
        args.scale,
        image_urls, 
        force_single=force_single,
        size=args.size,
        auto_download=not args.no_download
    )
    
    print("\n=== 结果 ===")
    print(json.dumps(result, indent=2, ensure_ascii=False))
