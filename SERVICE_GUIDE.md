# 语音转文本服务使用说明

## 项目结构
```
audiofunasr/
├── app/
│   ├── __init__.py          # 包初始化文件
│   ├── main.py             # FastAPI 应用主文件
│   ├── models.py           # 数据模型定义
│   ├── services.py         # 语音识别服务
│   └── utils.py            # 工具函数
├── SenseVoiceSmall/        # 语音识别模型
├── speech_fsmn_vad_zh-cn-16k-common-pytorch/  # VAD 模型
├── requirements.txt        # 项目依赖
├── .env                   # 环境配置
├── start.sh               # Linux/Mac 启动脚本
├── start.bat              # Windows 启动脚本
└── README.md              # 说明文档
```

## 安装和启动

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 启动服务
**Linux/Mac:**
```bash
./start.sh
```

**Windows:**
```cmd
start.bat
```

**或者直接使用 uvicorn:**
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. 验证服务
- 访问 http://localhost:8000/health 检查服务状态
- 访问 http://localhost:8000/docs 查看 API 文档

## API 接口

### 1. 健康检查
```
GET /health
```

### 2. 上传音频文件
```
POST /upload
Content-Type: multipart/form-data
```

### 3. 语音识别
```
POST /transcribe
Content-Type: multipart/form-data

参数：
- file: 音频文件
- language: 语言代码 (auto, zh, en, yue, ja, ko, nospeech)
- use_itn: 是否使用文本规范化 (true/false)
- batch_size_s: 批处理大小 (秒)
- merge_vad: 是否合并VAD结果 (true/false)
- merge_length_s: 合并长度 (秒)
```

### 4. 识别已上传文件
```
POST /transcribe-file?filename=xxx.mp3
```

## 支持的音频格式
- MP3
- WAV
- M4A
- FLAC
- AAC
- OGG
- WMA

## 请求示例

### 使用 curl
```bash
# 上传并识别音频文件
curl -X POST "http://localhost:8000/transcribe" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@audio.mp3" \
  -F "language=auto" \
  -F "use_itn=true"
```

### 使用 Python
```python
import requests

url = "http://localhost:8000/transcribe"
files = {"file": open("audio.mp3", "rb")}
data = {
    "language": "auto",
    "use_itn": True,
    "batch_size_s": 60,
    "merge_vad": True,
    "merge_length_s": 15
}

response = requests.post(url, files=files, data=data)
result = response.json()

if result["success"]:
    print(f"识别结果: {result['text']}")
    print(f"处理时间: {result['processing_time']:.2f}秒")
else:
    print(f"错误: {result['error']}")
```

## 响应格式

### 成功响应
```json
{
  "success": true,
  "text": "识别的文本内容",
  "processing_time": 1.23,
  "language_detected": "zh",
  "timestamp": "2024-01-01T12:00:00"
}
```

### 错误响应
```json
{
  "success": false,
  "error": "错误信息",
  "error_code": 400,
  "timestamp": "2024-01-01T12:00:00"
}
```

## 配置说明

### 环境变量 (.env)
- `MODEL_DIR`: 模型目录路径
- `VAD_MODEL`: VAD 模型目录路径
- `DEVICE`: 计算设备 (cuda:0, cpu)
- `HOST`: 服务监听地址
- `PORT`: 服务端口
- `MAX_FILE_SIZE`: 最大文件大小 (MB)
- `LOG_LEVEL`: 日志级别

### 日志文件
- `logs/app_YYYY-MM-DD.log`: 应用日志
- `logs/error_YYYY-MM-DD.log`: 错误日志

## 注意事项

1. 确保模型文件存在于指定目录
2. 音频文件大小不超过 50MB
3. 服务会自动清理临时文件
4. 生产环境请修改安全配置

## 故障排除

1. **模型加载失败**: 检查模型文件路径和权限
2. **CUDA 内存不足**: 减小批处理大小或使用 CPU
3. **音频格式不支持**: 检查文件格式是否在支持列表中
4. **端口被占用**: 修改 .env 文件中的 PORT 配置