from fastapi.testclient import TestClient
from main import app

# テスト用のクライアントを生成する --- (※1)
client = TestClient(app)


def test_read_root():
    """トップページでチャット画面のHTMLが返ることを確認する""" # --- (※2)
    response = client.get("/")
    assert response.status_code == 200
    assert "AIチャットアシスタント" in response.text
    assert client.get("/static/chat.js").status_code == 200


def test_validation_error():
    """不正なリクエストで422が返ることを確認する""" # --- (※3)
    res_empty = client.post("/api/chat", json={"messages": []})
    assert res_empty.status_code == 422
    # 定義外の役割と、AIへの指示に使うsystemは受け付けない
    for role in ("invalid", "system"):
        res_role = client.post(
            "/api/chat",
            json={"messages": [{"role": role, "content": "テスト"}]},
        )
        assert res_role.status_code == 422
    res_model = client.post(
        "/api/chat",
        json={
            "messages": [{"role": "user", "content": "テスト"}],
            "model": "unauthorized-expensive-model",
        },
    )
    assert res_model.status_code == 422
