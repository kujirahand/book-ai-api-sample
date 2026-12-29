from pathlib import Path

# 利用を許可するAIモデルとデフォルトモデルを指定する --- (※1)
ALLOWED_MODELS = {
    "openrouter:openai/gpt-6-luna",
    "openrouter:google/gemini-3.8-flash",
}
DEFAULT_MODEL = "openrouter:openai/gpt-6-luna"

# 静的ファイルが置かれたフォルダのパス --- (※2)
STATIC_DIR = Path(__file__).parent / "static"
