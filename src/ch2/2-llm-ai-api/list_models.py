from llm_ai_api import llm

# クライアントを作成する --- (※1)
# OpenRouterはモデル一覧の取得だけならAPIキーがなくても実行できる
client = llm("openrouter:openai/gpt-6-luna")

# 利用できるモデルの一覧を取得する --- (※2)
names = client.models()
print(f"利用できるモデルは {len(names)} 件です")
for name in names[:10]:
    print(name)
