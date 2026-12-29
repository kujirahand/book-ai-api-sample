import json
import sqlite3
import sys
from pathlib import Path

from llm_ai_api import LLM, llm

# 資料のフォルダとデータベースと埋め込みモデルを指定する --- (※1)
BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "docs"
DB_PATH = BASE_DIR / "rag.db"
EMBED_MODEL = "openrouter:openai/text-embedding-3-small"
# 1つのチャンクの最大文字数
MAX_CHARS = 400


def split_chunks(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """資料のテキストを段落単位のチャンクに分割する"""  # --- (※2)
    chunks = []
    heading = ""
    # 空行で区切って段落の一覧にする
    for para in text.split("\n\n"):
        para = para.strip()
        if para == "":
            continue
        # 見出しの行は覚えておき次の段落の先頭に付ける --- (※3)
        if para.startswith("#"):
            heading = para.lstrip("#").strip()
            continue
        if heading:
            para = f"【{heading}】{para}"
        # 長すぎる段落は最大文字数ごとに切り分ける --- (※4)
        for i in range(0, len(para), max_chars):
            chunks.append(para[i:i + max_chars])
    return chunks


def read_documents(docs_dir: Path) -> list[dict]:
    """フォルダ内の資料を読み込んで出典付きのチャンクにする"""
    items = []
    for path in sorted(docs_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for chunk in split_chunks(text):
            # 出典としてファイル名を一緒に記録する
            items.append({"source": path.name, "text": chunk})
    return items


def get_embeddings(embed_model: LLM, texts: list[str]) -> list[list[float]]:
    """テキストの一覧を埋め込みベクトルの一覧に変換する"""  # --- (※5)
    res = embed_model.embed(texts)
    return res.embeddings


def save_chunks(db_path: Path, items: list[dict]) -> None:
    """チャンクとベクトルをSQLiteのデータベースに保存する"""  # --- (※6)
    conn = sqlite3.connect(db_path)
    # 作り直すために古いテーブルを削除する
    conn.execute("DROP TABLE IF EXISTS chunks")
    conn.execute(
        "CREATE TABLE chunks ("
        " id INTEGER PRIMARY KEY,"
        " source TEXT, text TEXT, vector TEXT)"
    )
    # ベクトルはJSON形式の文字列にして保存する
    for item in items:
        conn.execute(
            "INSERT INTO chunks (source, text, vector) VALUES (?, ?, ?)",
            (item["source"], item["text"], json.dumps(item["vector"])),
        )
    conn.commit()
    conn.close()


def main() -> int:
    """資料を読み込んで検索用のデータベースを作る"""  # --- (※7)
    items = read_documents(DOCS_DIR)
    if not items:
        print(f"エラー: {DOCS_DIR.name}に資料がありません", file=sys.stderr)
        return 1
    print(f"{len(items)}個のチャンクに分割しました")

    # APIキーは環境変数OPENROUTER_API_KEYから自動で読まれる
    embed_model = llm(EMBED_MODEL)
    vectors = get_embeddings(embed_model, [it["text"] for it in items])
    for item, vec in zip(items, vectors):
        item["vector"] = vec
    print(f"ベクトルの次元数: {len(vectors[0])}")

    save_chunks(DB_PATH, items)
    print(f"完了: {DB_PATH.name}に保存しました")
    return 0


if __name__ == "__main__":
    sys.exit(main())
