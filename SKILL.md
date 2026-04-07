---
name: tts-bjr
description: 阿里云 TTS 音色合成技能。使用阿里云 DashScope 千问 TTS API 将文本转换为语音，默认音色为北京 - 晓东（Cherry）。支持多种音色选择、多语种合成、流式输出。当用户需要将文字转为语音、生成音频文件、TTS 合成、语音播报时使用此技能。
---

# TTS 音色合成技能 (tts-bjr)

使用阿里云 DashScope 千问 TTS API 进行语音合成，默认音色为**北京 - 晓东**（Cherry）。

## 快速开始

### 1. 配置 API Key

使用前需设置阿里云 DashScope API Key：

```bash
# 设置环境变量（推荐）
setx DASHSCOPE_API_KEY "sk-xxx"

# 或在命令中直接指定
py tts_synthesize.py "文本内容" --api-key sk-xxx
```

获取 API Key: https://help.aliyun.com/zh/model-studio/get-api-key

### 2. 基本用法

```bash
# 使用默认音色（北京 - 晓东）合成
py scripts\tts_synthesize.py "你好，欢迎使用 TTS 服务"

# 从文件读取文本
type input.txt | py scripts\tts_synthesize.py

# 指定输出目录
py scripts\tts_synthesize.py "测试文本" --output ./audio
```

### 3. 查看可用音色

```bash
py scripts\tts_synthesize.py --list-voices
```

## 核心功能

### 音色选择

| 音色 ID | 描述 | 适用场景 |
|---------|------|----------|
| Cherry | 北京 - 晓东（默认） | 通用、亲切自然 |
| Alex | 英语男声 | 英文内容 |
| Ella | 英语女声 | 英文内容、温柔 |
| Stella | 英语女声（活泼） | 英文内容、活力 |
| Xiaoxiao | 中文女声 | 中文内容、温柔 |
| Yunxi | 中文男声 | 中文内容、稳重 |
| Yunyang | 中文男声（新闻） | 新闻播报、正式 |

### 参数说明

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--voice` | `-v` | 音色名称 | Cherry |
| `--model` | `-m` | 模型名称 | qwen3-tts-flash |
| `--language` | `-l` | 语种 | Chinese |
| `--api-key` | `-k` | API Key | 环境变量 DASHSCOPE_API_KEY |
| `--output` | `-o` | 输出目录 | 当前目录 |
| `--list-voices` | - | 列出可用音色 | - |

### 支持语种

- Chinese（中文）
- English（英语）
- German（德语）
- Italian（意大利语）
- Portuguese（葡萄牙语）
- Spanish（西班牙语）
- Japanese（日语）
- Korean（韩语）
- French（法语）
- Russian（俄语）
- Auto（自动检测）

## 使用场景

### 场景 1：生成语音播报

```bash
py scripts\tts_synthesize.py "那我来给大家推荐一款 T 恤，这款呢真的是超级好看" --voice Cherry
```

### 场景 2：多语种混合

```bash
py scripts\tts_synthesize.py "Hello, 大家好！Welcome to our presentation." --language Auto
```

### 场景 3：批量合成

```bash
# 创建批量脚本
@echo off
for /f "delims=" %%i in (texts.txt) do (
    py scripts\tts_synthesize.py "%%i" --output ./batch_output
)
```

## 输出格式

- **文件格式**: WAV
- **采样率**: 24kHz
- **有效期**: 音频 URL 有效期 24 小时
- **文件大小**: 根据文本长度而定

## 错误处理

### 常见错误

| 错误信息 | 原因 | 解决方案 |
|----------|------|----------|
| 未提供 API Key | 未配置 API Key | 设置环境变量或传入 --api-key |
| API 返回失败 | API Key 无效/额度不足 | 检查 API Key 或账户余额 |
| 网络错误 | 网络连接问题 | 检查网络连接 |
| 文本内容为空 | 未提供文本 | 提供要合成的文本内容 |

## 高级功能

### 指令控制（需使用 qwen3-tts-instruct-flash 模型）

```bash
py scripts\tts_synthesize.py "这款产品超级好用" --model qwen3-tts-instruct-flash --instructions "语速较快，带有明显的上扬语调，适合介绍时尚产品"
```

### 流式输出

脚本默认等待完整音频后下载。如需流式处理，请参考阿里云文档实现实时播放。

## API 参考

- **模型文档**: https://help.aliyun.com/zh/model-studio/qwen-tts
- **音色列表**: https://help.aliyun.com/zh/model-studio/qwen-tts#bac280ddf5a1u
- **API Key 获取**: https://help.aliyun.com/zh/model-studio/get-api-key
- **错误码**: https://help.aliyun.com/zh/model-studio/error-code

## 注意事项

1. **文本长度限制**: 千问-TTS 模型最长输入为 512 Token
2. **API 调用频率**: 请遵守阿里云的速率限制
3. **音频有效期**: 生成的音频 URL 有效期为 24 小时，请及时下载
4. **费用**: 按字符数计费，具体价格参考阿里云官网

## 故障排查

### 检查 API Key 是否有效

```bash
# 测试 API Key
curl -X POST 'https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' ^
  -H "Authorization: Bearer sk-xxx" ^
  -H 'Content-Type: application/json' ^
  -d "{\"model\":\"qwen3-tts-flash\",\"input\":{\"text\":\"测试\",\"voice\":\"Cherry\"}}"
```

### 检查 Python 环境

```bash
# 确保安装了 requests 库
pip install requests
```

---

**默认音色**: 北京 - 晓东（Cherry）🎵
**API 提供商**: 阿里云 DashScope
