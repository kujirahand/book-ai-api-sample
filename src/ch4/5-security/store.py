import json
from pathlib import Path
from threading import Lock

from security import get_password_hash

# ユーザー情報と食事記録の保存先 --- (※1)
USERS_FILE = Path(__file__).parent / "users.json"
RECORDS_FILE = Path(__file__).parent / "records.json"
users_lock = Lock()
records_lock = Lock()


def save_json(path: Path, data: list | dict) -> None:
    """一時ファイルへの書き込みが完了してから保存先を置き換える"""
    temporary = path.with_suffix(".json.tmp")
    text = json.dumps(data, ensure_ascii=False, indent=2)
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def load_users() -> list[dict]:
    """users.json からユーザー一覧を読む（無ければ空）"""  # --- (※2)
    if not USERS_FILE.exists():
        return []
    return json.loads(USERS_FILE.read_text(encoding="utf-8"))


def find_user_by_name(username: str) -> dict | None:
    """ユーザー名からユーザーを探す（ログイン時に使う）"""
    for user in load_users():
        if user["username"] == username:
            return user
    return None


def find_user_by_id(user_id: int) -> dict | None:
    """ユーザーIDからユーザーを探す（ログイン中の特定に使う）"""
    for user in load_users():
        if user["id"] == user_id:
            return user
    return None


def load_records() -> dict[str, list[dict]]:
    """records.json からユーザーごとの食事記録を読む"""  # --- (※3)
    if not RECORDS_FILE.exists():
        return {}
    return json.loads(RECORDS_FILE.read_text(encoding="utf-8"))


def add_record(user_id: int, date: str, food: str, calories: int) -> dict:
    """食事の記録をJSONファイルに追加する"""  # --- (※4)
    with records_lock:
        records = load_records()
        ids = (item["id"] for items in records.values() for item in items)
        record = {
            "id": max(ids, default=0) + 1,
            "date": date,
            "food": food,
            "calories": calories,
        }
        records.setdefault(str(user_id), []).append(record)
        save_json(RECORDS_FILE, records)
    return record


def list_records(user_id: int, date: str) -> list[dict]:
    """そのユーザーの指定した日の記録を追加順のリストで返す"""
    records = load_records().get(str(user_id), [])
    return [record for record in records if record["date"] == date]


def add_user(username: str, password: str) -> dict | None:
    """ユーザーを users.json に追加する（重複時は None）"""  # --- (※5)
    with users_lock:
        users = load_users()
        # ユーザー名が重複していれば None を返す
        if any(u["username"] == username for u in users):
            return None
        # IDは、既にあるIDの最大値の次の番号にする
        user = {
            "id": max((u["id"] for u in users), default=0) + 1,
            "username": username,
            "hashed_password": get_password_hash(password),
        }
        users.append(user)
        save_json(USERS_FILE, users)
    return user
