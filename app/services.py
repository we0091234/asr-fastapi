import os
import time
import asyncio
from pathlib import Path
from typing import Optional, Dict, Any
from funasr import AutoModel
from funasr.utils.postprocess_utils import rich_transcription_postprocess

from .models import TranscriptionRequest, TranscriptionResponse
from .utils import config, app_logger, log_error, validate_audio_file


class SpeechRecognitionService:
    """语音识别服务类"""
    
    def __init__(self):
        self.model = None
        self.model_loaded = False
        self._load_model()
    
    def _load_model(self):
        """加载模型"""
        try:
            app_logger.info("开始加载语音识别模型...")
            
            # 检查模型目录是否存在
            if not os.path.exists(config.model_dir):
                raise FileNotFoundError(f"模型目录不存在: {config.model_dir}")
            
            if not os.path.exists(config.vad_model):
                raise FileNotFoundError(f"VAD模型目录不存在: {config.vad_model}")
            
            # 加载模型
            self.model = AutoModel(
                model=config.model_dir,
                vad_model=config.vad_model,
                vad_kwargs={"max_single_segment_time": config.max_single_segment_time},
                device=config.device,
            )
            
            self.model_loaded = True
            app_logger.info("语音识别模型加载成功")
            
        except Exception as e:
            log_error(e, {"action": "load_model"})
            self.model_loaded = False
            raise
    
    async def transcribe_audio(
        self, 
        audio_path: str, 
        request: TranscriptionRequest
    ) -> TranscriptionResponse:
        """异步语音识别"""
        start_time = time.time()
        
        try:
            # 验证模型是否已加载
            if not self.model_loaded:
                return TranscriptionResponse(
                    success=False,
                    error="模型未加载",
                    error_code=500
                )
            
            # 验证音频文件
            is_valid, error_msg = validate_audio_file(audio_path, config.max_file_size)
            if not is_valid:
                return TranscriptionResponse(
                    success=False,
                    error=error_msg,
                    error_code=400
                )
            
            app_logger.info(f"开始处理音频文件: {audio_path}")
            
            # 在单独的线程中运行模型推理
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None, 
                self._run_inference, 
                audio_path, 
                request
            )
            
            processing_time = time.time() - start_time
            
            if result is None:
                return TranscriptionResponse(
                    success=False,
                    error="语音识别失败",
                    error_code=500,
                    processing_time=processing_time
                )
            
            return TranscriptionResponse(
                success=True,
                text=result["text"],
                processing_time=processing_time,
                language_detected=result.get("language", "unknown")
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            log_error(e, {
                "action": "transcribe_audio",
                "audio_path": audio_path,
                "request": request.dict()
            })
            
            return TranscriptionResponse(
                success=False,
                error=f"处理失败: {str(e)}",
                error_code=500,
                processing_time=processing_time
            )
    
    def _run_inference(self, audio_path: str, request: TranscriptionRequest) -> Optional[Dict[str, Any]]:
        """运行模型推理"""
        try:
            # 运行模型推理
            res = self.model.generate(
                input=audio_path,
                cache={},
                language=request.language.value,
                use_itn=request.use_itn,
                batch_size_s=request.batch_size_s,
                merge_vad=request.merge_vad,
                merge_length_s=request.merge_length_s,
            )
            
            if not res or len(res) == 0:
                return None
            
            # 后处理结果
            text = rich_transcription_postprocess(res[0]["text"])
            
            # 尝试检测语言（如果模型支持）
            detected_language = request.language.value
            if "language" in res[0]:
                detected_language = res[0]["language"]
            
            return {
                "text": text,
                "language": detected_language,
                "raw_result": res[0]
            }
            
        except Exception as e:
            log_error(e, {
                "action": "_run_inference",
                "audio_path": audio_path
            })
            return None
    
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        return {
            "model_loaded": self.model_loaded,
            "model_dir": config.model_dir,
            "vad_model": config.vad_model,
            "device": config.device,
            "max_single_segment_time": config.max_single_segment_time
        }
    
    def health_check(self) -> bool:
        """健康检查"""
        try:
            return self.model_loaded and self.model is not None
        except Exception:
            return False


# 全局服务实例
speech_service = SpeechRecognitionService()