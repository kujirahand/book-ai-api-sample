from fastapi.testclient import TestClient
from main import app

# テスト用のクライアントを生成する --- (※1)
client = TestClient(app)


def test_read_root():
    """トップページでチャット画面のHTMLが返ることを確認する""" # --- (※2)
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")
    assert "AIチャットアシスタント" in response.text
    # 静的CSSファイルとJSファイルが配信されていることも確認する
    css_res = client.get("/static/style.css")
    assert css_res.status_code == 200
    js_res = client.get("/static/chat.js")
    assert js_res.status_code == 200


def test_chat_stream():
    """チャットAPIがストリーミングで応答を返すことを確認する""" # --- (※3)
    response = client.post(
        "/api/chat/stream",
        json={
            "messages": [
                {"role": "user", "content": "こんにちは"}
            ]
        },
    )
    assert response.status_code == 200
    assert "text/event-stream" in response.headers.get("content-type", "")
    # ストリーミング結果にSSE形式のデータが含まれているか検証する
    text = response.text
    assert "data:" in text
    assert "[DONE]" in text


def test_chat_history():
    """会話履歴を渡して正常に応答が返ることを確認する""" # --- (※4)
    messages = [
        {"role": "user", "content": "私の好きな食べ物はカレーです"},
        {"role": "assistant", "content": "カレーですね！覚えました"},
        {"role": "user", "content": "私の好きな食べ物は何でしたっけ？"},
    ]
    response = client.post(
        "/api/chat/stream",
        json={"messages": messages},
    )
    assert response.status_code == 200
    assert "text/event-stream" in response.headers.get("content-type", "")
    assert "data:" in response.text
    assert "[DONE]" in response.text


def test_validation_error():
    """バリデーションエラー時に422が返ることを確認する""" # --- (※5)
    # メッセージが空配列の場合
    res_empty = client.post(
        "/api/chat/stream",
        json={"messages": []},
    )
    assert res_empty.status_code == 422

    # 許可していないroleが指定された場合（AIへの指示に使うsystemを含む）
    for role in ("invalid", "system"):
        res_role = client.post(
            "/api/chat/stream",
            json={"messages": [{"role": role, "content": "テスト"}]},
        )
        assert res_role.status_code == 422

    # 許可されていないモデルが指定された場合
    res_model = client.post(
        "/api/chat/stream",
        json={
            "messages": [{"role": "user", "content": "テスト"}],
            "model": "unauthorized-expensive-model",
        },
    )
    assert res_model.status_code == 422

    # メッセージ件数が上限（50件）を超える場合
    too_many = [{"role": "user", "content": "a"}] * 51
    res_len = client.post(
        "/api/chat/stream",
        json={"messages": too_many},
    )
    assert res_len.status_code == 422
