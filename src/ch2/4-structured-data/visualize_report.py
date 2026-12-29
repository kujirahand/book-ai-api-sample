import sys
from collections import Counter
from pathlib import Path

import matplotlib

# 画面を開かずファイルに描画する --- (※1)
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

from structured_pydantic import InquiryList

# グラフのタイトルと色、英語ラベルを定義する
CHART_TITLE = "Customer inquiries"
CHART_COLOR = "#4086c6"
LABELS = {
    "不具合報告": "Bug",
    "機能要望": "Feature",
    "操作質問": "Question",
    "その他": "Other",
}


def create_report(input_path: Path, output_dir: Path) -> None:
    """JSONを集計し棒グラフとレポートを作る""" # --- (※2)
    result = InquiryList.model_validate_json(
        input_path.read_text(encoding="utf-8")
    )
    ids = [item.id for item in result.items]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("結果は1件以上でIDは重複しないようにします")
    counts = Counter(item.category for item in result.items)
    values = [counts[category] for category in LABELS]
    output_dir.mkdir(parents=True, exist_ok=True)

    # カテゴリごとの件数を棒グラフにする --- (※3)
    fig, ax = plt.subplots(figsize=(7, 4))
    try:
        bars = ax.bar(list(LABELS.values()), values, color=CHART_COLOR)
        ax.bar_label(bars, padding=3)
        ax.set_title(CHART_TITLE)
        ax.set_ylabel("Count")
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_ylim(0, max(values) + 1)
        fig.tight_layout()
        fig.savefig(output_dir / "feedback-chart.png", dpi=150)
    finally:
        plt.close(fig)

    # 画像への相対リンクと集計表をMarkdownに保存する --- (※4)
    lines = [
        "# 問い合わせの分類レポート", "",
        f"分類済みの問い合わせは{len(result.items)}件です。", "",
        "![カテゴリ別件数](feedback-chart.png)", "",
        "### カテゴリ別の件数を確認しよう", "",
        "| カテゴリ | 件数 |", "| :--- | ---: |",
    ]
    for category in LABELS:
        lines.append(f"| {category} | {counts[category]} |")
    (output_dir / "feedback-report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main() -> int:
    """保存済みのJSONを可視化する""" # --- (※5)
    base_dir = Path(__file__).resolve().parent
    try:
        create_report(base_dir / "feedback-result.json", base_dir)
        print("保存しました: feedback-chart.png / feedback-report.md")
    except Exception as error:
        print(f"処理に失敗しました: {type(error).__name__}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
