import os
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional
from loguru import logger
import json


class Config:
    """配置管理类"""
    
    def __init__(self):
        self.model_dir = os.getenv("MODEL_DIR", "./SenseVoiceSmall")
        self.vad_model = os.getenv("VAD_MODEL", "./speech_fsmn_vad_zh-cn-16k-common-pytorch")
        self.device = os.getenv("DEVICE", "cuda:0")
        self.max_file_size = int(os.getenv("MAX_FILE_SIZE", "50")) * 1024 * 1024  # 50MB
        self.allowed_extensions = {".mp3", ".wav", ".m4a", ".flac", ".aac", ".ogg", ".wma"}
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        self.log_file = os.getenv("LOG_FILE", "logs/app.log")
        self.host = os.getenv("HOST", "0.0.0.0")
        self.port = int(os.getenv("PORT", "8000"))
        self.max_single_segment_time = int(os.getenv("MAX_SINGLE_SEGMENT_TIME", "30000"))


def setup_logger():
    """设置日志记录器"""
    # 创建日志目录
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # 移除默认的日志处理器
    logger.remove()
    
    # 控制台日志
    logger.add(
        sink=lambda msg: print(msg, end=""),
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        colorize=True
    )
    
    # 文件日志（按日期轮转）
    logger.add(
        sink="logs/app_{time:YYYY-MM-DD}.log",
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        rotation="00:00",
        retention="30 days",
        compression="zip",
        encoding="utf-8"
    )
    
    # 错误日志单独记录
    logger.add(
        sink="logs/error_{time:YYYY-MM-DD}.log",
        level="ERROR",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        rotation="00:00",
        retention="30 days",
        compression="zip",
        encoding="utf-8"
    )
    
    return logger


def validate_audio_file(file_path: str, max_size: int) -> tuple[bool, Optional[str]]:
    """验证音频文件"""
    try:
        if not os.path.exists(file_path):
            return False, "文件不存在"
        
        file_size = os.path.getsize(file_path)
        if file_size > max_size:
            return False, f"文件大小超过限制（最大 {max_size // 1024 // 1024}MB）"
        
        file_ext = Path(file_path).suffix.lower()
        if file_ext not in Config().allowed_extensions:
            return False, f"不支持的文件格式：{file_ext}"
        
        return True, None
        
    except Exception as e:
        return False, f"文件验证失败：{str(e)}"


def log_request_response(request_data: dict, response_data: dict, processing_time: float):
    """记录请求和响应日志"""
    log_data = {
        "timestamp": datetime.now().isoformat(),
        "request": request_data,
        "response": {
            "success": response_data.get("success", False),
            "text": response_data.get("text", "")[:100] + "..." if len(response_data.get("text", "")) > 100 else response_data.get("text", ""),
            "processing_time": processing_time,
            "error": response_data.get("error")
        }
    }
    logger.info(f"请求处理完成: {json.dumps(log_data, ensure_ascii=False)}")


def log_error(error: Exception, context: dict = None):
    """记录错误日志"""
    error_data = {
        "timestamp": datetime.now().isoformat(),
        "error_type": type(error).__name__,
        "error_message": str(error),
        "context": context or {}
    }
    logger.error(f"错误发生: {json.dumps(error_data, ensure_ascii=False)}")


def log_rejected_request(request_data: dict, reason: str, error_code: int = 400):
    """记录被拒绝的请求"""
    log_data = {
        "timestamp": datetime.now().isoformat(),
        "request": request_data,
        "rejection_reason": reason,
        "error_code": error_code,
        "status": "rejected"
    }
    app_logger.warning(f"请求被拒绝: {json.dumps(log_data, ensure_ascii=False)}")


def create_safe_filename(original_filename: str) -> str:
    """创建安全的文件名"""
    import re
    import uuid
    
    # 移除特殊字符
    safe_name = re.sub(r'[^\w\s.-]', '', original_filename)
    safe_name = re.sub(r'[-\s]+', '-', safe_name)
    
    # 添加时间戳和UUID确保唯一性
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    
    name, ext = os.path.splitext(safe_name)
    return f"{name}_{timestamp}_{unique_id}{ext}"


def cleanup_old_files(directory: str, max_age_hours: int = 24):
    """清理旧文件"""
    try:
        if not os.path.exists(directory):
            return
            
        cutoff_time = datetime.now().timestamp() - (max_age_hours * 3600)
        
        for file_path in Path(directory).glob("*"):
            if file_path.is_file() and file_path.stat().st_mtime < cutoff_time:
                try:
                    file_path.unlink()
                    logger.info(f"删除旧文件: {file_path}")
                except Exception as e:
                    logger.warning(f"删除文件失败 {file_path}: {str(e)}")
                    
    except Exception as e:
        logger.error(f"清理旧文件时发生错误: {str(e)}")


# 全局配置实例
config = Config()
app_logger = setup_logger()