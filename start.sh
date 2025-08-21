#!/bin/bash

# 语音转文本服务启动脚本

set -e

echo "正在启动语音转文本服务..."

# 检查 Python 版本
python_version=$(uv run python --version 2>&1 | grep -o '[0-9]\+\.[0-9]\+' | head -1)
echo "Python 版本: $python_version"

# 检查必要的目录
echo "检查必要的目录..."
mkdir -p logs
mkdir -p temp_uploads

# 检查模型文件
echo "检查模型文件..."
if [ ! -d "./SenseVoiceSmall" ]; then
    echo "错误: SenseVoiceSmall 模型目录不存在"
    exit 1
fi

if [ ! -d "./speech_fsmn_vad_zh-cn-16k-common-pytorch" ]; then
    echo "错误: VAD 模型目录不存在"
    exit 1
fi

# 安装依赖（如果需要）
if [ "$1" = "--install" ]; then
    echo "安装依赖..."
    uv pip install -r requirements.txt
fi

# 设置环境变量
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# 启动服务
echo "启动 FastAPI 服务..."
echo "服务地址: http://localhost:8000"
echo "API 文档: http://localhost:8000/docs"
echo "健康检查: http://localhost:8000/health"

# 使用 uvicorn 启动服务
.venv/bin/python -m uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --reload \
    --log-level info