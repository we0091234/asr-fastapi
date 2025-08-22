import os
import time
import tempfile
import random
import hashlib
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import aiofiles
import re

from .models import ASRResponse
from .services import speech_service
from .utils import app_logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    app_logger.info("启动语音转文本服务...")
    
    # 创建临时文件目录
    temp_dir = Path("temp_uploads")
    temp_dir.mkdir(exist_ok=True)
    
    yield
    
    # 关闭时清理
    app_logger.info("关闭语音转文本服务...")


# 创建 FastAPI 应用
app = FastAPI(
    title="语音转文本服务",
    description="基于 FunASR 的语音识别 API 服务",
    version="1.0.0",
    lifespan=lifespan
)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理器"""
    app_logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "code": "3002",
            "msg": "服务器内部错误",
            "text": ""
        }
    )


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "语音转文本服务",
        "version": "1.0.0"
    }


@app.post("/asr")
async def asr_audio(audio: UploadFile = File(...)):
    """语音识别接口"""
    # 开始接收文件时间
    start_receive_time = time.time()
    app_logger.info(f'开始接收文件: {audio.filename if audio.filename else "unknown"}')
    
    if not audio or not audio.filename:
        app_logger.warning(f'input params miss')
        response = {
            'code': "3002",
            'msg': "no audio received",
            'text': ""
        }
        return JSONResponse(content=response)

    # 检查文件格式
    supported_extensions = {'.mp3', '.wav', '.m4a', '.flac', '.aac', '.ogg', '.wma'}
    file_ext = Path(audio.filename).suffix.lower()
    
    if file_ext not in supported_extensions:
        app_logger.warning(f'不支持的音频格式: {audio.filename} ({file_ext}), 支持的格式: {supported_extensions}')
        response = {
            'code': "3002",
            'msg': "unsupport audio format",
            'text': ""
        }
        return JSONResponse(content=response)

    save_dir = 'temp_uploads/audio'
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    audio_file = audio
    
    # 保存原始文件名，因为在读取文件后可能会丢失
    original_filename = audio.filename
    
    random_number = random.randint(100000, 999999)
    now_time = int(time.time())
    random_with_timestamp = str(random_number).encode('utf-8') + str(now_time).encode('utf-8')
    md5_hash = hashlib.md5()
    md5_hash.update(random_with_timestamp)
    file_name = md5_hash.hexdigest() + ".wav"

    file_path = os.path.join(save_dir, file_name)
    
    # 保存文件
    contents = await audio_file.read()
    async with aiofiles.open(file_path, 'wb') as f:
        await f.write(contents)
    
    # 文件接收完成时间
    end_receive_time = time.time()
    file_receive_duration = end_receive_time - start_receive_time
    app_logger.info(f'文件接收完成: {original_filename}, 耗时: {file_receive_duration:.3f}s')

    try:
        # 模型开始处理时间
        model_start_time = time.time()
        app_logger.info(f'模型开始处理: {original_filename}')
        
        asr_res = await speech_service.transcribe_audio(file_path, original_filename)
        
        # 模型处理完成时间
        model_end_time = time.time()
        model_processing_duration = model_end_time - model_start_time
        app_logger.info(f'模型处理完成: {original_filename}, 耗时: {model_processing_duration:.3f}s')
        
        # 总耗时
        total_duration = model_end_time - start_receive_time
        app_logger.info(f'总耗时: {total_duration:.3f}s')
        
        # 清理临时文件
        try:
            os.remove(file_path)
        except:
            pass

        response = {
            'code': "2000",
            'msg': "succ",
            'text': asr_res
        }
        return JSONResponse(content=response)
        
    except Exception as e:
        # 清理临时文件
        try:
            os.remove(file_path)
        except:
            pass
        
        app_logger.error(f"ASR failed: {e}")
        response = {
            'code': "3002",
            'msg': "asr failed {e}",
            'text': ""
        }
        return JSONResponse(content=response)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )