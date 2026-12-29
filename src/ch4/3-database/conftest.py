"""3節サンプル（SQLite保存の会員制カロリー管理アプリ）の自動テスト共通設定

データベースはテスト専用の一時ファイルを使い、AIを呼び出す関数
（estimate_calories）はモック（偽物）に差し替えるので、
APIキーがなくても実行できる。
"""

import os
import tempfile
from pathlib import Path

# main を読み込む前に、テスト用DBと秘密鍵を指定する --- (※1)
_tmp_dir = tempfile.mkdtemp(prefix="auth_db_test_")
os.environ["DATABASE_PATH"] = str(Path(_tmp_dir) / "test_calorie.db")
os.environ["JWT_SECRET_KEY"] = "test-secret-key-for-local-tests-32"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import ai_client  # noqa: E402
import create_user  # noqa: E402
import main  # noqa: E402

FAKE_CALORIES = 500


def _fake_estimate_calories(food):
    """AI呼び出しのモック。いつでも決まったカロリーを返す --- (※2)"""
    return FAKE_CALORIES


@pytest.fixture(autouse=True)
def mock_estimate_calories(monkeypatch):
    """全テストでAI呼び出しをモックに差し替える --- (※3)"""
    monkeypatch.setattr(
        ai_client, "estimate_calories", _fake_estimate_calories
    )


@pytest.fixture
def client():
    """FastAPIアプリを呼び出すテスト用クライアント --- (※4)"""
    return TestClient(main.app)


@pytest.fixture
def make_user():
    """create_user.add_user でユーザーを作る関数を返す --- (※5)"""

    def _make_user(username: str, password: str = "password123"):
        user = create_user.add_user(username, password)
        assert user is not None
        return user

    return _make_user


@pytest.fixture
def login(client):
    """ログインAPIを呼ぶ関数を返す"""

    def _login(username: str, password: str = "password123"):
        return client.post(
            "/api/auth/login",
            json={"username": username, "password": password},
        )

    return _login


@pytest.fixture
def auth_header():
    """トークンから認証ヘッダーを作る関数を返す"""

    def _auth_header(token: str) -> dict:
        return {"Authorization": f"Bearer {token}"}

    return _auth_header


@pytest.fixture
def user_headers(make_user, login, auth_header):
    """ユーザーを作ってログインし、認証ヘッダーを返す関数 --- (※6)"""

    def _user_headers(username: str) -> dict:
        make_user(username)
        token = login(username).json()["access_token"]
        return auth_header(token)

    return _user_headers


@pytest.fixture
def fake_calories():
    """モックが返すカロリー（kcal）"""
    return FAKE_CALORIES
