"""データベースへの保存（永続化）のテスト

importlib.reload でモジュールを読み直すことで、サーバーを再起動した
状況を再現する。メモリ内保存なら、ここでデータが消えてしまう。
"""

import importlib

import create_user
import database


def test_data_survives_reload():
    """モジュールを読み直しても、ユーザーと記録が残っている --- (※1)"""
    user = create_user.add_user("erin", "erin-password")
    assert user["username"] == "erin"
    # 同じユーザー名は、UNIQUE制約により登録できない
    assert create_user.add_user("erin", "other-password") is None

    day = "2026-10-29"
    added = database.add_record(user["id"], day, "ラーメン", 600)
    assert added == {
        "id": added["id"],
        "date": day,
        "food": "ラーメン",
        "calories": 600,
    }

    # 再起動を再現する（main.py が起動時に行う init_db も呼ぶ）
    importlib.reload(database)
    database.init_db()

    found = database.find_user_by_name("erin")
    assert found["id"] == user["id"]
    assert found["hashed_password"] == user["hashed_password"]
    assert found["hashed_password"] != "erin-password"
    assert database.find_user_by_id(user["id"])["username"] == "erin"
    assert database.list_records(user["id"], day) == [added]

    # 別の日付の記録としては取得できない
    assert database.list_records(user["id"], "2026-10-30") == []


def test_login_again_after_reload(client, make_user):
    """再起動のあとでも、登録したユーザーでログインし直せる --- (※2)"""
    make_user("frank", "frank-password")

    importlib.reload(database)
    database.init_db()

    ok = client.post(
        "/api/auth/login",
        json={"username": "frank", "password": "frank-password"},
    )
    assert ok.status_code == 200
    assert ok.json()["username"] == "frank"
