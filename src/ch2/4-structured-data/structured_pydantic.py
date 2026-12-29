import json
import sys
from pathlib import Path
from typing import Literal

from llm_ai_api import StructuredOutputError, llm
from pydantic import BaseModel, ConfigDict

# LLMの設定とCSVの読み込みは別ファイルに分ける --- (※1)
from inquiry_config import MAX_TOKENS, MODEL_NAME, SYSTEM_PROMPT, TIMEOUT
from inquiry_csv import load_inquiries


# 分類結果の構造を定義する --- (※2)
class Inquiry(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    id: int
    category: Literal["不具合報告", "機能要望", "操作質問", "その他"]
    summary: str


class InquiryList(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    items: list[Inquiry]


def validate_result(result: InquiryList, ids: list[int]) -> InquiryList:
    """IDの対応と要約の長さを検証し入力順に並べ直す"""  # --- (※3)
    if sorted(item.id for item in result.items) != sorted(ids):
        raise ValueError("結果のIDに欠落、重複、追加があります")
    for item in result.items:
        item.summary = item.summary.strip()
        if not 1 <= len(item.summary) <= 60:
            raise ValueError("要約が1〜60文字に収まっていません")
    result.items.sort(key=lambda item: ids.index(item.id))
    return result


def classify_inquiries(m, rows: list[dict]) -> InquiryList:
    """スキーマを指定して問い合わせをまとめて分類する"""  # --- (※4)
    try:
        response = m.chat(
            [{"role": "user", "content": json.dumps(rows, ensure_ascii=False)}],
            system=SYSTEM_PROMPT,
            schema=InquiryList,
            extra={
                "provider": {"require_parameters": True},
            },
            max_tokens=MAX_TOKENS,
            timeout=TIMEOUT,
        )
    except StructuredOutputError as error:
        msg = f"構造化出力を取得できませんでした（code: {error.code}）"
        raise ValueError(msg) from error
    return validate_result(response.parsed, [row["id"] for row in rows])


def process_inquiries(
    input_path: Path, output_path: Path, m
) -> InquiryList:
    """検証に成功した結果だけをJSONファイルに保存する"""  # --- (※5)
    rows = load_inquiries(input_path)
    result = classify_inquiries(m, rows)
    text = result.model_dump_json(indent=2)
    output_path.write_text(text + "\n", encoding="utf-8")
    return result


def main() -> int:
    """クライアントを作って処理を実行する"""  # --- (※6)
    base_dir = Path(__file__).resolve().parent
    # APIキーは環境変数から自動で読まれ再試行はせず失敗したら終了する
    try:
        m = llm(MODEL_NAME, max_retries=0)
    except Exception as error:
        print(f"エラー: {error}", file=sys.stderr)
        return 1
    try:
        result = process_inquiries(
            base_dir / "feedback.csv",
            base_dir / "feedback-result.json",
            m,
        )
        for item in result.items:
            print(f"[{item.id}] {item.category} | {item.summary}")
        print("保存しました: feedback-result.json")
    except Exception as error:
        print(f"処理に失敗しました: {type(error).__name__}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
