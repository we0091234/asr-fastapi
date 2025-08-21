import os
import time
import tempfile
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import aiofiles

from .models import (
    TranscriptionRequest, 
    TranscriptionResponse, 
    HealthResponse, 
    ErrorResponse,
    FileUploadResponse
)
from .services import speech_service
from .utils import config, app_logger, log_request_response, create_safe_filename, cleanup_old_files, log_rejected_request


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    app_logger.info("启动语音转文本服务...")
    
    # 创建临时文件目录
    temp_dir = Path("temp_uploads")
    temp_dir.mkdir(exist_ok=True)
    
    # 清理旧文件
    cleanup_old_files("temp_uploads", max_age_hours=1)
    
    yield
    
    # 关闭时清理
    app_logger.info("关闭语音转文本服务...")
    cleanup_old_files("temp_uploads", max_age_hours=0)


# 创建 FastAPI 应用
app = FastAPI(
    title="语音转文本服务",
    description="基于 FunASR 的语音识别 API 服务",
    version="1.0.0",
    lifespan=lifespan
)

# 添加 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理器"""
    app_logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="服务器内部错误",
            error_code=500
        ).dict()
    )


@app.get("/", response_model=dict)
async def root():
    """根路径"""
    return {
        "message": "语音转文本服务",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查"""
    try:
        is_healthy = speech_service.health_check()
        model_info = speech_service.get_model_info()
        
        return HealthResponse(
            status="healthy" if is_healthy else "unhealthy",
            model_loaded=model_info["model_loaded"]
        )
    except Exception as e:
        app_logger.error(f"健康检查失败: {e}")
        return HealthResponse(
            status="unhealthy",
            model_loaded=False
        )


@app.post("/upload", response_model=FileUploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """上传音频文件"""
    try:
        # 验证文件类型
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in config.allowed_extensions:
            # 记录被拒绝的请求
            request_data = {
                "filename": file.filename,
                "file_ext": file_ext,
                "allowed_extensions": list(config.allowed_extensions),
                "content_type": file.content_type
            }
            log_rejected_request(
                request_data, 
                f"不支持的文件格式: {file_ext}", 
                400
            )
            raise HTTPException(
                status_code=400,
                detail=f"不支持的文件格式: {file_ext}"
            )
        
        # 验证文件大小
        file_size = 0
        contents = await file.read()
        await file.seek(0)  # 重置文件指针
        
        file_size = len(contents)
        if file_size > config.max_file_size:
            # 记录被拒绝的请求
            request_data = {
                "filename": file.filename,
                "file_size": file_size,
                "max_allowed_size": config.max_file_size,
                "file_ext": file_ext,
                "content_type": file.content_type
            }
            log_rejected_request(
                request_data, 
                f"文件大小超过限制（最大 {config.max_file_size // 1024 // 1024}MB）", 
                400
            )
            raise HTTPException(
                status_code=400,
                detail=f"文件大小超过限制（最大 {config.max_file_size // 1024 // 1024}MB）"
            )
        
        # 创建安全的文件名
        safe_filename = create_safe_filename(file.filename)
        temp_dir = Path("temp_uploads")
        file_path = temp_dir / safe_filename
        
        # 保存文件
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(contents)
        
        app_logger.info(f"文件上传成功: {safe_filename} ({file_size} bytes)")
        
        return FileUploadResponse(
            success=True,
            filename=safe_filename,
            file_size=file_size,
            content_type=file.content_type or "application/octet-stream"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        app_logger.error(f"文件上传失败: {e}")
        raise HTTPException(status_code=500, detail="文件上传失败")


@app.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe_audio(
    file: UploadFile = File(...),
    request: TranscriptionRequest = Depends()
):
    """语音识别"""
    start_time = time.time()
    temp_file_path = None
    
    try:
        # 验证文件类型
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in config.allowed_extensions:
            # 记录被拒绝的请求
            request_data = {
                "filename": file.filename,
                "file_ext": file_ext,
                "allowed_extensions": list(config.allowed_extensions),
                "request_params": request.dict()
            }
            log_rejected_request(
                request_data, 
                f"不支持的文件格式: {file_ext}", 
                400
            )
            return TranscriptionResponse(
                success=False,
                error=f"不支持的文件格式: {file_ext}",
                error_code=400
            )
        
        # 创建临时文件
        temp_dir = Path("temp_uploads")
        temp_dir.mkdir(exist_ok=True)
        
        safe_filename = create_safe_filename(file.filename)
        temp_file_path = temp_dir / safe_filename
        
        # 保存上传的文件
        async with aiofiles.open(temp_file_path, 'wb') as f:
            contents = await file.read()
            await f.write(contents)
        
        app_logger.info(f"开始语音识别: {file.filename}")
        
        # 调用语音识别服务
        result = await speech_service.transcribe_audio(
            str(temp_file_path), 
            request
        )
        
        # 记录请求日志
        request_data = {
            "filename": file.filename,
            "file_size": len(contents),
            "request_params": request.dict()
        }
        
        processing_time = time.time() - start_time
        log_request_response(request_data, result.dict(), processing_time)
        
        return result
        
    except Exception as e:
        processing_time = time.time() - start_time
        app_logger.error(f"语音识别失败: {e}")
        
        return TranscriptionResponse(
            success=False,
            error=f"处理失败: {str(e)}",
            error_code=500,
            processing_time=processing_time
        )
    
    finally:
        # 清理临时文件
        if temp_file_path and temp_file_path.exists():
            try:
                temp_file_path.unlink()
                app_logger.debug(f"临时文件已删除: {temp_file_path}")
            except Exception as e:
                app_logger.warning(f"删除临时文件失败: {e}")


@app.post("/transcribe-file", response_model=TranscriptionResponse)
async def transcribe_existing_file(
    filename: str,
    request: TranscriptionRequest = Depends()
):
    """识别已上传的文件"""
    start_time = time.time()
    
    try:
        # 检查文件是否存在
        temp_dir = Path("temp_uploads")
        file_path = temp_dir / filename
        
        if not file_path.exists():
            return TranscriptionResponse(
                success=False,
                error="文件不存在",
                error_code=404
            )
        
        app_logger.info(f"开始识别已上传文件: {filename}")
        
        # 调用语音识别服务
        result = await speech_service.transcribe_audio(
            str(file_path), 
            request
        )
        
        # 记录请求日志
        request_data = {
            "filename": filename,
            "file_size": file_path.stat().st_size,
            "request_params": request.dict()
        }
        
        processing_time = time.time() - start_time
        log_request_response(request_data, result.dict(), processing_time)
        
        return result
        
    except Exception as e:
        processing_time = time.time() - start_time
        app_logger.error(f"文件识别失败: {e}")
        
        return TranscriptionResponse(
            success=False,
            error=f"处理失败: {str(e)}",
            error_code=500,
            processing_time=processing_time
        )


@app.get("/model-info")
async def get_model_info():
    """获取模型信息"""
    try:
        return speech_service.get_model_info()
    except Exception as e:
        app_logger.error(f"获取模型信息失败: {e}")
        raise HTTPException(status_code=500, detail="获取模型信息失败")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=config.host,
        port=config.port,
        reload=True,
        log_level=config.log_level.lower()
    )