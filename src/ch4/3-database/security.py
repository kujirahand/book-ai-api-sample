import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

import database

# JWT（認証トークン）の設定 --- (※1)
# 本番環境では必ず環境変数 JWT_SECRET_KEY で強い秘密鍵を指定すること
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # トークンの有効期限は24時間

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


def create_access_token(user: dict) -> str:
    """ログイン済みであることを証明するJWTトークンを発行する"""  # --- (※3)
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {
        "sub": str(user["id"]),  # トークンの主体（ユーザーID）
        "username": user["username"],
        "exp": expire,  # 有効期限
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# Authorizationヘッダーからトークンを取り出す仕組み --- (※4)
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict:
    """トークンを検証し現在のログインユーザーを特定する"""  # --- (※5)
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="ログインが必要です",
        )
    try:
        payload = jwt.decode(
            credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM]
        )
        user_id = int(payload.get("sub"))
    except (jwt.InvalidTokenError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="認証トークンが無効です",
        )
    # トークンのユーザーIDから、保存されているユーザーを探す
    user = database.find_user_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="ユーザーが見つかりません",
        )
    return user
