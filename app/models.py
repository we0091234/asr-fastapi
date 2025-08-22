from pydantic import BaseModel, Field
from typing import Optional


class ASRResponse(BaseModel):
    """ASR响应模型"""
    code: str = Field(description="响应代码")
    msg: str = Field(description="响应消息")
    text: str = Field(description="识别结果文本")