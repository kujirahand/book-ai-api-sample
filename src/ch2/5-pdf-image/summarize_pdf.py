import sys
from pathlib import Path

from llm_ai_api import llm
from pypdf import PdfReader

# 利用するAIモデルを定義する --- (※1)
MODEL_NAME = "openrouter:openai/gpt-6-luna"


def extract_text_from_pdf(pdf_path: Path) -> str:
    """PDFファイルから全ページのテキストを抽出する"""  # --- (※2)
    reader = PdfReader(str(pdf_path))
    pages_text = []
    # ページごとにテキストを取り出して連結する
    for page in reader.pages:
        text = page.extract_text(extraction_mode="layout")
        if text:
            pages_text.append(text)
    return "\n".join(pages_text)


def summarize_text(client, document_text: str) -> str:
    """抽出したテキストをAIに渡して要約レポートを生成する"""  # --- (※3)
    system_prompt = (
        "あなたは優秀なビジネスアシスタントです。\n"
        "提供された文書を読み込み、次の3つの項目で整理した"
        "Markdown形式の要約レポートを作成してください。\n"
        "1. 重要ポイント（箇条書き）\n"
        "2. 決定事項（箇条書き）\n"
        "3. 次のアクション（箇条書き）\n"
        "本文に書かれていない推測は含めず、客観的に要約してください。"
    )
    # AIのAPIを呼び出す
    response = client.chat(
        [{"role": "user", "content": document_text}],
        system=system_prompt,
    )
    return response.text.strip()


def process_pdf(input_path: Path, output_path: Path, client) -> None:
    """PDFを読み込んで要約しMarkdownファイルとして保存する"""  # --- (※4)
    print(f"PDFを読み込み中: {input_path.name}")
    text = extract_text_from_pdf(input_path)
    if not text.strip():
        raise ValueError("PDFからテキストを抽出できませんでした")

    print(f"テキスト抽出完了（文字数: {len(text)}文字）")
    print("AIで要約中...")
    summary = summarize_text(client, text)

    # 要約結果をMarkdownファイルに保存する
    output_path.write_text(summary, encoding="utf-8")
    print(f"要約を保存しました: {output_path.name}")


def main() -> int:
    """メイン処理を実行する"""  # --- (※5)
    # APIキーは環境変数から自動で読まれる
    try:
        client = llm(MODEL_NAME)
    except Exception as exc:
        print(f"エラー: {exc}", file=sys.stderr)
        return 1

    base_dir = Path(__file__).resolve().parent
    input_file = base_dir / "sample_report.pdf"
    output_file = base_dir / "report_summary.md"

    if not input_file.exists():
        print(f"エラー: {input_file.name}が見つかりません", file=sys.stderr)
        return 1

    print("PDFの要約処理を開始します...")
    try:
        process_pdf(input_file, output_file, client)
    except Exception as e:
        print(f"処理中にエラーが発生しました: {e}", file=sys.stderr)
        return 1

    print("すべての処理が完了しました")
    return 0


if __name__ == "__main__":
    sys.exit(main())
