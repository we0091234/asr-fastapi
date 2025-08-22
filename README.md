# AudioFunASR - 语音转文本服务

基于 FunASR 的语音识别 API 服务，支持多种音频格式和语言的语音转文本功能。

## 🚀 快速开始

### 环境要求
- Python 3.12+
- CUDA 支持的 GPU（推荐）
- ffmpeg

### 安装依赖
```bash
# 使用 uv（推荐）
uv sync

# 或使用 pip
pip install -r requirements.txt
```

### 启动服务
```bash
# 使用启动脚本
./start.sh

# 或直接运行
uv run asr_server.py
```

服务将在 `http://localhost:9050` 启动

## 📋 API 接口

### 语音识别接口
```
POST /asr
```

**请求参数：**
- `audio`: 音频文件（multipart/form-data）

**支持的音频格式：**
- MP3, WAV, M4A, FLAC, AAC, OGG, WMA

**响应格式：**
```json
{
  "code": "2000",
  "msg": "succ",
  "text": "识别结果文本"
}
```

### 使用示例

#### Python 客户端
```python
# 使用 simple_requests.py
python simple_requests.py

# 或使用 simple_requests2.py（8000端口）
python simple_requests2.py
```

#### cURL
```bash
curl -X POST "http://localhost:9050/asr" \
  -F "audio=@audio.mp3"
```

## 🛠️ 项目结构

```
audiofunasr/
├── app/
│   ├── main.py          # FastAPI 应用主文件
│   ├── models.py        # 数据模型定义
│   ├── services.py      # 语音识别服务
│   └── utils.py         # 工具函数
├── SenseVoiceSmall/                 # 语音识别模型
├── speech_fsmn_vad_zh-cn-16k-common-pytorch/  # VAD 模型
├── asr_server.py       # 服务器启动脚本
├── start.sh           # 启动脚本
├── simple_requests.py  # 测试脚本
├── requirements.txt   # 依赖文件
└── pyproject.toml     # 项目配置
```

## 🔧 配置说明

### 模型配置
- **语音识别模型**: SenseVoiceSmall
- **VAD 模型**: speech_fsmn_vad_zh-cn-16k-common-pytorch
- **设备**: CUDA:0（自动回退到 CPU）

### 服务配置
- **端口**: 9050
- **主机**: 0.0.0.0
- **日志级别**: INFO
- **临时文件目录**: temp_uploads/

## 📊 性能特点

- **异步处理**: 使用 FastAPI 异步框架
- **自动清理**: 自动清理临时文件
- **错误处理**: 完善的异常处理机制
- **日志记录**: 详细的请求和处理日志

## 🐳 Docker 部署

### 构建镜像
```bash
docker build -t audiofunasr .
```

### 运行容器
```bash
docker run -p 9050:9050 audiofunasr
```

## 📝 开发说明

### 添加新功能
1. 在 `app/models.py` 中定义数据模型
2. 在 `app/services.py` 中实现业务逻辑
3. 在 `app/main.py` 中添加 API 端点
4. 更新相关文档

### 测试
```bash
# 运行测试脚本
python simple_requests.py

# 或手动测试
curl -X POST "http://localhost:9050/asr" -F "audio=@test.mp3"
```

## 🤝 贡献指南

1. Fork 本项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

## 📄 许可证

本项目采用 MIT 许可证。

## 📞 支持

如有问题或建议，请提交 Issue 或联系开发者。