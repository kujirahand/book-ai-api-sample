"""AIを呼び出す処理をまとめたモジュール"""
from llm_ai_api import llm

# 利用するモデルを指定する --- (※1)
MODEL = "openrouter:openai/gpt-6-luna"

# 要約用のシステムプロンプト --- (※2)
SUMMARY_SYSTEM = "あなたは優秀な編集者です。文書を日本語で簡潔に要約します。"

# 要約するテキストの最大文字数 --- (※3)
MAX_CHARS = 4000


def ask_ai(question: str) -> str:
    """質問をAIに送って回答を返す""" # --- (※4)
    # 単発の質問はaskメソッドで送る
    return llm(MODEL).ask(question)


def summarize_text(text: str) -> str:
    """長い文章を要約して返す""" # --- (※5)
    # 長すぎる文章は先頭だけに切り詰める
    short_text = text[:MAX_CHARS]
    prompt = f"次の文書を要約してください。\n\n{short_text}"
    # systemで役割を指定して要約させる
    return llm(MODEL).ask(prompt, system=SUMMARY_SYSTEM)
