import sqlite3
from collections.abc import Iterator
from contextlib import asynccontextmanager, closing
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, StringConstraints

BASE_DIR = Path(__file__).parent
DB_FILE = BASE_DIR / "todo.db"
HTML_FILE = BASE_DIR / "static" / "index.html"


def connect_db() -> sqlite3.Connection:
    """データベースに接続する"""
    # FastAPIは接続の作成と利用を別スレッドで行うことがあるため、チェックを無効にする
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """テーブルがなければ作成する"""
    with closing(connect_db()) as conn, conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            )
            """
        )


def get_db() -> Iterator[sqlite3.Connection]:
    """リクエストごとに接続を用意し、終わったら閉じる"""
    with closing(connect_db()) as conn:
        yield conn


@asynccontextmanager
async def lifespan(app: FastAPI):
    """アプリの起動時にデータベースを準備する"""
    init_db()
    yield


app = FastAPI(title="ToDoアプリ", lifespan=lifespan)

Db = Annotated[sqlite3.Connection, Depends(get_db)]
# 前後の空白を除いて1〜200文字のタスク名だけを受け付ける
Title = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)
]


class TodoCreate(BaseModel):
    """タスク追加時の入力"""

    title: Title


class TodoUpdate(BaseModel):
    """完了切り替え時の入力"""

    done: bool


class Todo(BaseModel):
    """APIが返すタスク"""

    id: int
    title: str
    done: bool
    created_at: str


@app.get("/")
def read_root() -> FileResponse:
    """画面のHTMLを返す"""
    return FileResponse(HTML_FILE)


@app.get("/api/todos")
def list_todos(db: Db) -> list[Todo]:
    """タスクを新しい順に返す"""
    rows = db.execute("SELECT * FROM todos ORDER BY id DESC").fetchall()
    return [Todo(**row) for row in rows]


@app.post("/api/todos", status_code=201)
def create_todo(todo: TodoCreate, db: Db) -> Todo:
    """タスクを追加する"""
    with db:
        row = db.execute(
            "INSERT INTO todos (title) VALUES (?) RETURNING *", (todo.title,)
        ).fetchone()
    return Todo(**row)


@app.patch("/api/todos/{todo_id}")
def update_todo(todo_id: int, todo: TodoUpdate, db: Db) -> Todo:
    """タスクの完了状態を切り替える"""
    with db:
        row = db.execute(
            "UPDATE todos SET done = ? WHERE id = ? RETURNING *",
            (todo.done, todo_id),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="タスクが見つかりません")
    return Todo(**row)


@app.delete("/api/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int, db: Db) -> None:
    """タスクを削除する"""
    with db:
        cursor = db.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="タスクが見つかりません")
