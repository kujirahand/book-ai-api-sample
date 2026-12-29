from pathlib import Path

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse
# モデル指定からLLMクライアントを生成する関数を読み込む --- (※1)
from llm_ai_api import llm
from pydantic import BaseModel, Field

# FastAPIアプリケーションのインスタンスを生成する --- (※2)
app = FastAPI(
    title="AI Web API",
    description="FastAPIとllm-ai-apiによるAI質問応答API",
)

# デフォルトで利用するAIモデルを指定する --- (※3)
DEFAULT_MODEL = "openrouter:openai/gpt-6-luna"


# ルートパスでAPIの稼働状態を返す関数を定義する --- (※4)
@app.get("/")
def read_root():
    """サーバーの稼働状態をJSONで返す"""
    return {"status": "ok", "message": "AI Web APIが稼働中です"}


# リクエストデータの形式を定義するクラス --- (※5)
class AskRequest(BaseModel):
    prompt: str = Field(
        ...,
        description="AIへの質問や指示テキスト",
        min_length=1,
        max_length=1000,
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


# レスポンスデータの形式を定義するクラス --- (※6)
class AskResponse(BaseModel):
    answer: str = Field(description="AIからの回答テキスト")
    model: str = Field(description="指定したAIモデル名")


# 質問を受け取りAIの回答を返すPOSTエンドポイントを定義する --- (※7)
@app.post(
    "/api/ask",
    response_model=AskResponse,
    status_code=status.HTTP_200_OK,
)
async def ask_ai(req: AskRequest):
    """ユーザーからの質問を受け取りAIの回答をJSONで返す""" # --- (※8)
    try:
        # 非同期でAI APIを呼び出す --- (※9)
        async with llm(req.model) as client:
            answer_text = (await client.aask(
                req.prompt, temperature=req.temperature
            )).strip()
        # 指定したモデル名を返す
        used_model = req.model
        # レスポンス形式に合わせて結果を返却する --- (※10)
        return AskResponse(answer=answer_text, model=used_model)
    except Exception as e:
        # AI呼び出し時のエラーをクライアントへ通知する --- (※11)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI呼び出しエラー: {str(e)}",
        )


# テスト用Web画面のHTMLを返すエンドポイントを定義する --- (※12)
@app.get("/test")
def read_test():
    """ブラウザでテスト用UIのHTMLを返す"""
    html_file = Path(__file__).parent / "test.html"
    return FileResponse(html_file)
