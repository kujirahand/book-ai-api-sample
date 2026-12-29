"""ask()で質問する基本のプログラム"""
from llm_ai_api import llm

# クライアントを作る --- (※1)
client = llm("openrouter:openai/gpt-6-luna")

# 質問して、返答を文字列で受け取る --- (※2)
answer = client.ask(
    "Pythonの特徴を3行で教えてください",
    system="簡潔に答えるアシスタントとして答えてください",  # --- (※3)
)
print(answer)
