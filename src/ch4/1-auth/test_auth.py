"""ログインと画面表示、ユーザー作成のテスト"""

import security
import store


def test_read_root(client):
    """トップページで未ログイン時は記録画面が出力されない --- (※1)"""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")
    assert "カロリー管理アプリ" in response.text
    assert 'id="appArea"' not in response.text
    assert '<div id="authArea" class="auth-area">' in response.text
    assert client.get("/static/style.css").status_code == 200
    assert client.get("/static/main.js").status_code == 200


def test_login_unknown_user(client, login):
    """登録されていないユーザーは303で /?error=1 へリダイレクトされる --- (※2)"""
    response = login(client, "nobody")
    assert response.status_code == 303
    assert response.headers["location"] == "/?error=1"
    top = client.get("/?error=1")
    assert "ユーザー名またはパスワードが正しくありません" in top.text
    assert 'id="appArea"' not in top.text


def test_login_success(client, make_user, login):
    """ログインに成功すると303でリダイレクトされ、記録画面が表示される --- (※3)"""
    make_user("alice")
    response = login(client, "alice")
    assert response.status_code == 303
    assert response.headers["location"] == "/"

    top = client.get("/")
    assert top.status_code == 200
    assert "alice さん" in top.text
    assert '<div id="appArea" class="app-area">' in top.text
    assert 'id="authArea"' not in top.text


def test_login_wrong_password(client, make_user, login):
    """パスワードが違うと303で /?error=1 へリダイレクトされる --- (※4)"""
    make_user("bob", "bob-password")
    response = login(client, "bob", "wrong-password")
    assert response.status_code == 303
    assert response.headers["location"] == "/?error=1"
    top = client.get("/?error=1")
    assert "ユーザー名またはパスワードが正しくありません" in top.text
    assert 'id="appArea"' not in top.text


def test_logout(login_client):
    """ログアウトすると303でリダイレクトされ、ログイン画面に戻る --- (※5)"""
    response = login_client.post("/api/auth/logout", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/"
    top = login_client.get("/")
    assert 'id="appArea"' not in top.text
    assert '<div id="authArea" class="auth-area">' in top.text


def test_signup_creates_user_and_logs_in(client):
    """登録すると303でトップへ戻り、そのままログイン状態になる"""
    response = client.post(
        "/api/auth/signup",
        data={"username": "erin", "password": "password123"},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/"
    assert client.get("/api/records").status_code == 200


def test_signup_duplicate_redirects_with_error(client):
    """同じユーザー名で再び登録すると、エラー付きで画面へ戻る"""
    body = {"username": "erin", "password": "password123"}
    client.post("/api/auth/signup", data=body, follow_redirects=False)
    response = client.post(
        "/api/auth/signup", data=body, follow_redirects=False
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/?signup_error=1"


def test_add_user_saves_hashed_password(make_user):
    """パスワードはハッシュ化して保存され、元の文字列は残らない --- (※6)"""
    user = make_user("carol", "carol-password")
    assert user["id"] == 1
    assert user["hashed_password"] != "carol-password"
    assert make_user("dave")["id"] == 2


def test_add_user_duplicate_returns_none(make_user):
    """同じユーザー名を追加すると None が返る --- (※7)"""
    make_user("alice")
    assert store.add_user("alice", "password123") is None


def test_verify_password_rejects_overlong_password():
    """72バイトを超えるパスワードは、エラーでなく不一致として扱う --- (※8)"""
    hashed = security.get_password_hash("password123")
    assert security.verify_password("a" * 100, hashed) is False


def test_signup_overlong_password_redirects_with_error(client):
    """日本語25文字（75バイト）のパスワードは、エラー付きで画面へ戻る"""
    response = client.post(
        "/api/auth/signup",
        data={"username": "frank", "password": "あ" * 25},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/?password_error=1"
    assert "パスワードが長すぎます" in client.get("/?password_error=1").text
    assert store.find_user_by_name("frank") is None
    # 上限ちょうどの72バイトなら登録できる
    assert store.add_user("frank", "あ" * 24) is not None
