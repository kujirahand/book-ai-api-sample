import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

# DBファイルのパス（環境変数 DATABASE_PATH で変更できる） --- (※1)
DEFAULT_PATH = Path(__file__).parent / "calorie.db"
DATABASE_PATH = os.getenv("DATABASE_PATH", str(DEFAULT_PATH))


@contextmanager
def connect():
    """DBに接続し with を抜けるときに保存して閉じる"""  # --- (※2)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # 列名で値を取り出せるようにする
    with closing(conn), conn:  # 正常時は保存し例外時は取り消して閉じる
        yield conn


def init_db() -> None:
    """テーブルが存在しなければ作成する"""  # --- (※3)
    with connect() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                hashed_password TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                food TEXT NOT NULL,
                calories INTEGER NOT NULL
            );
        """)


def create_user(username: str, hashed_password: str) -> dict | None:
    """ユーザーを登録する（重複していればNoneを返す）"""  # --- (※4)
    sql = "INSERT INTO users (username, hashed_password) VALUES (?, ?)"
    try:
        with connect() as conn:
            cur = conn.execute(sql, (username, hashed_password))
    except sqlite3.IntegrityError:
        return None  # UNIQUE制約違反（同じユーザー名が既にある）
    return {
        "id": cur.lastrowid,
        "username": username,
        "hashed_password": hashed_password,
    }


def find_user_by_name(username: str) -> dict | None:
    """ユーザー名からユーザーを探す（ログイン時に使う）"""
    with connect() as conn:
        sql = "SELECT * FROM users WHERE username = ?"
        row = conn.execute(sql, (username,)).fetchone()
    return dict(row) if row else None


def find_user_by_id(user_id: int) -> dict | None:
    """ユーザーIDからユーザーを探す（トークンの検証時に使う）"""
    with connect() as conn:
        sql = "SELECT * FROM users WHERE id = ?"
        row = conn.execute(sql, (user_id,)).fetchone()
    return dict(row) if row else None


def add_record(user_id: int, date: str, food: str, calories: int) -> dict:
    """食事の記録を1件追加して追加した記録を返す"""  # --- (※5)
    sql = "INSERT INTO records (user_id, date, food, calories)"
    with connect() as conn:
        cur = conn.execute(
            sql + " VALUES (?, ?, ?, ?)", (user_id, date, food, calories)
        )
    return {
        "id": cur.lastrowid,
        "date": date,
        "food": food,
        "calories": calories,
    }


def list_records(user_id: int, date: str) -> list[dict]:
    """そのユーザーの、指定した日の記録を追加順のリストで返す"""
    with connect() as conn:
        sql = "SELECT id, date, food, calories FROM records"
        sql += " WHERE user_id = ? AND date = ? ORDER BY id"
        rows = conn.execute(sql, (user_id, date)).fetchall()
    return [dict(row) for row in rows]
