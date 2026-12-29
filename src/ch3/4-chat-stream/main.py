from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from chat_config import STATIC_DIR
from chat_schemas import ChatRequest
from chat_stream import generate_chat_stream

# FastAPIアプリケーションのインスタンスを生成する --- (※1)
app = FastAPI(
    title="AI Chat Web App",
    description="FastAPIとllm-ai-apiによるストリーミングAIチャット",
)


@app.post("/api/chat/stream")
async def chat_stream(req: ChatRequest):
    """会話履歴を受け取りAIの返答をリアルタイムに配信する"""  # --- (※2)
    # Pydanticモデルのリストを辞書のリストに変換する
    message_dicts = [
        {"role": m.role, "content": m.content}
        for m in req.messages
    ]
    # StreamingResponseでSSEストリームを返却する
    return StreamingResponse(
        generate_chat_stream(message_dicts, req.model, req.temperature),
        media_type="text/event-stream",
    )


# 静的ファイルフォルダをマウントする --- (※3)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def read_index():
    """ブラウザでチャット画面を表示する"""  # --- (※4)
    html_file = STATIC_DIR / "index.html"
    if not html_file.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="index.htmlが見つかりません",
        )
    return FileResponse(html_file)
