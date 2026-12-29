"""AIを呼び出す処理をまとめたモジュール"""
import re

from llm_ai_api import llm

# 利用するモデルを指定する --- (※1)
MODEL = "openrouter:openai/gpt-6-luna"

# SQL生成用のsystemプロンプト --- (※2)
SQL_SYSTEM = (
    "あなたはSQLiteの専門家です。\n"
    "ユーザーの質問に答えるSQLを作ります。\n"
    "スキーマに無いテーブルやカラムは使いません。\n"
    "SELECT文だけを出力し、説明文は付けません。"
)

# 選べるグラフの種類 --- (※3)
CHART_TYPES = ("bar", "line", "pie", "none")


def clean_sql_text(text: str) -> str:
    """AIの出力からコードフェンスを取り除く""" # --- (※4)
    text = re.sub(r"```(?:sql)?", "", text, flags=re.IGNORECASE)
    return text.strip()


def generate_sql(question: str, schema: str) -> str:
    """質問とスキーマからSQLを生成する""" # --- (※5)
    prompt = f"# スキーマ\n{schema}\n\n# 質問\n{question}"
    text = llm(MODEL).ask(prompt, system=SQL_SYSTEM)
    return clean_sql_text(text)


def normalize_chart_type(text: str, columns: list, rows: list) -> str:
    """AIの答えからグラフ種別を取り出して検証する""" # --- (※6)
    lowered = text.lower()
    for chart in CHART_TYPES:
        if chart in lowered:
            return chart
    # 見つからないときは、数値列があれば棒グラフにする
    has_number = any(
        isinstance(v, (int, float)) for row in rows for v in row
    )
    return "bar" if has_number else "none"


def choose_chart(question: str, columns: list, rows: list) -> str:
    """結果に合うグラフの種類をAIに選ばせる""" # --- (※7)
    prompt = (
        f"質問: {question}\n"
        f"列名: {columns}\n"
        f"先頭5行: {rows[:5]}\n"
        "この結果に最も合うグラフを、"
        "bar, line, pie, none のどれか1語だけで答えてください。"
    )
    text = llm(MODEL).ask(prompt)
    return normalize_chart_type(text, columns, rows)


def summarize_result(question: str, columns: list, rows: list) -> str:
    """結果の傾向をAIに日本語で要約させる""" # --- (※8)
    lines = [" | ".join(columns)]
    for row in rows[:20]:
        lines.append(" | ".join(str(v) for v in row))
    prompt = (
        f"質問: {question}\n"
        "次の集計結果から、傾向や気づきを日本語で簡潔に要約してください。\n\n"
        + "\n".join(lines)
    )
    return llm(MODEL).ask(prompt)
