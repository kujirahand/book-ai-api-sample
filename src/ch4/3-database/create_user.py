import getpass
import sys

import database
from security import get_password_hash

# 使い方: uv run python create_user.py ユーザー名 --- (※1)


def add_user(username: str, password: str) -> dict | None:
    """ユーザーをデータベースに追加する"""  # --- (※2)
    # テーブルがなければ作ってからハッシュ化したパスワードを保存する
    # ユーザー名が重複していれば None が返る --- (※3)
    database.init_db()
    return database.create_user(username, get_password_hash(password))


def main() -> None:
    """コマンドライン引数のユーザー名を登録する"""  # --- (※4)
    username = sys.argv[1]
    # getpass は、入力した文字を画面に表示しない
    password = getpass.getpass("パスワード: ")
    try:
        user = add_user(username, password)
    except ValueError as e:
        # パスワードが長すぎるときは理由を表示して終える
        print(e)
        return
    if user is None:
        print("このユーザー名は既に使われています")
    else:
        print(f"ユーザー {username} を登録しました")


if __name__ == "__main__":
    main()
