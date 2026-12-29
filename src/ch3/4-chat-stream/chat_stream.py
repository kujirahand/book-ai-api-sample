import json
import logging

# モデルを指定してLLMクライアントを生成する関数を読み込む --- (※1)
from llm_ai_api import llm

# ロガーを設定する
logger = logging.getLogger(__name__)


def to_sse(payload: dict) -> str:
    """SSEの1メッセージ「data: ...」を組み立てる"""  # --- (※2)
    # 改行や記号を安全に扱うためJSON形式で整形する
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


async def generate_chat_stream(
    messages: list[dict],
    model: str,
    temperature: float,
):
    """AIの応答をSSE形式で順次生成するジェネレータ関数"""  # --- (※3)
    try:
        # 会話履歴を渡し、届いた文字列をSSE形式で送信する
        async with llm(model) as client:
            async for content in client.achat_stream(
                messages, temperature=temperature
            ):
                if content:
                    yield to_sse({"text": content})

        # 生成完了の合図をクライアントへ通知する
        yield "data: [DONE]\n\n"
    except Exception as e:
        # サーバー側でエラーを記録しクライアントには汎用メッセージを返す
        logger.error(f"ストリーミング生成エラー: {e}")
        yield to_sse({"error": "AIとの通信中にエラーが発生しました"})
