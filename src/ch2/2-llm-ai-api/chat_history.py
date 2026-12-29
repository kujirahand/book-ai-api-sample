"""chat()で会話を続けるプログラム"""
from llm_ai_api import llm

client = llm("openrouter:openai/gpt-6-luna")

# 会話の履歴を用意して送る --- (※1)
question = (
    "「水が顔を映すように人の心は他の人の心を映す」"
    "という格言の意味は何ですか？"
)
messages = [{"role": "user", "content": question}]
result = client.chat(messages)
print(result.text)  # --- (※2)

# 返答を履歴に加えて、会話を続ける --- (※3)
messages.append({"role": "assistant", "content": result.text})
follow_up = "この言葉を仕事にどう役立てることができますか？"
messages.append({"role": "user", "content": follow_up})
result = client.chat(messages)
print(result.text)

# 使用したトークン量を確認する --- (※4)
print("入力トークン:", result.usage.input_tokens)
print("出力トークン:", result.usage.output_tokens)
