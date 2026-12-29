"""AIを呼び出す処理をまとめたモジュール"""
from llm_ai_api import llm

# 利用するモデルを指定する --- (※1)
MODEL = "openrouter:openai/gpt-6-luna"


def ask_ai(question: str, api_key: str) -> str:
    """質問をAIに送って回答を返す""" # --- (※2)
    # 利用者が入力したキーを引数で渡す
    # コードや実行ファイルにキーを埋め込まない --- (※3)
    return llm(MODEL, api_key=api_key).ask(question)
