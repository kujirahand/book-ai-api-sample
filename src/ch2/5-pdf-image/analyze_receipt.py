import sys
from pathlib import Path

from llm_ai_api import llm

# マルチモーダル対応のAIモデルを定義する --- (※1)
MODEL_NAME = "openrouter:openai/gpt-6-luna"


def analyze_receipt_image(client, image_path: Path) -> str:
    """領収書画像をAIに送信して必要項目を抽出する"""  # --- (※2)
    prompt = (
        "添付された領収書（レシート）の画像を解析し、"
        "次の項目を抽出して出力してください。\n"
        "項目が見つからない場合は「不明」と記載してください。\n\n"
        "- 発行日: YYYY-MM-DD形式\n"
        "- 支払先店舗名: 店舗名や企業名\n"
        "- 合計金額: 税込金額（円マーク付き数値）\n"
        "- 登録番号: Tから始まる13桁のインボイス制度の登録番号\n\n"
        "余計な挨拶や前置きは含めず、上記の項目一覧のみを出力してください。"
    )

    # テキストプロンプトと画像ファイルをセットで送信する --- (※3)
    return client.ask(prompt, images=[image_path]).strip()


def main() -> int:
    """メイン処理を実行する"""  # --- (※4)
    # APIキーは環境変数から自動で読まれる
    try:
        client = llm(MODEL_NAME)
    except Exception as exc:
        print(f"エラー: {exc}", file=sys.stderr)
        return 1

    base_dir = Path(__file__).resolve().parent
    image_file = base_dir / "receipt.png"
    output_file = base_dir / "receipt_data.txt"

    if not image_file.exists():
        print(f"エラー: {image_file.name}が見つかりません", file=sys.stderr)
        return 1

    print(f"領収書画像を解析中: {image_file.name}...")
    try:
        result = analyze_receipt_image(client, image_file)
        print("\n--- 抽出結果 ---")
        print(result)
        print("----------------\n")

        # 結果をファイルに保存する
        output_file.write_text(result, encoding="utf-8")
        print(f"結果を {output_file.name} に保存しました")
    except Exception as e:
        print(f"処理中にエラーが発生しました: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
