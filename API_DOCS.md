# AudioFunASR API 文档

## 目录

1. [服务概述](#服务概述)
2. [快速开始](#快速开始)
3. [API 接口详情](#api-接口详情)
4. [请求/响应格式](#请求响应格式)
5. [错误处理](#错误处理)
6. [代码示例](#代码示例)
7. [常见问题](#常见问题)

---

## 服务概述

AudioFunASR 是一个基于 FastAPI 和 FunASR 的语音识别服务，提供高效、准确的音频文件转文本功能。

### 主要特性

- 🎤 **多格式支持**: 支持 MP3, WAV, M4A, FLAC, AAC, OGG, WMA 等音频格式
- 🌍 **多语言识别**: 支持中文、英文、粤语、日语、韩语等多种语言
- ⚡ **异步处理**: 基于 FastAPI 的异步架构，支持高并发
- 📊 **详细日志**: 完整的请求日志和错误追踪
- 🔧 **灵活配置**: 支持多种参数配置，满足不同场景需求

### 技术规格

- **框架**: FastAPI 0.104.1
- **语音识别**: FunASR (>=1.2.7)
- **深度学习**: PyTorch (>=2.0.0)
- **最大文件大小**: 50MB (可配置)
- **默认端口**: 8000

---

## 快速开始

### 1. 启动服务

```bash
# 安装依赖
pip install -r requirements.txt

# 启动服务
python -m app.main
```

### 2. 服务地址

- **本地服务**: `http://localhost:8000`
- **API 文档**: `http://localhost:8000/docs`
- **健康检查**: `http://localhost:8000/health`

### 3. 快速测试

```bash
# 使用 curl 测试
curl -X POST "http://localhost:8000/transcribe" \
  -F "file=@test.mp3" \
  -F "language=auto"
```

---

## API 接口详情

### 1. 服务信息

**GET** `/`

获取服务基本信息。

**响应示例**:
```json
{
  "message": "语音转文本服务",
  "version": "1.0.0",
  "docs": "/docs",
  "health": "/health"
}
```

### 2. 健康检查

**GET** `/health`

检查服务状态和模型加载情况。

**响应示例**:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "timestamp": "2024-01-01T12:00:00.000Z"
}
```

### 3. 文件上传

**POST** `/upload`

上传音频文件到服务器。

**请求参数**:
- `file` (文件): 音频文件

**响应示例**:
```json
{
  "success": true,
  "filename": "test_20240101_120000_12345678.mp3",
  "file_size": 1024000,
  "content_type": "audio/mpeg",
  "upload_time": "2024-01-01T12:00:00.000Z"
}
```

### 4. 语音识别

**POST** `/transcribe`

直接上传音频文件并进行语音识别。

**请求参数**:
- `file` (文件): 音频文件
- `language` (可选): 识别语言，默认为 "auto"
- `use_itn` (可选): 是否使用文本规范化，默认为 true
- `batch_size_s` (可选): 批处理大小（秒），默认为 60
- `merge_vad` (可选): 是否合并VAD结果，默认为 true
- `merge_length_s` (可选): 合并长度（秒），默认为 15

**响应示例**:
```json
{
  "success": true,
  "text": "这是识别出的文本内容",
  "processing_time": 2.5,
  "language_detected": "zh",
  "timestamp": "2024-01-01T12:00:00.000Z"
}
```

### 5. 识别已上传文件

**POST** `/transcribe-file`

对已上传的文件进行语音识别。

**请求参数**:
- `filename` (字符串): 已上传的文件名
- `language` (可选): 识别语言，默认为 "auto"
- `use_itn` (可选): 是否使用文本规范化，默认为 true
- `batch_size_s` (可选): 批处理大小（秒），默认为 60
- `merge_vad` (可选): 是否合并VAD结果，默认为 true
- `merge_length_s` (可选): 合并长度（秒），默认为 15

**响应示例**:
```json
{
  "success": true,
  "text": "这是识别出的文本内容",
  "processing_time": 2.5,
  "language_detected": "zh",
  "timestamp": "2024-01-01T12:00:00.000Z"
}
```

### 6. 模型信息

**GET** `/model-info`

获取当前加载的模型信息。

**响应示例**:
```json
{
  "model_loaded": true,
  "model_dir": "./SenseVoiceSmall",
  "vad_model": "./speech_fsmn_vad_zh-cn-16k-common-pytorch",
  "device": "cuda:0",
  "max_single_segment_time": 30000
}
```

---

## 请求/响应格式

### 支持的音频格式

- **MP3** (.mp3)
- **WAV** (.wav)
- **M4A** (.m4a)
- **FLAC** (.flac)
- **AAC** (.aac)
- **OGG** (.ogg)
- **WMA** (.wma)

### 语言参数选项

| 语言代码 | 语言名称 | 说明 |
|---------|---------|------|
| `auto` | 自动检测 | 自动识别语言 |
| `zh` | 中文 | 中文识别 |
| `en` | 英文 | 英文识别 |
| `yue` | 粤语 | 粤语识别 |
| `ja` | 日语 | 日语识别 |
| `ko` | 韩语 | 韩语识别 |
| `nospeech` | 无语音 | 检测无语音片段 |

### 请求参数说明

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `language` | string | "auto" | 识别语言 |
| `use_itn` | boolean | true | 是否使用文本规范化 |
| `batch_size_s` | integer | 60 | 批处理大小（1-300秒） |
| `merge_vad` | boolean | true | 是否合并VAD结果 |
| `merge_length_s` | integer | 15 | 合并长度（1-60秒） |

### 响应数据结构

#### HTTP 状态码说明
- **200 OK**: 请求已成功处理，无论识别成功与否
- **500 Internal Server Error**: 服务器内部错误（仅在全局异常处理时返回）

#### 成功响应
```json
{
  "success": true,
  "text": "识别结果文本",
  "processing_time": 2.5,
  "language_detected": "zh",
  "timestamp": "2024-01-01T12:00:00.000Z"
}
```

#### 错误响应
```json
{
  "success": false,
  "error": "错误信息",
  "error_code": 400,
  "timestamp": "2024-01-01T12:00:00.000Z"
}
```

**注意**: API 使用统一的 HTTP 200 状态码响应，具体的成功或失败状态通过响应体中的 `success` 字段来判断。`error_code` 字段提供详细的错误类型信息。

---

## 错误处理

### 错误代码列表

| 错误代码 | 说明 | 常见原因 |
|---------|------|----------|
| 400 | 请求参数错误 | 文件格式不支持、文件大小超限 |
| 404 | 文件不存在 | 指定的文件名不存在 |
| 500 | 服务器内部错误 | 模型加载失败、处理异常 |

### 常见错误及解决方案

#### 1. 文件格式不支持
```json
{
  "success": false,
  "error": "不支持的文件格式: .xyz",
  "error_code": 400
}
```

**解决方案**: 检查文件格式，确保使用支持的音频格式。

#### 2. 文件大小超限
```json
{
  "success": false,
  "error": "文件大小超过限制（最大 50MB）",
  "error_code": 400
}
```

**解决方案**: 压缩音频文件或修改配置中的 `MAX_FILE_SIZE`。

#### 3. 模型未加载
```json
{
  "success": false,
  "error": "模型未加载",
  "error_code": 500
}
```

**解决方案**: 检查模型文件是否存在，重新启动服务。

---

## 代码示例

### Python 示例

#### 1. 基本调用
```python
import requests

# 语音识别
url = "http://localhost:8000/transcribe"
with open('audio.mp3', 'rb') as f:
    files = {'file': ('audio.mp3', f, 'audio/mpeg')}
    data = {
        'language': 'auto',
        'use_itn': True
    }
    response = requests.post(url, files=files, data=data)
    result = response.json()
    print(result['text'])
```

#### 2. 完整示例
```python
import requests
import json

class AudioFunASRClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def transcribe(self, audio_file, language="auto", use_itn=True, **kwargs):
        """语音识别"""
        url = f"{self.base_url}/transcribe"
        
        with open(audio_file, 'rb') as f:
            files = {'file': (audio_file, f)}
            data = {
                'language': language,
                'use_itn': use_itn,
                **kwargs
            }
            
            response = requests.post(url, files=files, data=data)
            return response.json()
    
    def health_check(self):
        """健康检查"""
        url = f"{self.base_url}/health"
        response = requests.get(url)
        return response.json()
    
    def upload_file(self, audio_file):
        """上传文件"""
        url = f"{self.base_url}/upload"
        
        with open(audio_file, 'rb') as f:
            files = {'file': (audio_file, f)}
            response = requests.post(url, files=files)
            return response.json()

# 使用示例
client = AudioFunASRClient()

# 检查服务状态
health = client.health_check()
print(f"服务状态: {health['status']}")

# 语音识别
result = client.transcribe(
    'test.mp3',
    language='zh',
    use_itn=True
)

if result['success']:
    print(f"识别结果: {result['text']}")
    print(f"处理时间: {result['processing_time']}s")
    print(f"检测语言: {result['language_detected']}")
else:
    print(f"识别失败: {result['error']}")
```

### cURL 示例

#### 1. 基本调用
```bash
curl -X POST "http://localhost:8000/transcribe" \
  -F "file=@audio.mp3" \
  -F "language=auto" \
  -F "use_itn=true"
```

#### 2. 完整示例
```bash
#!/bin/bash

# 健康检查
echo "检查服务状态..."
curl -s "http://localhost:8000/health" | jq .

# 语音识别
echo "开始语音识别..."
curl -X POST "http://localhost:8000/transcribe" \
  -F "file=@test.mp3" \
  -F "language=zh" \
  -F "use_itn=true" \
  -F "batch_size_s=60" | jq .

# 上传文件
echo "上传文件..."
curl -X POST "http://localhost:8000/upload" \
  -F "file=@test.mp3" | jq .
```

### JavaScript 示例

#### 1. 浏览器端
```javascript
async function transcribeAudio(audioFile, options = {}) {
    const formData = new FormData();
    formData.append('file', audioFile);
    
    // 添加可选参数
    Object.keys(options).forEach(key => {
        formData.append(key, options[key]);
    });
    
    try {
        const response = await fetch('http://localhost:8000/transcribe', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            console.log('识别结果:', result.text);
            console.log('处理时间:', result.processing_time + 's');
            return result;
        } else {
            console.error('识别失败:', result.error);
            throw new Error(result.error);
        }
    } catch (error) {
        console.error('请求失败:', error);
        throw error;
    }
}

// 使用示例
const fileInput = document.getElementById('audio-file');
fileInput.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (file) {
        try {
            const result = await transcribeAudio(file, {
                language: 'auto',
                use_itn: true
            });
            // 处理结果
        } catch (error) {
            // 处理错误
        }
    }
});
```

#### 2. Node.js 示例
```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

class AudioFunASRClient {
    constructor(baseURL = 'http://localhost:8000') {
        this.baseURL = baseURL;
    }
    
    async transcribe(audioFile, options = {}) {
        const formData = new FormData();
        formData.append('file', fs.createReadStream(audioFile));
        
        // 添加参数
        Object.keys(options).forEach(key => {
            formData.append(key, options[key]);
        });
        
        try {
            const response = await axios.post(`${this.baseURL}/transcribe`, formData, {
                headers: formData.getHeaders()
            });
            
            return response.data;
        } catch (error) {
            console.error('语音识别失败:', error.response?.data || error.message);
            throw error;
        }
    }
    
    async healthCheck() {
        try {
            const response = await axios.get(`${this.baseURL}/health`);
            return response.data;
        } catch (error) {
            console.error('健康检查失败:', error.message);
            throw error;
        }
    }
}

// 使用示例
const client = new AudioFunASRClient();

async function main() {
    try {
        // 检查服务状态
        const health = await client.healthCheck();
        console.log('服务状态:', health.status);
        
        // 语音识别
        const result = await client.transcribe('test.mp3', {
            language: 'zh',
            use_itn: true
        });
        
        if (result.success) {
            console.log('识别结果:', result.text);
            console.log('处理时间:', result.processing_time + 's');
        } else {
            console.log('识别失败:', result.error);
        }
    } catch (error) {
        console.error('发生错误:', error.message);
    }
}

main();
```

---

## 常见问题

### 1. 服务启动失败

**问题**: 启动时报错 "模型目录不存在"

**解决方案**:
```bash
# 检查模型目录
ls -la SenseVoiceSmall/
ls -la speech_fsmn_vad_zh-cn-16k-common-pytorch/

# 设置正确的模型路径
export MODEL_DIR="/path/to/model"
export VAD_MODEL="/path/to/vad/model"
```

### 2. 文件上传失败

**问题**: 上传文件时提示 "文件大小超过限制"

**解决方案**:
```bash
# 修改环境变量
export MAX_FILE_SIZE=100  # 100MB

# 或在 .env 文件中设置
echo "MAX_FILE_SIZE=100" >> .env
```

### 3. 识别结果不准确

**问题**: 识别结果与预期不符

**解决方案**:
- 检查音频质量，确保清晰无噪音
- 尝试调整 `language` 参数
- 优化音频格式和采样率
- 调整 `batch_size_s` 和 `merge_length_s` 参数

### 4. 性能优化

**问题**: 处理大文件时速度较慢

**解决方案**:
```python
# 优化参数设置
result = client.transcribe(
    'large_audio.mp3',
    batch_size_s=30,        # 减小批处理大小
    merge_length_s=10,     # 减小合并长度
    use_itn=True           # 启用文本规范化
)
```

### 5. 并发处理

**问题**: 需要处理大量音频文件

**解决方案**:
```python
import asyncio
import aiofiles

async def batch_transcribe(file_list, max_concurrent=5):
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def process_file(file_path):
        async with semaphore:
            return await client.transcribe(file_path)
    
    tasks = [process_file(file) for file in file_list]
    results = await asyncio.gather(*tasks)
    return results
```

---

## 配置说明

### 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `MODEL_DIR` | "./SenseVoiceSmall" | 模型目录路径 |
| `VAD_MODEL` | "./speech_fsmn_vad_zh-cn-16k-common-pytorch" | VAD模型路径 |
| `DEVICE` | "cuda:0" | 计算设备 |
| `MAX_FILE_SIZE` | 50 | 最大文件大小（MB） |
| `LOG_LEVEL` | "INFO" | 日志级别 |
| `HOST` | "0.0.0.0" | 服务地址 |
| `PORT` | 8000 | 服务端口 |

### 配置文件示例

```bash
# .env 文件示例
MODEL_DIR=./models/SenseVoiceSmall
VAD_MODEL=./models/speech_fsmn_vad_zh-cn-16k-common-pytorch
DEVICE=cuda:0
MAX_FILE_SIZE=100
LOG_LEVEL=INFO
HOST=0.0.0.0
PORT=8000
```

---

## 联系支持

如果在使用过程中遇到问题，请：

1. 检查本文档的常见问题部分
2. 查看服务日志文件
3. 确认环境配置正确
4. 检查网络连接和防火墙设置

**版本**: 1.0.0  
**最后更新**: 2024-01-01