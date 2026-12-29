"""カロリーの推定と記録のテスト（推定したら、その場で記録される）"""

DAY = "2026-10-29"
OTHER_DAY = "2026-10-30"


def estimate(client, date, food):
    """推定と記録のAPIを呼ぶ"""
    return client.post("/api/estimate", json={"food": food, "date": date})


def test_estimate_requires_auth(client):
    """推定のAPIは未ログインでは使えない --- (※1)"""
    assert estimate(client, DAY, "ラーメン").status_code == 401


def test_estimate_records_immediately(login_client, fake_calories):
    """推定すると即座に記録され、応答の一覧と合計に入る --- (※2)"""
    alice = login_client
    assert fake_calories == 500

    first = estimate(alice, DAY, "ラーメン")
    assert first.status_code == 200
    data = first.json()
    assert data["date"] == DAY
    assert [r["food"] for r in data["records"]] == ["ラーメン"]
    assert data["records"][0]["calories"] == fake_calories
    assert data["total_calories"] == 500

    # 同じ日にもう一度推定すると、2件になって合計が増える
    second = estimate(alice, DAY, "サラダ").json()
    assert [r["food"] for r in second["records"]] == ["ラーメン", "サラダ"]
    assert second["total_calories"] == 1000


def test_other_day_is_not_mixed(login_client):
    """別の日付の記録は、一覧にも合計にも混ざらない --- (※3)"""
    alice = login_client
    estimate(alice, DAY, "ラーメン")
    estimate(alice, DAY, "サラダ")

    other = estimate(alice, OTHER_DAY, "カレー").json()
    assert other["date"] == OTHER_DAY
    assert [r["food"] for r in other["records"]] == ["カレー"]
    assert other["total_calories"] == 500


def test_records_isolated_between_users(
    login_client, new_client, make_user, login
):
    """ユーザー間で記録が分離される --- (※4)"""
    alice = login_client
    estimate(alice, DAY, "ラーメン")

    dave = new_client()
    make_user("dave")
    assert login(dave, "dave").status_code == 303
    data = estimate(dave, DAY, "うどん").json()

    # daveの一覧には、aliceのラーメンは出てこない
    assert [r["food"] for r in data["records"]] == ["うどん"]
    assert data["total_calories"] == 500
    # aliceの一覧にも、daveのうどんは出てこない
    again = estimate(alice, DAY, "サラダ").json()
    assert [r["food"] for r in again["records"]] == ["ラーメン", "サラダ"]
    assert again["total_calories"] == 1000


def test_list_requires_auth(client):
    """一覧取得のAPIは未ログインでは使えない --- (※5)"""
    assert client.get("/api/records").status_code == 401


def test_list_returns_the_day(login_client):
    """記録したあと、一覧取得で指定した日だけが返る --- (※6)"""
    alice = login_client
    estimate(alice, DAY, "ラーメン")
    estimate(alice, DAY, "サラダ")
    estimate(alice, OTHER_DAY, "カレー")
    day =alice.get("/api/records", params={"date": DAY}).json()
    assert [r["food"] for r in day["records"]] == ["ラーメン", "サラダ"]
    assert day["total_calories"] == 1000
    other = alice.get("/api/records", params={"date": OTHER_DAY}).json()
    assert [r["food"] for r in other["records"]] == ["カレー"]
    # 日付を省略しても取得できる（今日の日付になる）
    assert alice.get("/api/records").status_code == 200


def test_list_isolated_between_users(
    login_client, new_client, make_user, login
):
    """他のユーザーの記録は一覧に出ない --- (※7)"""
    estimate(login_client, DAY, "ラーメン")
    dave = new_client()
    make_user("dave")
    assert login(dave, "dave").status_code == 303
    data = dave.get("/api/records", params={"date": DAY}).json()
    assert data["records"] == []
    assert data["total_calories"] == 0
