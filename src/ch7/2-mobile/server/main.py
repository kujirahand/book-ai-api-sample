from fastapi import FastAPI, HTTPException
# モデル指定からLLMクライアントを生成する関数を読み込む --- (※1)
from llm_ai_api import llm
from pydantic import BaseModel, Field

# 回答の生成に使うAIモデルを指定する --- (※2)
MODEL_NAME = "openrouter:openai/gpt-6-luna"

# スマートフォンで読みやすい回答を求めるシステムプロンプト --- (※3)
SYSTEM_PROMPT = """\
あなたはスマートフォンアプリのアシスタントです。
小さな画面でも読みやすいように、日本語で簡潔に答えてください。
長い説明が必要なときも、要点を3つ程度にまとめてください。
"""

# FastAPIアプリケーションを生成する
app = FastAPI(title="AI Mobile API")


# アプリから受け取るJSONの形式を定義する --- (※4)
class AskRequest(BaseModel):
    question: str = Field(max_length=1000, description="AIへの質問")


# アプリへ返すJSONの形式を定義する
class AskResponse(BaseModel):
    answer: str = Field(description="AIからの回答")


async def generate_answer(question: str) -> str:
    """質問をAIに渡して回答を生成する"""  # --- (※5)
    # APIキーは環境変数OPENROUTER_API_KEYから自動で読まれる
    async with llm(MODEL_NAME) as m:
        answer = await m.aask(question, system=SYSTEM_PROMPT)
    return answer.strip()


@app.get("/")
def read_root():
    """サーバーが動いているかを確認するためのページ"""  # --- (※6)
    return {"status": "ok"}


@app.post("/api/ask", response_model=AskResponse)
async def ask(req: AskRequest):
    """アプリから届いた質問にAIの回答を返す"""  # --- (※7)
    # 前後の空白を取り除き空の質問はエラーにする --- (※8)
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400,
                            detail="質問を入力してください")
    try:
        answer = await generate_answer(question)
    except Exception as e:
        # 詳しい原因はサーバー側にだけ表示する --- (※9)
        print(f"AI呼び出しエラー: {e}")
        raise HTTPException(status_code=502,
                            detail="AIの呼び出しに失敗しました")
    # 回答をJSONにしてアプリへ返す --- (※10)
    return AskResponse(answer=answer)
