import sys
from llm_ai_api import llm

# クライアントを作成する --- (※1)
# APIキーは環境変数 ANTHROPIC_API_KEY から自動的に読み込まれる
client = llm("anthropic:claude-haiku-latest")

# システムプロンプトを設定する --- (※2)
system_prompt = (
    "あなたは親切で優秀なAIアシスタントです。"
    "質問に対して簡潔かつ分かりやすく日本語で答えてください。"
)

# 会話履歴を保持するリストを準備する --- (※3)
messages = []

print("=== Claudeチャットを起動しました（終了は 'exit' と入力） ===")

# ユーザーとの対話を繰り返すループ --- (※4)
while True:
    try:
        user_input = input("\nあなた: ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\n終了します")
        break

    if not user_input:
        continue
    if user_input.lower() in ("exit", "quit"):
        print("終了します")
        break

    # ユーザーの発言を履歴に追加する --- (※5)
    messages.append({"role": "user", "content": user_input})

    # ストリーミングでClaudeから応答を受け取る --- (※6)
    print("Claude: ", end="", flush=True)
    try:
        full_reply = ""
        for text in client.chat_stream(
            messages,
            max_tokens=1024,
            system=system_prompt,
        ):
            print(text, end="", flush=True)
            full_reply += text
        print()

        # AIの返答を履歴に追加して次回の文脈として保持する --- (※7)
        messages.append({"role": "assistant", "content": full_reply})

    except Exception as e:
        print(f"\nエラーが発生しました: {e}", file=sys.stderr)
        # 失敗した発言は履歴から取り除く（user が連続しないようにする）
        messages.pop()
