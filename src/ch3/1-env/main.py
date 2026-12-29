from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from llm_ai_api import llm

# 環境変数からAPIキーなどを読み込むクライアントを生成する --- (※1)
client = llm("openrouter:openai/gpt-6-luna")

# FastAPIアプリケーションのインスタンスを生成する --- (※2)
app = FastAPI()


# ルートパスへのGETリクエストを処理する関数を定義する
@app.get("/")
def read_root():
    """ブラウザにWeb画面のHTMLファイルを返す""" # --- (※3)
    html_file = Path(__file__).parent / "index.html"
    return FileResponse(html_file)


# 料理のカロリーを調べるAPIエンドポイントを定義する
@app.get("/api/calorie")
def get_calorie(dish: str = "カレーライス"):
    """料理名を受け取りAIで推定カロリーを調べて返す""" # --- (※4)
    # AIへ渡すプロンプトを作成する
    prompt = (
        f"料理「{dish}」の1人前の推定カロリーと栄養の特徴を、"
        "60文字以内の日本語で教えてください"
    )
    # AIのAPIを呼び出して回答を取得する
    calorie_text = client.ask(prompt).strip()
    # 料理名とカロリー情報を辞書形式で返却する --- (※5)
    return {"dish": dish, "calorie": calorie_text}
