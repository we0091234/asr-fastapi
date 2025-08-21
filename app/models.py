from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class LanguageCode(str, Enum):
    """支持的语言代码"""
    AUTO = "auto"
    ZH = "zh"
    EN = "en"
    YUE = "yue"
    JA = "ja"
    KO = "ko"
    NOSPEECH = "nospeech"


class TranscriptionRequest(BaseModel):
    """语音识别请求模型"""
    language: LanguageCode = Field(
        default=LanguageCode.AUTO,
        description="识别语言，默认为自动检测"
    )
    use_itn: bool = Field(
        default=True,
        description="是否使用ITN（文本规范化）"
    )
    batch_size_s: int = Field(
        default=60,
        ge=1,
        le=300,
        description="批处理大小（秒）"
    )
    merge_vad: bool = Field(
        default=True,
        description="是否合并VAD结果"
    )
    merge_length_s: int = Field(
        default=15,
        ge=1,
        le=60,
        description="合并长度（秒）"
    )


class TranscriptionResponse(BaseModel):
    """语音识别响应模型"""
    success: bool = Field(description="请求是否成功")
    text: Optional[str] = Field(None, description="识别结果文本")
    processing_time: Optional[float] = Field(None, description="处理时间（秒）")
    language_detected: Optional[str] = Field(None, description="检测到的语言")
    error: Optional[str] = Field(None, description="错误信息")
    error_code: Optional[int] = Field(None, description="错误代码")
    timestamp: datetime = Field(default_factory=datetime.now, description="响应时间戳")


class HealthResponse(BaseModel):
    """健康检查响应模型"""
    status: str = Field(description="服务状态")
    model_loaded: bool = Field(description="模型是否已加载")
    timestamp: datetime = Field(default_factory=datetime.now, description="检查时间")


class ErrorResponse(BaseModel):
    """错误响应模型"""
    success: bool = Field(default=False, description="请求是否成功")
    error: str = Field(description="错误信息")
    error_code: int = Field(description="错误代码")
    timestamp: datetime = Field(default_factory=datetime.now, description="错误时间戳")


class FileUploadResponse(BaseModel):
    """文件上传响应模型"""
    success: bool = Field(description="上传是否成功")
    filename: str = Field(description="文件名")
    file_size: int = Field(description="文件大小（字节）")
    content_type: str = Field(description="文件类型")
    upload_time: datetime = Field(default_factory=datetime.now, description="上传时间")
    error: Optional[str] = Field(None, description="错误信息")