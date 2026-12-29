from llm_ai_api import llm

# 使うローカルLLMを選ぶ --- (※1)
# 「lmstudio:モデル名」と書く
MODEL = "lmstudio:google/gemma-4-e4b"

# クライアントを作成する --- (※2)
# 接続先は自分のPCのローカルサーバーなのでAPIキーの設定は不要
client = llm(MODEL)

# モデルへメッセージを送信する --- (※3)
reply = client.ask("こんにちは！自己紹介を1行でしてください")

# AIからの回答テキストを表示する --- (※4)
print("ローカルAIからの返答:")
print(reply)
