# AudioFunASR 服务部署指南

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
├── asr_server.py           # 服务器启动脚本
├── start.sh               # 启动脚本
├── simple_requests.py      # 测试脚本
└── logs/                  # 日志目录
```

## 安装和启动

### 1. 环境要求
- Python 3.12+
- CUDA 支持的 GPU（推荐）
- ffmpeg

### 2. 安装依赖
```bash
# 使用 pip
pip install -r requirements.txt

# 使用 uv（推荐）
uv sync
```

### 3. 启动服务
**推荐方式：**
```bash
./start.sh
```

**其他方式：**
```bash
# 直接运行服务器脚本
uv run asr_server.py

# 或使用 uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 9050 --reload
```

### 4. 验证服务
- 服务地址：http://localhost:9050
- API 接口：http://localhost:9050/asr
- 根路径：http://localhost:9050/

## API 接口

### 语音识别接口
```
POST /asr
Content-Type: multipart/form-data
```

**参数：**
- `audio`: 音频文件

**支持的音频格式：**
- MP3, WAV, M4A, FLAC, AAC, OGG, WMA

## 请求示例

### 使用 curl
```bash
# 语音识别
curl -X POST "http://localhost:9050/asr" \
  -F "audio=@audio.mp3"
```

### 使用 Python
```python
import requests

url = "http://localhost:9050/asr"
with open("audio.mp3", "rb") as f:
    files = {"audio": f}
    response = requests.post(url, files=files)
    result = response.json()

if result["code"] == "2000":
    print(f"识别结果: {result['text']}")
else:
    print(f"错误: {result['msg']}")
```

### 使用测试脚本
```bash
# 使用 9050 端口
python simple_requests.py

# 使用 8000 端口
python simple_requests2.py
```

## 响应格式

### 成功响应
```json
{
  "code": "2000",
  "msg": "succ",
  "text": "识别的文本内容"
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

## 配置说明

### 固定配置
- **模型路径**: `./SenseVoiceSmall`
- **VAD 模型**: `./speech_fsmn_vad_zh-cn-16k-common-pytorch`
- **计算设备**: `cuda:0`
- **服务端口**: `9050`
- **主机地址**: `0.0.0.0`

### 模型参数
- **语言**: 自动检测 (auto)
- **文本规范化**: 启用 (use_itn=True)
- **批处理大小**: 60 秒
- **VAD 合并**: 启用 (merge_vad=True)
- **合并长度**: 15 秒

### 日志文件
- `logs/app_YYYY-MM-DD.log`: 应用日志
- `logs/error_YYYY-MM-DD.log`: 错误日志

## Docker 部署

### 1. 构建镜像
```bash
docker build -t audiofunasr .
```

### 2. 运行容器
```bash
docker run -p 9050:9050 audiofunasr
```

### 3. 验证容器
```bash
# 测试服务
curl -X POST "http://localhost:9050/asr" \
  -F "audio=@test.mp3"
```

## 性能优化

### 1. GPU 配置
确保 CUDA 环境正确配置：
```bash
# 检查 CUDA
nvidia-smi

# 检查 PyTorch CUDA 支持
python -c "import torch; print(torch.cuda.is_available())"
```

### 2. 内存管理
- 监控 GPU 内存使用
- 处理大文件时注意内存限制
- 定期清理临时文件

### 3. 并发处理
服务支持异步处理，可以处理多个并发请求。

## 监控和日志

### 1. 服务监控
```bash
# 检查服务状态
curl http://localhost:9050/

# 查看进程
ps aux | grep uvicorn

# 查看端口占用
lsof -i :9050
```

### 2. 日志查看
```bash
# 查看应用日志
tail -f logs/app_$(date +%Y-%m-%d).log

# 查看错误日志
tail -f logs/error_$(date +%Y-%m-%d).log
```

### 3. 性能监控
服务会记录详细的处理时间：
- 文件接收时间
- 模型处理时间
- 总处理时间

## 故障排除

### 1. 服务启动失败
**问题**: 模型目录不存在
```bash
# 检查模型目录
ls -la SenseVoiceSmall/
ls -la speech_fsmn_vad_zh-cn-16k-common-pytorch/

# 确保在正确目录
pwd
```

### 2. 端口占用
**问题**: 端口 9050 被占用
```bash
# 查看端口占用
lsof -i :9050

# 修改端口（编辑 asr_server.py）
uvicorn.run("app.main:app", host="0.0.0.0", port=9051, reload=True)
```

### 3. CUDA 问题
**问题**: CUDA 不可用
```bash
# 检查 CUDA 环境
python -c "import torch; print(torch.cuda.is_available())"

# 如果没有 GPU，服务会自动回退到 CPU
```

### 4. 文件处理失败
**问题**: 音频格式不支持
```bash
# 检查文件格式
file audio.mp3

# 支持的格式：mp3, wav, m4a, flac, aac, ogg, wma
```

### 5. 识别结果不准确
**问题**: 识别结果质量差
- 检查音频质量
- 确保音频清晰无噪音
- 尝试不同的音频文件

## 安全注意事项

1. **文件上传限制**: 
   - 最大文件大小 50MB
   - 仅支持指定音频格式

2. **网络安全**:
   - 生产环境建议使用 HTTPS
   - 考虑添加认证机制

3. **资源管理**:
   - 监控磁盘空间使用
   - 定期清理临时文件
   - 监控内存使用情况

## 生产环境部署

### 1. 使用进程管理器
```bash
# 使用 systemd
sudo systemctl start audiofunasr

# 使用 supervisor
supervisorctl start audiofunasr
```

### 2. 反向代理配置
```nginx
# Nginx 配置示例
server {
    listen 80;
    server_name your-domain.com;
    
    location /asr {
        proxy_pass http://localhost:9050;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        
        # 文件上传大小限制
        client_max_body_size 50M;
        
        # 超时设置
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }
}
```

### 3. 负载均衡
对于高并发场景，可以部署多个服务实例并使用负载均衡器。

## 备份和恢复

### 1. 模型文件备份
```bash
# 备份模型文件
tar -czf models_backup.tar.gz SenseVoiceSmall/ speech_fsmn_vad_zh-cn-16k-common-pytorch/
```

### 2. 配置文件备份
```bash
# 备份配置文件
cp -r app/ config_backup/
```

### 3. 日志备份
```bash
# 备份日志文件
tar -czf logs_backup.tar.gz logs/
```

## 联系支持

如果遇到问题：
1. 检查本文档的故障排除部分
2. 查看服务日志文件
3. 确认环境配置正确
4. 检查网络连接和防火墙设置

**版本**: 1.0.0  
**最后更新**: 2024-01-01