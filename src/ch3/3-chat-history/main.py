from typing import Literal

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
# モデルを指定してLLMクライアントを生成する関数を読み込む --- (※1)
from llm_ai_api import llm
from pydantic import BaseModel, Field, field_validator
from pathlib import Path

# 利用を許可するAIモデルとデフォルトモデルを指定する --- (※2)
ALLOWED_MODELS = {
    "openrouter:openai/gpt-6-luna",
    "openrouter:google/gemini-3.8-flash",
}
DEFAULT_MODEL = "openrouter:openai/gpt-6-luna"
STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="AI Chat with History")


# 1件のメッセージを表すクラス --- (※3)
class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str = Field(..., min_length=1, max_length=4000)


# 会話履歴を含むリクエストの形式を定義するクラス --- (※4)
class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(..., min_length=1, max_length=50)
    model: str = Field(default=DEFAULT_MODEL)

    @field_validator("model")
    @classmethod
    def validate_model(cls, v: str) -> str:
        """モデルが許可リストに含まれるか検証する"""
        if v not in ALLOWED_MODELS:
            raise ValueError(f"許可されていないモデルです: {v}")
        return v


@app.post("/api/chat")
async def chat(req: ChatRequest):
    """会話履歴を受け取りAIの返答をJSONで返す"""  # --- (※5)
    messages = [{"role": m.role, "content": m.content} for m in req.messages]
    try:
        async with llm(req.model) as client:
            response = await client.achat(messages)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AIとの通信中にエラーが発生しました",
        )
    return {"reply": response.text}


# 静的ファイルとチャット画面を配信する --- (※6)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def read_index():
    """トップページのHTMLファイルを返す"""
    return FileResponse(STATIC_DIR / "index.html")
