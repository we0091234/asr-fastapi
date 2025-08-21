# Transcribe API 接口文档

## 接口概述

语音识别核心接口，支持上传音频文件并返回识别结果。

- **请求方法**: `POST`
- **接口路径**: `/transcribe`
- **Content-Type**: `multipart/form-data`
- **认证方式**: 无需认证

## 请求参数

### 文件参数

| 参数名 | 类型 | 必需 | 说明 |
|--------|------|------|------|
| `file` | File | 是 | 要识别的音频文件 |

### 查询参数

| 参数名 | 类型 | 默认值 | 必需 | 说明 |
|--------|------|--------|------|------|
| `language` | string | `auto` | 否 | 识别语言代码 |
| `use_itn` | boolean | `true` | 否 | 是否使用文本规范化（ITN） |
| `batch_size_s` | integer | `60` | 否 | 批处理大小（秒） |
| `merge_vad` | boolean | `true` | 否 | 是否合并VAD（语音活动检测）结果 |
| `merge_length_s` | integer | `15` | 否 | 合并长度（秒） |

### 语言代码支持

| 代码 | 语言 | 说明 |
|------|------|------|
| `auto` | 自动检测 | 自动识别音频语言 |
| `zh` | 中文 | 中文语音识别 |
| `en` | 英文 | 英文语音识别 |
| `yue` | 粤语 | 粤语语音识别 |
| `ja` | 日语 | 日语语音识别 |
| `ko` | 韩语 | 韩语语音识别 |
| `nospeech` | 无语音 | 检测无语音片段 |

### 参数约束

- `batch_size_s`: 1-300 秒
- `merge_length_s`: 1-60 秒

## 支持的音频格式

| 格式 | 扩展名 | 说明 |
|------|--------|------|
| MP3 | `.mp3` | 常用音频格式 |
| WAV | `.wav` | 无损音频格式 |
| M4A | `.m4a` | Apple 音频格式 |
| FLAC | `.flac` | 无损压缩格式 |
| AAC | `.aac` | 高级音频编码 |
| OGG | `.ogg` | 开源音频格式 |
| WMA | `.wma` | Windows 音频格式 |

### 文件限制

- **最大文件大小**: 50MB
- **建议时长**: 不超过10分钟
- **采样率**: 支持16kHz及以上

## 响应格式

### 成功响应

```json
{
  "success": true,
  "text": "识别的文本内容",
  "processing_time": 2.45,
  "language_detected": "zh",
  "error": null,
  "error_code": null,
  "timestamp": "2024-01-20T10:30:00.000Z"
}
```

### 失败响应

```json
{
  "success": false,
  "text": null,
  "processing_time": 0.1,
  "language_detected": null,
  "error": "错误描述信息",
  "error_code": 400,
  "timestamp": "2024-01-20T10:30:00.000Z"
}
```

### 响应字段说明

| 字段名 | 类型 | 说明 |
|--------|------|------|
| `success` | boolean | 请求是否成功 |
| `text` | string/null | 识别结果文本，成功时返回 |
| `processing_time` | float/null | 处理时间（秒） |
| `language_detected` | string/null | 检测到的语言代码 |
| `error` | string/null | 错误描述信息 |
| `error_code` | integer/null | 错误代码 |
| `timestamp` | string | 响应时间戳（ISO 8601格式） |

## 错误码说明

### 4xx 客户端错误

| 错误码 | 错误类型 | 说明 | 解决方案 |
|--------|----------|------|----------|
| 400 | Bad Request | 不支持的文件格式 | 检查文件扩展名，确保为支持的格式 |
| 400 | Bad Request | 文件大小超过限制 | 压缩文件或分割为多个小文件 |
| 400 | Bad Request | 参数验证失败 | 检查查询参数是否符合约束 |

### 5xx 服务器错误

| 错误码 | 错误类型 | 说明 | 解决方案 |
|--------|----------|------|----------|
| 500 | Internal Server Error | 模型加载失败 | 检查模型文件是否存在，联系管理员 |
| 500 | Internal Server Error | 语音识别处理失败 | 重试或联系技术支持 |
| 500 | Internal Server Error | 服务器内部错误 | 稍后重试或联系管理员 |

## 请求示例

### cURL 示例

```bash
# 基本请求
curl -X POST \
  http://localhost:8000/transcribe \
  -H "Content-Type: multipart/form-data" \
  -F "file=@audio.mp3" \
  -F "language=zh"

# 完整参数请求
curl -X POST \
  http://localhost:8000/transcribe \
  -H "Content-Type: multipart/form-data" \
  -F "file=@audio.wav" \
  -F "language=auto" \
  -F "use_itn=true" \
  -F "batch_size_s=60" \
  -F "merge_vad=true" \
  -F "merge_length_s=15"
```

### Python 示例

```python
import requests

# 基本请求
def transcribe_audio(file_path, language="auto"):
    url = "http://localhost:8000/transcribe"
    
    with open(file_path, 'rb') as f:
        files = {'file': f}
        params = {
            'language': language,
            'use_itn': True,
            'batch_size_s': 60,
            'merge_vad': True,
            'merge_length_s': 15
        }
        
        response = requests.post(url, files=files, params=params)
        return response.json()

# 使用示例
result = transcribe_audio("audio.mp3", "zh")
print(result)

# 处理结果
if result['success']:
    print(f"识别结果: {result['text']}")
    print(f"处理时间: {result['processing_time']:.2f}秒")
    print(f"检测语言: {result['language_detected']}")
else:
    print(f"错误: {result['error']}")
    print(f"错误码: {result['error_code']}")
```

### JavaScript 示例

```javascript
// 基本请求
async function transcribeAudio(file, options = {}) {
    const formData = new FormData();
    formData.append('file', file);
    
    // 添加查询参数
    const params = new URLSearchParams({
        language: options.language || 'auto',
        use_itn: options.useItn !== false,
        batch_size_s: options.batchSizeS || 60,
        merge_vad: options.mergeVad !== false,
        merge_length_s: options.mergeLengthS || 15
    });
    
    try {
        const response = await fetch(`/transcribe?${params}`, {
            method: 'POST',
            body: formData
        });
        
        return await response.json();
    } catch (error) {
        console.error('请求失败:', error);
        throw error;
    }
}

// 使用示例
const fileInput = document.getElementById('audio-file');
const file = fileInput.files[0];

transcribeAudio(file, { language: 'zh' })
    .then(result => {
        if (result.success) {
            console.log('识别结果:', result.text);
        } else {
            console.error('识别失败:', result.error);
        }
    });
```

## 响应示例

### 成功响应示例

```json
{
  "success": true,
  "text": "欢迎使用语音识别服务，这是一个演示文本。",
  "processing_time": 3.24,
  "language_detected": "zh",
  "error": null,
  "error_code": null,
  "timestamp": "2024-01-20T10:30:00.123Z"
}
```

### 失败响应示例

```json
{
  "success": false,
  "text": null,
  "processing_time": 0.05,
  "language_detected": null,
  "error": "不支持的文件格式: .txt",
  "error_code": 400,
  "timestamp": "2024-01-20T10:30:00.123Z"
}
```

## 性能说明

### 处理时间

- **短音频**（<30秒）：1-3秒
- **中等音频**（30秒-5分钟）：3-10秒
- **长音频**（5-10分钟）：10-30秒

### 最佳实践

1. **文件大小**: 建议控制在10MB以内以获得最佳性能
2. **音频质量**: 清晰的语音质量会显著提高识别准确率
3. **语言设置**: 明确指定语言比自动检测更准确
4. **批处理**: 对于长音频，适当调整 `batch_size_s` 参数

## 注意事项

1. **临时文件**: 服务器会自动清理上传的临时文件
2. **并发限制**: 建议避免同时提交大量请求
3. **重试机制**: 对于500错误，建议实现重试逻辑
4. **日志记录**: 所有请求和处理结果都会被记录用于调试

## 故障排除

### 常见问题

1. **文件格式不支持**
   - 检查文件扩展名是否正确
   - 尝试转换为支持的格式

2. **识别结果不准确**
   - 确保音频质量良好
   - 检查语言设置是否正确
   - 尝试调整 `use_itn` 参数

3. **处理时间过长**
   - 检查文件大小是否过大
   - 考虑降低 `batch_size_s` 参数
   - 检查服务器资源使用情况

### 联系支持

如遇到问题，请提供以下信息：
- 请求时间戳
- 错误代码和错误信息
- 音频文件信息（格式、大小）
- 使用的参数配置