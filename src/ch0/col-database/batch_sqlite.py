"""SQLiteで進捗を管理しながらAIで一括処理するバッチ処理"""
import sqlite3
import time
from pathlib import Path

from llm_ai_api import llm

DB_PATH = Path(__file__).parent / "batch_tasks.db"
MODEL = "openrouter:openai/gpt-6-luna"
MAX_RETRIES = 3
SAMPLE_TEXTS = [
    "会議の日程を来週の月曜10時に変更したいです",
    "先月の請求書がまだ届いていません", "アプリが起動しない問題を報告します",
    "新しい料金プランの資料を送ってください",
]
INSTRUCTION = (
    "次の文章を「日程」「請求」「不具合」「資料」「使い方」の"
    "どれかに分類し、分類名だけを返してください"
)


def open_db() -> sqlite3.Connection:
    """batch_tasks.dbに接続し、タスク管理テーブルを用意する"""  # --- (※1)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        "CREATE TABLE IF NOT EXISTS tasks ("
        " id INTEGER PRIMARY KEY AUTOINCREMENT, input_text TEXT NOT NULL,"
        " status TEXT DEFAULT 'pending', result TEXT, error_message TEXT,"
        " created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,"
        " updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
    )
    count = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    if count == 0:
        rows = [(text,) for text in SAMPLE_TEXTS]
        conn.executemany("INSERT INTO tasks (input_text) VALUES (?)", rows)
    conn.commit()
    return conn


def fetch_targets(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    """未処理（pending）とエラーのタスクを取得する"""  # --- (※2)
    return conn.execute(
        "SELECT id, input_text FROM tasks"
        " WHERE status IN ('pending', 'error') ORDER BY id"
    ).fetchall()


def classify(client, text: str) -> str:
    """AIに分類させ、エラー時は指数バックオフで再試行する"""  # --- (※3)
    wait = 1
    for attempt in range(MAX_RETRIES + 1):
        try:
            return client.ask(f"{INSTRUCTION}\n\n文章: {text}")
        except Exception:
            if attempt == MAX_RETRIES:
                raise
            time.sleep(wait)
            wait *= 2


def save_result(conn: sqlite3.Connection, task_id: int, result: str) -> None:
    """結果を保存し、コミットしてステータスをdoneに更新する"""  # --- (※4)
    conn.execute(
        "UPDATE tasks SET status = 'done', result = ?, error_message = NULL,"
        " updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (result, task_id),
    )
    conn.commit()


def main() -> None:
    """未処理のタスクを1件ずつ処理し、進捗を表示する"""
    conn = open_db()
    client = llm(MODEL)
    targets = fetch_targets(conn)
    total = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    done = total - len(targets)
    started = time.time()
    for task in targets:
        try:
            result = classify(client, task["input_text"])
            save_result(conn, task["id"], result)
            done += 1
        except Exception as e:
            # エラー理由を記録し、ステータスをerrorに更新する
            conn.execute(
                "UPDATE tasks SET status = 'error', error_message = ?,"
                " updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (str(e), task["id"]),
            )
            conn.commit()
        # 完了件数と残り件数、経過時間を進捗として表示する --- (※5)
        print(f"進捗: {done}/{total}件 残り{total - done}件"
              f" 経過{int(time.time() - started)}秒")


if __name__ == "__main__":
    main()
