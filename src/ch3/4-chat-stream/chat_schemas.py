from typing import Literal

from pydantic import BaseModel, Field, field_validator

from chat_config import ALLOWED_MODELS, DEFAULT_MODEL


# 1件のチャットメッセージを表すクラス --- (※1)
class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"] = Field(
        ...,
        description="発言者の役割（user, assistant, system）",
    )
    content: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="メッセージ本文",
    )


# チャットリクエストの形式を定義するクラス --- (※2)
class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(
        ...,
        min_length=1,
        max_length=50,
        description="これまでの会話履歴リスト（最大50件）",
    )
    model: str = Field(
        default=DEFAULT_MODEL,
        description="利用するAIモデル名",
    )
    temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
        description="回答の多様性（0.0〜2.0）",
    )

    # 許可リストにないモデル名を弾く --- (※3)
    @field_validator("model")
    @classmethod
    def validate_model(cls, v: str) -> str:
        if v not in ALLOWED_MODELS:
            raise ValueError(f"許可されていないモデルです: {v}")
        return v
