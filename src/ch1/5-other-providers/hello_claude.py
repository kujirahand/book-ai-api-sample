from llm_ai_api import llm

# クライアントを作成する --- (※1)
# APIキーは環境変数 ANTHROPIC_API_KEY から自動的に読み込まれる
client = llm("anthropic:claude-haiku-latest")

# Claudeモデルへメッセージを送信する --- (※2)
reply = client.ask(
    "こんにちは！自己紹介を1行でしてください",
    max_tokens=1024,
)

# AIからの回答テキストを取り出して表示する --- (※3)
print("Claudeからの返答:")
print(reply)
