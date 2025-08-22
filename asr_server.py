#!/usr/bin/env python3
"""
ASR 服务器启动脚本
基于 FunASR 的语音识别服务
"""

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=9050,
        reload=True
    )