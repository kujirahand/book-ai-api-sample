from pathlib import Path

import pandas as pd
from llm_ai_api import llm

# ファイル名と分類の選択肢を定義する --- (※1)
INPUT_FILENAME = "feedback.csv"
EXCEL_FILENAME = "feedback-result.xlsx"
MODEL_NAME = "openrouter:openai/gpt-6-luna"
CATEGORIES = ("不具合報告", "機能要望", "操作質問", "その他")
SYSTEM_PROMPT = (
    f"カテゴリは「{'、'.join(CATEGORIES)}」から1つ選んでください。\n"
    "緊急度は、業務が止まる場合は高、通常の対応が必要なら普通、"
    "要望や感想など急がないものは低としてください。\n"
    "返答は「カテゴリ,緊急度」の1行だけにしてください。"
)


def classify_inquiry(m, inquiry: str) -> tuple[str, str]:
    """1件の問い合わせからカテゴリと緊急度を得る"""  # --- (※2)
    result = m.ask(inquiry, system=SYSTEM_PROMPT)
    category, urgency = result.strip().split(",")
    return category.strip(), urgency.strip()


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    m = llm(MODEL_NAME)

    # CSVを読み込み、問い合わせ本文だけをAIに渡す --- (※3)
    df = pd.read_csv(
        base_dir / INPUT_FILENAME, dtype=str, keep_default_na=False
    )
    results = [classify_inquiry(m, text) for text in df["問い合わせ内容"]]
    columns = ["カテゴリ", "緊急度"]
    df[columns] = pd.DataFrame(results, columns=columns)

    # 元の4列と判定結果をExcelに保存する --- (※4)
    with pd.ExcelWriter(
        base_dir / EXCEL_FILENAME, engine="xlsxwriter",
        engine_kwargs={"options": {"strings_to_formulas": False}},
    ) as writer:
        df.to_excel(writer, index=False)

    print(f"保存しました: {EXCEL_FILENAME}")


if __name__ == "__main__":
    main()
