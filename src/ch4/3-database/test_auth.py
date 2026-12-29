"""ログインと画面表示、ユーザー作成のテスト"""

import create_user
import database
import security


def test_read_root(client):
    """トップページでカロリー管理画面のHTMLが返ることを確認する --- (※1)"""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")
    assert "カロリー管理アプリ" in response.text
    assert client.get("/static/style.css").status_code == 200
    assert client.get("/static/main.js").status_code == 200


def test_login_and_me(client, make_user, login, auth_header):
    """add_user で作ったユーザーでログインし、me が取れる --- (※2)"""
    make_user("alice")
    response = login("alice")
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "alice"
    assert data["token_type"] == "bearer"

    headers = auth_header(data["access_token"])
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["username"] == "alice"

    # トークンがなければ、自分の情報は取れない
    assert client.get("/api/auth/me").status_code == 401


def test_login_failure(make_user, login):
    """パスワード違いも未登録ユーザーも、同じ401になる --- (※3)"""
    make_user("bob", "bob-password")
    assert login("bob", "wrong-password").status_code == 401
    assert login("bob", "bob-password").status_code == 200

    # 存在しないユーザーも同じ401（登録有無を推測させない）
    assert login("nobody", "whatever1").status_code == 401


def test_add_user_duplicate_returns_none(make_user):
    """同じユーザー名を追加すると None が返る --- (※4)"""
    user = make_user("dup_user")
    assert user["username"] == "dup_user"
    assert create_user.add_user("dup_user", "password123") is None


def test_verify_password_rejects_overlong_password():
    """72バイトを超えるパスワードは、エラーでなく不一致として扱う --- (※5)"""
    hashed = security.get_password_hash("password123")
    assert security.verify_password("a" * 100, hashed) is False


def test_create_user_rejects_overlong_password(monkeypatch, capsys):
    """72バイトを超えるパスワードは、登録せずに理由を表示する"""
    monkeypatch.setattr("sys.argv", ["create_user.py", "frank"])
    monkeypatch.setattr("getpass.getpass", lambda prompt: "あ" * 25)
    create_user.main()
    assert "パスワードが長すぎます" in capsys.readouterr().out
    assert database.find_user_by_name("frank") is None
