"""カロリーの推定と記録のテスト（推定したら、その場で記録される）"""

DAY = "2026-10-29"
OTHER_DAY = "2026-10-30"


def estimate(client, headers, date, food):
    """推定と記録のAPIを呼ぶ"""
    body = {"food": food, "date": date}
    return client.post("/api/estimate", json=body, headers=headers)


def test_estimate_requires_auth(client):
    """推定のAPIは未ログインや不正トークンでは使えない --- (※1)"""
    assert estimate(client, None, DAY, "ラーメン").status_code == 401
    bad = {"Authorization": "Bearer invalid-token"}
    assert estimate(client, bad, DAY, "ラーメン").status_code == 401


def test_estimate_records_immediately(client, user_headers, fake_calories):
    """推定すると即座に記録され、応答の一覧と合計に入る --- (※2)"""
    headers = user_headers("carol")
    assert fake_calories == 500

    first = estimate(client, headers, DAY, "ラーメン")
    assert first.status_code == 200
    data = first.json()
    assert data["date"] == DAY
    assert [r["food"] for r in data["records"]] == ["ラーメン"]
    assert data["records"][0]["calories"] == fake_calories
    assert data["total_calories"] == 500

    # 同じ日にもう一度推定すると、2件になって合計が増える
    second = estimate(client, headers, DAY, "サラダ").json()
    assert [r["food"] for r in second["records"]] == ["ラーメン", "サラダ"]
    assert second["total_calories"] == 1000


def test_other_day_is_not_mixed(client, user_headers):
    """別の日付の記録は、一覧にも合計にも混ざらない --- (※3)"""
    headers = user_headers("gina")
    estimate(client, headers, DAY, "ラーメン")
    estimate(client, headers, DAY, "サラダ")

    other = estimate(client, headers, OTHER_DAY, "カレー").json()
    assert other["date"] == OTHER_DAY
    assert [r["food"] for r in other["records"]] == ["カレー"]
    assert other["total_calories"] == 500


def test_records_isolated_between_users(client, user_headers):
    """ユーザー間で記録が分離される --- (※4)"""
    headers_a = user_headers("jack")
    headers_b = user_headers("kate")
    estimate(client, headers_a, DAY, "ラーメン")
    data_b = estimate(client, headers_b, DAY, "うどん").json()

    # kateの一覧には、jackのラーメンは出てこない
    assert [r["food"] for r in data_b["records"]] == ["うどん"]
    assert data_b["total_calories"] == 500
    # jackの一覧にも、kateのうどんは出てこない
    data_a = estimate(client, headers_a, DAY, "サラダ").json()
    assert [r["food"] for r in data_a["records"]] == ["ラーメン", "サラダ"]
    assert data_a["total_calories"] == 1000


def test_list_requires_auth(client):
    """一覧取得のAPIは未ログインや不正トークンでは使えない --- (※5)"""
    assert client.get("/api/records").status_code == 401
    bad = {"Authorization": "Bearer invalid-token"}
    assert client.get("/api/records", headers=bad).status_code == 401


def test_list_returns_the_day(client, user_headers):
    """記録したあと、一覧取得で指定した日だけが返る --- (※6)"""
    headers = user_headers("lena")
    estimate(client, headers, DAY, "ラーメン")
    estimate(client, headers, DAY, "サラダ")
    estimate(client, headers, OTHER_DAY, "カレー")

    params = {"date": DAY}
    day = client.get("/api/records", params=params, headers=headers).json()
    assert [r["food"] for r in day["records"]] == ["ラーメン", "サラダ"]
    assert day["total_calories"] == 1000
    params = {"date": OTHER_DAY}
    other = client.get("/api/records", params=params, headers=headers).json()
    assert [r["food"] for r in other["records"]] == ["カレー"]
    # 日付を省略しても取得できる（今日の日付になる）
    assert client.get("/api/records", headers=headers).status_code == 200


def test_list_isolated_between_users(client, user_headers):
    """他のユーザーの記録は一覧に出ない --- (※7)"""
    estimate(client, user_headers("mike"), DAY, "ラーメン")
    headers = user_headers("nina")
    params = {"date": DAY}
    data = client.get("/api/records", params=params, headers=headers).json()
    assert data["records"] == []
    assert data["total_calories"] == 0
