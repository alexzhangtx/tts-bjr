#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TTS 音色合成脚本 - 使用阿里云 DashScope 千问 TTS API
默认音色：北京 - 晓东
"""

import os
import sys
import json
import argparse
import requests
from pathlib import Path

# 阿里云 DashScope API 配置
DASHSCOPE_API_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"
DEFAULT_MODEL = "qwen3-tts-flash"
DEFAULT_VOICE = "Cherry"  # 北京 - 晓东音色
DEFAULT_LANGUAGE = "Chinese"

def synthesize_tts(text, voice=None, model=None, language=None, api_key=None, output_dir=None):
    """
    合成 TTS 音频
    
    Args:
        text: 要合成的文本
        voice: 音色名称（默认：Cherry/北京 - 晓东）
        model: 模型名称（默认：qwen3-tts-flash）
        language: 语种（默认：Chinese）
        api_key: API Key（默认从环境变量 DASHSCOPE_API_KEY 读取）
        output_dir: 输出目录（默认：当前目录）
    
    Returns:
        dict: 包含 audio_url, request_id, characters 等信息
    """
    # 参数默认值
    voice = voice or DEFAULT_VOICE
    model = model or DEFAULT_MODEL
    language = language or DEFAULT_LANGUAGE
    api_key = api_key or os.getenv("DASHSCOPE_API_KEY")
    output_dir = output_dir or os.getcwd()
    
    # 验证 API Key
    if not api_key:
        print("错误：未提供 API Key", file=sys.stderr)
        print("请设置环境变量 DASHSCOPE_API_KEY 或通过 --api-key 参数提供", file=sys.stderr)
        sys.exit(1)
    
    # 构建请求
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model,
        "input": {
            "text": text,
            "voice": voice,
            "language_type": language
        }
    }
    
    # 发送请求
    try:
        response = requests.post(DASHSCOPE_API_URL, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        result = response.json()
        
        # 检查响应状态
        if result.get("status_code") != 200:
            print(f"错误：API 返回失败 - {result.get('message', '未知错误')}", file=sys.stderr)
            sys.exit(1)
        
        # 提取音频 URL
        audio_url = result.get("output", {}).get("audio", {}).get("url")
        if not audio_url:
            print("错误：未返回音频 URL", file=sys.stderr)
            sys.exit(1)
        
        # 获取用量信息
        usage = result.get("usage", {})
        characters = usage.get("characters", 0)
        request_id = result.get("request_id", "unknown")
        
        # 下载音频文件
        output_filename = f"tts_{request_id[:8]}.wav"
        output_path = Path(output_dir) / output_filename
        
        print(f"正在下载音频到：{output_path}")
        audio_response = requests.get(audio_url, timeout=60)
        audio_response.raise_for_status()
        
        with open(output_path, "wb") as f:
            f.write(audio_response.content)
        
        # 返回结果
        return {
            "success": True,
            "audio_path": str(output_path),
            "audio_url": audio_url,
            "request_id": request_id,
            "characters": characters,
            "voice": voice,
            "model": model
        }
        
    except requests.exceptions.RequestException as e:
        print(f"网络错误：{e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"错误：{e}", file=sys.stderr)
        sys.exit(1)


def list_available_voices():
    """列出可用的音色"""
    # 根据阿里云文档，常见音色包括：
    voices = {
        "Cherry": "北京 - 晓东（默认）",
        "Alex": "英语男声",
        "Ella": "英语女声",
        "Stella": "英语女声（活泼）",
        "Xiaoxiao": "中文女声",
        "Yunxi": "中文男声",
        "Yunyang": "中文男声（新闻）",
    }
    print("\n可用音色列表：")
    print("-" * 40)
    for voice_id, description in voices.items():
        marker = " (默认)" if voice_id == DEFAULT_VOICE else ""
        print(f"  {voice_id:15} - {description}{marker}")
    print("-" * 40)
    print("\n更多音色请参考：https://help.aliyun.com/zh/model-studio/qwen-tts")


def main():
    parser = argparse.ArgumentParser(
        description="TTS 音色合成工具 - 使用阿里云千问 TTS API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  # 使用默认音色（北京 - 晓东）合成
  python tts_synthesize.py "你好，欢迎使用 TTS 服务"
  
  # 指定音色
  python tts_synthesize.py "Hello world" --voice Ella
  
  # 指定输出目录
  python tts_synthesize.py "测试文本" --output ./audio
  
  # 查看可用音色
  python tts_synthesize.py --list-voices

环境变量:
  DASHSCOPE_API_KEY  阿里云 DashScope API Key
        """
    )
    
    parser.add_argument("text", nargs="?", help="要合成的文本内容")
    parser.add_argument("--voice", "-v", default=DEFAULT_VOICE, help=f"音色名称（默认：{DEFAULT_VOICE}）")
    parser.add_argument("--model", "-m", default=DEFAULT_MODEL, help=f"模型名称（默认：{DEFAULT_MODEL}）")
    parser.add_argument("--language", "-l", default=DEFAULT_LANGUAGE, help=f"语种（默认：{DEFAULT_LANGUAGE}）")
    parser.add_argument("--api-key", "-k", help="API Key（也可通过环境变量 DASHSCOPE_API_KEY 设置）")
    parser.add_argument("--output", "-o", default=None, help="输出目录（默认：当前目录）")
    parser.add_argument("--list-voices", action="store_true", help="列出可用音色")
    
    args = parser.parse_args()
    
    # 列出可用音色
    if args.list_voices:
        list_available_voices()
        sys.exit(0)
    
    # 检查文本输入
    if not args.text:
        # 从标准输入读取
        if sys.stdin.isatty():
            print("错误：请提供要合成的文本", file=sys.stderr)
            print("用法：python tts_synthesize.py <文本> 或 echo '文本' | python tts_synthesize.py", file=sys.stderr)
            sys.exit(1)
        args.text = sys.stdin.read().strip()
    
    if not args.text:
        print("错误：文本内容为空", file=sys.stderr)
        sys.exit(1)
    
    # 创建输出目录
    if args.output:
        os.makedirs(args.output, exist_ok=True)
    
    # 执行合成
    print(f"正在合成 TTS...")
    print(f"  文本：{args.text[:50]}{'...' if len(args.text) > 50 else ''}")
    print(f"  音色：{args.voice}")
    print(f"  模型：{args.model}")
    print(f"  语种：{args.language}")
    
    result = synthesize_tts(
        text=args.text,
        voice=args.voice,
        model=args.model,
        language=args.language,
        api_key=args.api_key,
        output_dir=args.output
    )
    
    # 输出结果
    print("\n✅ 合成成功！")
    print(f"  音频文件：{result['audio_path']}")
    print(f"  字符数：{result['characters']}")
    print(f"  请求 ID: {result['request_id']}")
    
    # 输出 JSON 结果（便于程序调用）
    if os.getenv("TTS_OUTPUT_JSON"):
        print("\n" + json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
