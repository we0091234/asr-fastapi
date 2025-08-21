# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个基于 FunASR 的语音转文本 API 服务，支持多种语言的语音识别。项目使用 FastAPI 构建，提供 RESTful API 接口，支持多种音频格式。

## 常用命令

### 启动服务
```bash
# 使用启动脚本
./start.sh          # Linux/Mac
start.bat           # Windows

# 直接使用 uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 安装依赖
```bash
# 使用 pip
pip install -r requirements.txt

# 使用 uv (推荐)
uv sync
```

### 测试服务
```bash
# 健康检查
curl http://localhost:8000/health

# 查看 API 文档
curl http://localhost:8000/docs

# 使用客户端脚本测试
python upload_audio.py --health-check
python upload_audio.py audio.mp3 --language zh
```

### Docker 部署
```bash
# 构建镜像
docker build -t audiofunasr .

# 运行容器
docker run -p 8000:8000 audiofunasr
```

## 项目架构

### 核心模块结构
- `app/main.py`: FastAPI 应用入口，包含所有 API 端点
- `app/services.py`: 语音识别服务类，处理模型加载和推理
- `app/models.py`: Pydantic 数据模型定义
- `app/utils.py`: 工具函数和配置管理

### 模型文件
- `SenseVoiceSmall/`: 主要的语音识别模型
- `speech_fsmn_vad_zh-cn-16k-common-pytorch/`: VAD (Voice Activity Detection) 模型

### 关键组件

#### 语音识别服务 (SpeechRecognitionService)
- 单例模式，在应用启动时自动加载模型
- 支持异步推理，避免阻塞主线程
- 自动处理模型状态检查和错误恢复

#### 配置管理 (Config)
- 通过环境变量配置所有参数
- 支持模型路径、设备选择、文件大小限制等配置
- 默认使用 CUDA 设备，可回退到 CPU

#### 日志系统
- 使用 loguru 进行结构化日志记录
- 按日期轮转日志文件
- 分别记录应用日志和错误日志

## 开发注意事项

### 依赖管理
- 项目使用 Python 3.12+
- 主要依赖：FunASR、PyTorch、FastAPI
- 支持使用 uv 进行依赖管理 (pyproject.toml)

### 环境变量配置
- `MODEL_DIR`: 语音识别模型路径
- `VAD_MODEL`: VAD 模型路径  
- `DEVICE`: 计算设备 (cuda:0, cpu)
- `MAX_FILE_SIZE`: 最大文件大小 (MB)
- `HOST`/`PORT`: 服务监听地址和端口

### 音频格式支持
支持 MP3、WAV、M4A、FLAC、AAC、OGG、WMA 格式
最大文件大小 50MB

### 语言支持
- auto: 自动检测
- zh: 中文
- en: 英文  
- yue: 粤语
- ja: 日语
- ko: 韩语
- nospeech: 无语音检测

## API 接口

### 主要端点
- `GET /health`: 健康检查
- `POST /upload`: 文件上传
- `POST /transcribe`: 语音识别（上传+识别）
- `POST /transcribe-file`: 识别已上传文件
- `GET /model-info`: 获取模型信息

### 请求参数
- `language`: 语言代码
- `use_itn`: 是否使用文本规范化
- `batch_size_s`: 批处理大小
- `merge_vad`: 是否合并VAD结果
- `merge_length_s`: 合并长度

## 错误处理

- 全局异常处理器捕获所有未处理异常
- 文件格式和大小验证
- 详细的错误日志记录
- 被拒绝请求的日志追踪

## 部署相关

### 启动脚本
- `start.sh`: Linux/Mac 启动脚本
- `start.bat`: Windows 启动脚本
- 自动处理依赖检查和服务启动

### Docker 支持
- 提供 Dockerfile 进行容器化部署
- 包含健康检查配置
- 自动创建必要的目录结构

### 临时文件管理
- 自动清理临时上传文件
- 可配置清理时间间隔
- 安全的文件名生成