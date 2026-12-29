import json
import logging

from llm_ai_api import llm

# カロリー推定に使うAIモデルを指定する --- (※1)
DEFAULT_MODEL = "openrouter:openai/gpt-6-luna"

# 推定と記録で許可するカロリー（kcal）の上限 --- (※2)
MAX_CALORIES = 5000

# ロガーを設定する（他のモジュールからは ai_client.logger で参照する）
logger = logging.getLogger(__name__)


def estimate_calories(food: str) -> int:
    """食べ物の名前からAIにカロリー（kcal）を推定させる"""  # --- (※3)
    # APIキーは環境変数OPENROUTER_API_KEYから自動で読む
    prompt = (
        "次の食べ物の1人前のカロリー(kcal)を推定してください。\n"
        '{"calories": 数値} という形式のJSONだけを返してください。\n'
        f"食べ物: {food}"
    )
    with llm(DEFAULT_MODEL) as client:
        response = client.ask(prompt)
    # 応答のJSONを読み、calories が妥当な整数か検証する --- (※4)
    # コードフェンス（```json と ```）で囲まれていれば取り除く
    body = response.strip().removeprefix("```json")
    body = body.removeprefix("```").removesuffix("```")
    data = json.loads(body)
    calories = data["calories"]
    # bool は int の仲間なので、先に除外する
    if isinstance(calories, bool) or not isinstance(calories, int):
        raise ValueError(f"caloriesが整数ではありません: {calories!r}")
    if not 0 <= calories <= MAX_CALORIES:
        raise ValueError(f"caloriesが範囲外です: {calories}")
    return calories
