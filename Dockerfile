FROM nvidia/cuda:12.1.0-cudnn8-runtime-ubuntu22.04

# 设置 Python 环境变量
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV DEBIAN_FRONTEND=noninteractive
# 安装系统依赖和Python 3.11
COPY sources.list /etc/apt/sources.list

RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    ca-certificates \
    gnupg \
    vim \
    poppler-utils \
    libpoppler-dev \
    libpoppler-cpp-dev \
    software-properties-common \
    ffmpeg\
&& add-apt-repository ppa:deadsnakes/ppa -y \
&& apt-get update \
&& apt-get install -y \
    python3.11 \
    python3.11-dev \
    python3.11-venv \
    python3.11-distutils \
&& rm -rf /var/lib/apt/lists/*

# 安装 uv 工具并验证
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
RUN uv --version
# RUN uv python install 3.11
# 复制项目文件到 /app 目录（排除 .venv 和 __pycache__）
COPY . /app/

# 删除 .venv 和 __pycache__ 目录（如果存在）

# 设置工作目录
WORKDIR /app

# 使用 uv 安装依赖
RUN uv sync

CMD [ "/bin/bash","./start.sh"]