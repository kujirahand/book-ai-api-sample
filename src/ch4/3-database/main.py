import datetime
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import ai_client
import database
from security import create_access_token, get_current_user, verify_password

# 静的ファイル（HTML/CSS/JavaScript）が置かれたフォルダのパス
STATIC_DIR = Path(__file__).parent / "static"

# FastAPIアプリケーションのインスタンスを生成する --- (※1)
app = FastAPI(
    title="Calorie Tracker Web App with Auth",
    description=(
        "FastAPIとllm-ai-apiによる"
        "会員制カロリー管理アプリ（SQLite保存・認証付き）"
    ),
)

# テーブルが存在しなければ作成する --- (※2)
database.init_db()

# 静的ファイルフォルダをマウントする
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.post("/api/auth/login")
def login(req: dict):
    """ユーザー名とパスワードを照合してトークンを発行する"""  # --- (※3)
    user = database.find_user_by_name(req["username"])
    # ユーザーが存在しない場合もパスワード違いの場合も同じメッセージを
    # 返すことで登録済みユーザー名の推測を難しくする
    if user is None or not verify_password(
        req["password"], user["hashed_password"]
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="ユーザー名またはパスワードが正しくありません",
        )
    return {
        "access_token": create_access_token(user),
        "token_type": "bearer",
        "username": user["username"],
    }


@app.get("/api/auth/me")
def read_me(current_user: dict = Depends(get_current_user)):
    """ログイン中のユーザー情報を返す"""  # --- (※4)
    # パスワードのハッシュは返さない
    return {"id": current_user["id"], "username": current_user["username"]}


@app.post("/api/estimate")
def estimate_and_record(
    req: dict, current_user: dict = Depends(get_current_user)
):
    """AIでカロリーを推定して記録しその日の一覧と合計を返す"""  # --- (※5)
    food = req["food"]
    day = req["date"]
    try:
        calories = ai_client.estimate_calories(food)
    except Exception:
        ai_client.logger.exception("カロリーの推定に失敗しました")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="カロリーを推定できませんでした",
        )
    # 推定したカロリーを確認なしでそのまま記録する --- (※6)
    database.add_record(current_user["id"], day, food, calories)
    # その日の記録一覧と合計カロリーを返す --- (※7)
    records = database.list_records(current_user["id"], day)
    return {
        "date": day,
        "records": records,
        "total_calories": sum(r["calories"] for r in records),
    }


@app.get("/api/records")
def get_records(
    date: datetime.date | None = None,
    current_user: dict = Depends(get_current_user),
):
    """指定した日（省略時は今日）の記録一覧と合計を返す"""  # --- (※8)
    target = date or datetime.date.today()
    records = database.list_records(current_user["id"], target.isoformat())
    return {
        "date": target.isoformat(),
        "records": records,
        "total_calories": sum(r["calories"] for r in records),
    }


@app.get("/")
def read_index():
    """ブラウザでカロリー管理画面を表示する"""  # --- (※9)
    html_file = STATIC_DIR / "index.html"
    if not html_file.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="index.htmlが見つかりません",
        )
    return FileResponse(html_file)
