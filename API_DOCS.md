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
- 🔧 **简化配置**: 统一的接口设计，易于使用

### 技术规格

- **框架**: FastAPI
- **语音识别**: FunASR
- **深度学习**: PyTorch
- **默认端口**: 9050
- **响应格式**: 统一 JSON 格式

---

## 快速开始

### 1. 启动服务

```bash
# 安装依赖
pip install -r requirements.txt

# 启动服务
./start.sh

# 或直接运行
uv run asr_server.py
```

### 2. 服务地址

- **本地服务**: `http://localhost:9050`
- **API 接口**: `http://localhost:9050/asr`

### 3. 快速测试

```bash
# 使用 curl 测试
curl -X POST "http://localhost:9050/asr" \
  -F "audio=@test.mp3"
```

---

## API 接口详情

### 语音识别接口

**POST** `/asr`

直接上传音频文件并进行语音识别。

**请求参数**:
- `audio` (文件): 音频文件，使用 multipart/form-data 格式

**支持的音频格式**:
- MP3 (.mp3)
- WAV (.wav)
- M4A (.m4a)
- FLAC (.flac)
- AAC (.aac)
- OGG (.ogg)
- WMA (.wma)

**响应示例**:
```json
{
  "code": "2000",
  "msg": "succ",
  "text": "这是识别出的文本内容"
}
```

---

## 请求/响应格式

### 响应数据结构

#### 成功响应
```json
{
  "code": "2000",
  "msg": "succ",
  "text": "识别结果文本"
}
```

#### 错误响应
```json
{
  "code": "3002",
  "msg": "错误信息",
  "text": ""
}
```

### 响应代码说明

| 代码 | 说明 | 描述 |
|------|------|------|
| 2000 | 成功 | 语音识别成功 |
| 3002 | 错误 | 服务器内部错误或处理失败 |

### 语言支持

服务自动检测音频语言，支持：
- 中文 (zh)
- 英文 (en)
- 粤语 (yue)
- 日语 (ja)
- 韩语 (ko)
- 自动检测 (auto)

---

## 错误处理

### 常见错误及解决方案

#### 1. 文件格式不支持
```json
{
  "code": "3002",
  "msg": "unsupport audio format",
  "text": ""
}
```

**解决方案**: 检查文件格式，确保使用支持的音频格式。

#### 2. 未收到音频文件
```json
{
  "code": "3002",
  "msg": "no audio received",
  "text": ""
}
```

**解决方案**: 确保请求中包含 `audio` 字段。

#### 3. 服务器内部错误
```json
{
  "code": "3002",
  "msg": "服务器内部错误",
  "text": ""
}
```

**解决方案**: 检查服务日志，确认模型加载正常。

---

## 代码示例

### Python 示例

#### 1. 基本调用
```python
import requests

# 语音识别
url = "http://localhost:9050/asr"
with open('audio.mp3', 'rb') as f:
    files = {'audio': ('audio.mp3', f, 'audio/mpeg')}
    response = requests.post(url, files=files)
    result = response.json()
    print(result['text'])
```

#### 2. 完整示例
```python
import requests
import json

class AudioFunASRClient:
    def __init__(self, base_url="http://localhost:9050"):
        self.base_url = base_url
    
    def transcribe(self, audio_file):
        """语音识别"""
        url = f"{self.base_url}/asr"
        
        with open(audio_file, 'rb') as f:
            files = {'audio': (audio_file, f, 'audio/mpeg')}
            response = requests.post(url, files=files)
            return response.json()

# 使用示例
client = AudioFunASRClient()

# 语音识别
result = client.transcribe('test.mp3')

if result['code'] == '2000':
    print(f"识别结果: {result['text']}")
else:
    print(f"识别失败: {result['msg']}")
```

### cURL 示例

#### 1. 基本调用
```bash
curl -X POST "http://localhost:9050/asr" \
  -F "audio=@audio.mp3"
```

#### 2. 批量处理
```bash
#!/bin/bash

# 处理多个音频文件
for file in *.mp3; do
    echo "处理文件: $file"
    curl -X POST "http://localhost:9050/asr" \
      -F "audio=@$file" | jq .
done
```

### JavaScript 示例

#### 1. 浏览器端
```javascript
async function transcribeAudio(audioFile) {
    const formData = new FormData();
    formData.append('audio', audioFile);
    
    try {
        const response = await fetch('http://localhost:9050/asr', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.code === '2000') {
            console.log('识别结果:', result.text);
            return result.text;
        } else {
            console.error('识别失败:', result.msg);
            throw new Error(result.msg);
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
            const result = await transcribeAudio(file);
            console.log('识别结果:', result);
        } catch (error) {
            console.error('处理失败:', error);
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
    constructor(baseURL = 'http://localhost:9050') {
        this.baseURL = baseURL;
    }
    
    async transcribe(audioFile) {
        const formData = new FormData();
        formData.append('audio', fs.createReadStream(audioFile));
        
        try {
            const response = await axios.post(`${this.baseURL}/asr`, formData, {
                headers: formData.getHeaders()
            });
            
            return response.data;
        } catch (error) {
            console.error('语音识别失败:', error.response?.data || error.message);
            throw error;
        }
    }
}

// 使用示例
const client = new AudioFunASRClient();

async function main() {
    try {
        // 语音识别
        const result = await client.transcribe('test.mp3');
        
        if (result.code === '2000') {
            console.log('识别结果:', result.text);
        } else {
            console.log('识别失败:', result.msg);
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

# 确保在正确的目录中启动
cd /path/to/audiofunasr
./start.sh
```

### 2. 识别结果不准确

**问题**: 识别结果与预期不符

**解决方案**:
- 检查音频质量，确保清晰无噪音
- 确保音频格式正确
- 尝试不同的音频文件测试

### 3. 端口占用

**问题**: 启动时提示端口 9050 被占用

**解决方案**:
```bash
# 检查端口占用
lsof -i :9050

# 修改端口（编辑 asr_server.py）
uvicorn.run("app.main:app", host="0.0.0.0", port=9051, reload=True)
```

### 4. 性能优化

**问题**: 处理大文件时速度较慢

**解决方案**:
- 确保有足够的 GPU 内存
- 检查 CUDA 是否正确安装
- 考虑音频文件的压缩和采样率

### 5. 并发处理

**问题**: 需要处理大量音频文件

**解决方案**:
```python
import asyncio
import aiohttp

async def batch_transcribe(file_list, max_concurrent=5):
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def process_file(file_path):
        async with semaphore:
            async with aiohttp.ClientSession() as session:
                with open(file_path, 'rb') as f:
                    data = aiohttp.FormData()
                    data.add_field('audio', f, filename=file_path)
                    
                    async with session.post('http://localhost:9050/asr', data=data) as response:
                        return await response.json()
    
    tasks = [process_file(file) for file in file_list]
    results = await asyncio.gather(*tasks)
    return results
```

---

## 配置说明

### 服务配置

服务使用简化的配置方式：

- **模型路径**: 硬编码为 `./SenseVoiceSmall`
- **VAD 模型**: 硬编码为 `./speech_fsmn_vad_zh-cn-16k-common-pytorch`
- **计算设备**: CUDA:0
- **服务端口**: 9050
- **主机地址**: 0.0.0.0

### 模型参数

- **语言**: 自动检测 (auto)
- **文本规范化**: 启用 (use_itn=True)
- **批处理大小**: 60 秒
- **VAD 合并**: 启用 (merge_vad=True)
- **合并长度**: 15 秒

---

## 测试脚本

项目提供了两个测试脚本：

### simple_requests.py
```bash
# 使用 9050 端口
python simple_requests.py
```

### simple_requests2.py
```bash
# 使用 8000 端口
python simple_requests2.py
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