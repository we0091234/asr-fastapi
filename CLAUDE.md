# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个基于 FunASR 的语音转文本 API 服务，支持多种语言的语音识别。项目使用 FastAPI 构建，提供简化的 RESTful API 接口，支持多种音频格式。

## 常用命令

### 启动服务
```bash
# 使用启动脚本（推荐）
./start.sh

# 直接运行服务器脚本
uv run asr_server.py

# 或使用 uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 9050 --reload
```

### 安装依赖
```bash
# 使用 pip
pip install -r requirements.txt

# 使用 uv（推荐）
uv sync
```

### 测试服务
```bash
# 使用测试脚本
python simple_requests.py        # 9050 端口
python simple_requests2.py       # 8000 端口

# 手动测试
curl -X POST "http://localhost:9050/asr" -F "audio=@audio.mp3"
```

### Docker 部署
```bash
# 构建镜像
docker build -t audiofunasr .

# 运行容器
docker run -p 9050:9050 audiofunasr
```

## 项目架构

### 核心模块结构
- `app/main.py`: FastAPI 应用入口，包含简化的 API 端点
- `app/services.py`: 语音识别服务类，处理模型加载和推理
- `app/models.py`: 简化的 Pydantic 数据模型定义
- `app/utils.py`: 简化的工具函数和日志管理

### 模型文件
- `SenseVoiceSmall/`: 主要的语音识别模型
- `speech_fsmn_vad_zh-cn-16k-common-pytorch/`: VAD (Voice Activity Detection) 模型

### 关键组件

#### 语音识别服务 (SpeechRecognitionService)
- 单例模式，在应用启动时自动加载模型
- 支持异步推理，避免阻塞主线程
- 使用固定的模型参数配置

#### 简化的 API 设计
- 单一 `/asr` 端点处理所有语音识别请求
- 统一的响应格式：`{code, msg, text}`
- 简化的错误处理机制

#### 日志系统
- 使用 loguru 进行结构化日志记录
- 按日期轮转日志文件
- 分别记录应用日志和错误日志

## 开发注意事项

### 依赖管理
- 项目使用 Python 3.12+
- 主要依赖：FunASR、PyTorch、FastAPI
- 支持使用 uv 进行依赖管理 (pyproject.toml)

### 简化配置
- **模型路径**: 硬编码为 `./SenseVoiceSmall`
- **VAD 模型**: 硬编码为 `./speech_fsmn_vad_zh-cn-16k-common-pytorch`
- **设备**: 固定为 CUDA:0
- **端口**: 固定为 9050
- **主机**: 固定为 0.0.0.0

### 音频格式支持
支持 MP3、WAV、M4A、FLAC、AAC、OGG、WMA 格式
文件大小限制：50MB

### 语言支持
- auto: 自动检测（默认）
- zh: 中文
- en: 英文  
- yue: 粤语
- ja: 日语
- ko: 韩语
- nospeech: 无语音检测

## API 接口

### 主要端点
- `GET /`: 根路径，返回服务信息
- `POST /asr`: 语音识别接口

### 请求参数
- `audio`: 音频文件（multipart/form-data）

### 响应格式
```json
{
  "code": "2000",
  "msg": "succ", 
  "text": "识别结果文本"
}
```

### 错误响应
```json
{
  "code": "3002",
  "msg": "错误信息",
  "text": ""
}
```

## 错误处理

- 全局异常处理器捕获所有未处理异常
- 文件格式和大小验证
- 详细的错误日志记录
- 统一的错误响应格式

## 部署相关

### 启动脚本
- `start.sh`: 简化的启动脚本，直接调用 `asr_server.py`
- `asr_server.py`: 服务器启动脚本，配置 uvicorn 参数

### Docker 支持
- 提供 Dockerfile 进行容器化部署
- 包含 ffmpeg 依赖
- 端口映射为 9050

### 临时文件管理
- 自动清理临时上传文件
- 使用 MD5 哈希生成安全的文件名
- 临时文件存储在 `temp_uploads/audio/` 目录

## 测试和调试

### 测试脚本
- `simple_requests.py`: 使用 9050 端口的测试脚本
- `simple_requests2.py`: 使用 8000 端口的测试脚本

### 日志文件
- 应用日志：`logs/app_YYYY-MM-DD.log`
- 错误日志：`logs/error_YYYY-MM-DD.log`

### 调试信息
服务会记录详细的处理时间信息：
- 文件接收时间
- 模型处理时间
- 总处理时间

## 新增文件

### asr_server.py
服务器启动脚本，包含 uvicorn 配置：
```python
uvicorn.run(
    "app.main:app",
    host="0.0.0.0",
    port=9050,
    reload=True
)
```

### dbhserver.py
另一个 Flask 版本的服务器，包含额外的功能：
- 语音授权验证
- 虚拟人 ID 生成
- 训练回调功能

## 主要变更

### 简化变更
1. **API 简化**: 从多个端点简化为单一的 `/asr` 端点
2. **响应格式**: 统一使用 `{code, msg, text}` 格式
3. **配置简化**: 移除复杂的环境变量配置
4. **端口变更**: 从 8000 改为 9050
5. **启动脚本**: 简化为直接调用 `asr_server.py`

### 功能增强
1. **更好的错误处理**: 统一的错误代码和消息
2. **详细日志**: 增加了处理时间统计
3. **文件管理**: 更安全的文件名生成和清理机制
4. **文本后处理**: 移除表情符号和特殊字符

## 重要提醒

1. 确保模型文件存在于正确的目录
2. 检查 CUDA 环境配置
3. 确保有足够的磁盘空间存储临时文件
4. 定期清理日志文件
5. 监控服务运行状态

# important-instruction-reminders
Do what has been asked; nothing more, nothing less.
NEVER create files unless they're absolutely necessary for achieving your goal.
ALWAYS prefer editing an existing file to creating a new one.
NEVER proactively create documentation files (*.md) or README files. Only create documentation files if explicitly requested by the User.