"""2節サンプル（会員制カロリー管理アプリ）の自動テスト共通設定

保存先を一時フォルダーに差し替え、AI呼び出しはモックにする。
"""
import os

# main を読み込む前に、テスト用の秘密鍵を指定する --- (※1)
os.environ["SECRET_KEY"] = "test-secret-key-for-local-tests-32"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import ai_client  # noqa: E402
import main  # noqa: E402
import store  # noqa: E402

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


@pytest.fixture(autouse=True)
def temp_data_files(tmp_path, monkeypatch):
    """ユーザー情報と食事記録の保存先を一時フォルダーにする --- (※4)"""
    monkeypatch.setattr(store, "USERS_FILE", tmp_path / "users.json")
    monkeypatch.setattr(store, "RECORDS_FILE", tmp_path / "records.json")


@pytest.fixture
def client():
    """FastAPIアプリを呼び出すテスト用クライアント（Cookieを保持する）"""
    return TestClient(main.app)


@pytest.fixture
def new_client():
    """別のブラウザを想定した、新しいクライアントを作る関数を返す"""

    def _new_client() -> TestClient:
        return TestClient(main.app)

    return _new_client


@pytest.fixture
def make_user():
    """store.add_user でユーザーを作る関数を返す --- (※5)"""

    def _make_user(username: str, password: str = "password123"):
        user = store.add_user(username, password)
        assert user is not None
        return user

    return _make_user


@pytest.fixture
def login():
    """指定したクライアントでログインAPIを呼ぶ関数を返す"""

    def _login(client, username: str, password: str = "password123"):
        return client.post(
            "/api/auth/login",
            data={"username": username, "password": password},
            follow_redirects=False,
        )

    return _login


@pytest.fixture
def login_client(client, make_user, login):
    """ユーザー alice を作成し、ログイン済みのクライアント --- (※6)"""
    make_user("alice")
    assert login(client, "alice").status_code == 303
    return client


@pytest.fixture
def fake_calories():
    """モックが返すカロリー（kcal）"""
    return FAKE_CALORIES
