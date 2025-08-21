# 语音文件上传脚本

这个脚本用于与语音转文本服务交互，支持上传音频文件并进行语音识别。

## 文件说明

### upload_audio.py
主要的客户端脚本，提供以下功能：
- 健康检查
- 文件上传
- 语音识别
- 多种参数配置

### example_usage.py
使用示例和说明文档。

## 使用方法

### 基本用法
```bash
# 直接识别音频文件
python upload_audio.py audio.mp3

# 指定语言
python upload_audio.py audio.mp3 --language zh

# 禁用ITN规范化
python upload_audio.py audio.mp3 --no-itn
```

### 高级用法
```bash
# 先上传文件再识别
python upload_audio.py audio.mp3 --mode upload-first

# 自定义批处理大小
python upload_audio.py audio.mp3 --batch-size 30

# 指定服务地址
python upload_audio.py audio.mp3 --url http://192.168.1.100:8000
```

### 健康检查
```bash
# 检查服务状态
python upload_audio.py --health-check
```

## 支持的格式

### 音频格式
- MP3 (.mp3)
- WAV (.wav)
- M4A (.m4a)
- FLAC (.flac)
- AAC (.aac)
- OGG (.ogg)
- WMA (.wma)

### 语言选项
- auto: 自动检测（默认）
- zh: 中文
- en: 英文
- yue: 粤语
- ja: 日语
- ko: 韩语
- nospeech: 无语音

## 参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--url` | http://localhost:8000 | 服务地址 |
| `--language` | auto | 识别语言 |
| `--no-itn` | False | 禁用ITN文本规范化 |
| `--batch-size` | 60 | 批处理大小（秒） |
| `--no-merge-vad` | False | 禁用VAD结果合并 |
| `--merge-length` | 15 | 合并长度（秒） |
| `--mode` | direct | 上传模式 |

## 输出示例

```
✅ 服务状态: healthy
✅ 模型状态: 已加载
🎤 开始识别文件: test_audio.mp3
🌐 识别语言: zh
⚙️  ITN规范化: 启用
✅ 识别成功!
⏱️  处理时间: 2.34 秒
🔍 检测语言: zh
📝 识别结果:
   你好，这是一个语音识别测试。
```

## 错误处理

脚本包含完整的错误处理机制：
- 文件不存在检查
- 格式支持检查
- 服务连接检查
- 详细的错误信息显示

## 依赖要求

```bash
pip install requests
```

## 注意事项

1. 确保语音转文本服务正在运行
2. 音频文件大小不超过50MB
3. 支持的音频格式见上表
4. 网络连接正常