import datetime
from pathlib import Path

from fastapi import Depends, FastAPI, Form, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from starlette.middleware.sessions import SessionMiddleware

import ai_client
import store
from rate_limit import limit_auth_requests, limit_estimate
from security import (
    HTTPS_ONLY,
    SECRET_KEY,
    get_current_user,
    verify_invite_code,
    verify_password,
)

# 静的ファイル（HTML/CSS/JavaScript）が置かれたフォルダのパス
STATIC_DIR = Path(__file__).parent / "static"

# テンプレートエンジン（staticフォルダーをテンプレート置き場にする）
templates = Jinja2Templates(directory=STATIC_DIR)

# FastAPIアプリケーションのインスタンスを生成する --- (※1)
app = FastAPI(
    title="Calorie Tracker Web App with Auth",
    description=(
        "FastAPIとllm-ai-apiによる"
        "会員制カロリー管理アプリ（JSON保存・認証付き）"
    ),
)

# セッション（署名つきCookie）を使えるようにする --- (※2)
app.add_middleware(
    SessionMiddleware, secret_key=SECRET_KEY, https_only=HTTPS_ONLY
)

# ログインとユーザー登録の回数を制限する
app.middleware("http")(limit_auth_requests)

# 静的ファイルフォルダをマウントする
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.post("/api/auth/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
):
    """フォームの入力を照合してログイン状態にする"""  # --- (※3)
    user = store.find_user_by_name(username)
    # ユーザーが存在しない場合もパスワード違いの場合も区別せず
    # エラー表示つきでログイン画面へ戻す
    if user is None or not verify_password(
        password, user["hashed_password"]
    ):
        return RedirectResponse("/?error=1", status_code=303)
    # セッションにユーザーIDを保存する（署名つきCookieとして送られる）
    request.session["user_id"] = user["id"]
    return RedirectResponse("/", status_code=303)


@app.post("/api/auth/signup")
def signup(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    invite_code: str = Form(""),
):
    """招待コードを検証してユーザーを登録しログイン状態にする"""  # --- (※4)
    if not verify_invite_code(invite_code):
        return RedirectResponse("/?invite_error=1", status_code=303)
    try:
        user = store.add_user(username, password)
    except ValueError:
        # パスワードが長すぎるときはエラー表示つきで画面へ戻す
        return RedirectResponse("/?password_error=1", status_code=303)
    # ユーザー名が重複していればエラー表示つきで画面へ戻す
    if user is None:
        return RedirectResponse("/?signup_error=1", status_code=303)
    # 登録できたらそのままログイン状態にする
    request.session["user_id"] = user["id"]
    return RedirectResponse("/", status_code=303)


@app.post("/api/auth/logout")
def logout(request: Request):
    """セッションを破棄してログアウトする"""  # --- (※5)
    request.session.clear()
    return RedirectResponse("/", status_code=303)


class EstimateRequest(BaseModel):
    """カロリー推定で受け取る入力の形式と文字数の上限"""

    food: str = Field(min_length=1, max_length=100)
    date: datetime.date


@app.post("/api/estimate")
def estimate_and_record(
    req: EstimateRequest, current_user: dict = Depends(get_current_user)
):
    """AIでカロリーを推定して記録しその日の一覧と合計を返す"""  # --- (※6)
    # ログイン済みで入力も正しいリクエストだけを数える
    limit_estimate()
    food = req.food
    day = req.date.isoformat()
    try:
        calories = ai_client.estimate_calories(food)
    except Exception:
        ai_client.logger.exception("カロリーの推定に失敗しました")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="カロリーを推定できませんでした",
        )
    # 推定したカロリーを確認なしでそのまま記録する --- (※7)
    store.add_record(current_user["id"], day, food, calories)
    # その日の記録一覧と合計カロリーを返す --- (※8)
    records = store.list_records(current_user["id"], day)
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
    """指定した日（省略時は今日）の記録一覧と合計を返す"""  # --- (※9)
    target = date or datetime.date.today()
    records = store.list_records(current_user["id"], target.isoformat())
    return {
        "date": target.isoformat(),
        "records": records,
        "total_calories": sum(r["calories"] for r in records),
    }


@app.get("/")
def read_index(request: Request):
    """セッションを確認し画面表示を切り替えたHTMLを返す"""  # --- (※10)
    user_id = request.session.get("user_id")
    user = store.find_user_by_id(user_id) if user_id is not None else None
    context = {
        "user": user,
        "login_error": request.query_params.get("error") == "1",
        "signup_error": request.query_params.get("signup_error") == "1",
        "password_error": request.query_params.get("password_error") == "1",
        "invite_error": request.query_params.get("invite_error") == "1",
    }
    return templates.TemplateResponse(request, "index.html", context)
