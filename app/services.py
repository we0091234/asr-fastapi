import os
import time
import asyncio
import re
from pathlib import Path
from typing import Optional
from funasr import AutoModel
from funasr.utils.postprocess_utils import rich_transcription_postprocess

from .utils import app_logger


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
            
            # 使用与 funasr_demo.py 相同的模型配置
            model_dir = "./SenseVoiceSmall"
            vad_model = "./speech_fsmn_vad_zh-cn-16k-common-pytorch"
            
            # 加载模型
            self.model = AutoModel(
                model=model_dir,
                vad_model=vad_model,
                vad_kwargs={"max_single_segment_time": 30000},
                device="cuda:0",
            )
            
            self.model_loaded = True
            app_logger.info("语音识别模型加载成功")
            
        except Exception as e:
            app_logger.error(f"模型加载失败: {e}")
            self.model_loaded = False
            raise
    
    async def transcribe_audio(self, audio_path: str, original_filename: str = None) -> str:
        """异步语音识别"""
        try:
            # 验证模型是否已加载
            if not self.model_loaded:
                raise Exception("模型未加载")
            
            # 验证音频文件是否存在
            if not os.path.exists(audio_path):
                raise Exception(f"音频文件不存在: {audio_path}")
            
            app_logger.info(f"开始处理音频文件: {original_filename} -> {audio_path}")
            
            # 在单独的线程中运行模型推理
            loop = asyncio.get_event_loop()
            inference_start_time = time.time()
            result = await loop.run_in_executor(
                None, 
                self._run_inference, 
                audio_path
            )
            inference_end_time = time.time()
            inference_duration = inference_end_time - inference_start_time
            
            app_logger.info(f"模型推理完成: {original_filename}, 推理耗时: {inference_duration:.3f}s")
            
            if result is None:
                raise Exception("语音识别失败")
            
            return result
            
        except Exception as e:
            app_logger.error(f"语音识别失败: {e}")
            raise
    
    def _run_inference(self, audio_path: str) -> Optional[str]:
        """运行模型推理"""
        try:
            # 运行模型推理，使用与 funasr_demo.py 相同的参数
            res = self.model.generate(
                input=audio_path,
                cache={},
                language="auto",  # "zn", "en", "yue", "ja", "ko", "nospeech"
                use_itn=True,
                batch_size_s=60,
                merge_vad=True,
                merge_length_s=15,
            )
            
            if not res or len(res) ==0:
                return None
            
            # 使用 rich_transcription_postprocess 进行后处理
            asr_text = rich_transcription_postprocess(res[0]["text"])
            
            # 移除表情符号和特殊符号，保留中文、英文、数字和常用标点符号
            # 保留中文标点：，。！？；：""''（）【】《》、·～
            # 保留英文标点：,.!?;:()[]{}-_
            asr_text = re.sub(r'[^\u4e00-\u9fff\u3400-\u4dbf\u20000-\u2a6df\u2a700-\u2b73f\u2b740-\u2b81f\u2b820-\u2ceaf\uf900-\ufaff\u3300-\u33ff\ufe30-\ufe4f\uf900-\ufaff\u2f800-\u2fa1f\a-zA-Z0-9\s\,\.\!\?\;\:\"\'\(\)\[\]\{\}\-\_\u3000\u3001\u3002\uff0c\uff0e\uff1b\uff1a\uff01\uff1f\u3010\u3011\u300a\u300b\u3008\u3009\u2014\u201c\u201d\u2018\u2019]', '', asr_text)
            
            return asr_text
            
        except Exception as e:
            app_logger.error(f"模型推理失败: {e}")
            return None
    
    def health_check(self) -> bool:
        """健康检查"""
        try:
            return self.model_loaded and self.model is not None
        except Exception:
            return False


# 全局服务实例
speech_service = SpeechRecognitionService()