from fastapi.testclient import TestClient
from main import app

# テスト用のクライアントを生成する --- (※1)
client = TestClient(app)


def test_read_root():
    """ルートパスで稼働状態メッセージが返ることを確認する""" # --- (※2)
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ask_ai():
    """質問APIが正常に応答することを確認する""" # --- (※3)
    response = client.post(
        "/api/ask",
        json={"prompt": "こんにちは"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["answer"]) > 0


def test_validation_error():
    """空のプロンプトで422エラーになることを確認する""" # --- (※4)
    response = client.post(
        "/api/ask",
        json={"prompt": ""},
    )
    assert response.status_code == 422
