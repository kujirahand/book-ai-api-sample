import os

import bcrypt
from fastapi import HTTPException, Request, status

import store

# セッションCookieの署名に使う秘密鍵の設定 --- (※1)
# 既定値はローカル確認専用である
# 本番環境では必ず環境変数 SECRET_KEY で強い秘密鍵を指定すること
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

# パスワードのハッシュ化まわり --- (※2)
# bcrypt が扱えるパスワードの上限（バイト数）
MAX_PASSWORD_BYTES = 72


def get_password_hash(password: str) -> str:
    """パスワードをbcryptでハッシュ化する"""
    data = password.encode("utf-8")
    if len(data) > MAX_PASSWORD_BYTES:
        raise ValueError("パスワードが長すぎます（72バイトまで）")
    hashed = bcrypt.hashpw(data, bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """入力されたパスワードがハッシュと一致するか検証する"""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), hashed_password.encode("utf-8")
        )
    except ValueError:
        # bcrypt が扱える上限（72バイト）を超える入力は不一致として扱う
        return False


def get_current_user(request: Request) -> dict:
    """セッションから現在のログインユーザーを特定する"""  # --- (※3)
    # ログイン時にセッションへ保存したユーザーIDを読み出す
    user_id = request.session.get("user_id")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="ログインが必要です",
        )
    # セッションのユーザーIDから、保存されているユーザーを探す --- (※4)
    user = store.find_user_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="ログインが必要です",
        )
    return user
