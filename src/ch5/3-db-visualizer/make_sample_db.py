"""学習用のサンプルデータベースを作るスクリプト

実行すると、同じフォルダにsales.dbを作る(既にあれば作り直す)
"""
import sqlite3
from pathlib import Path

# 学習用のサンプルデータなので、数値は固定で決め打ちにする --- (※1)
PRODUCTS = [
    (1, "コーヒー豆", 1200),
    (2, "紅茶", 800),
    (3, "焼き菓子", 500),
]

# 商品ごとの月別の売上個数(1月〜6月)
QUANTITIES = {
    "コーヒー豆": [30, 32, 35, 40, 45, 50],
    "紅茶": [25, 24, 28, 26, 22, 20],
    "焼き菓子": [40, 38, 45, 50, 55, 60],
}


def main():
    """sales.dbを作り直してサンプルデータを入れる""" # --- (※2)
    db_path = Path(__file__).resolve().parent / "sales.db"
    # 既にあるときは削除して、作り直す
    db_path.unlink(missing_ok=True)
    conn = sqlite3.connect(db_path)

    # 商品テーブルを作る --- (※3)
    conn.execute(
        "CREATE TABLE products ("
        "id INTEGER PRIMARY KEY, name TEXT, price INTEGER)"
    )
    conn.executemany("INSERT INTO products VALUES (?, ?, ?)", PRODUCTS)

    # 売上テーブルを作る --- (※4)
    conn.execute(
        "CREATE TABLE sales ("
        "month TEXT, product TEXT, amount INTEGER, quantity INTEGER)"
    )
    price_of = {name: price for _, name, price in PRODUCTS}
    for product, quantities in QUANTITIES.items():
        for i, quantity in enumerate(quantities):
            month = f"2026-{i + 1:02d}"
            amount = price_of[product] * quantity
            conn.execute(
                "INSERT INTO sales VALUES (?, ?, ?, ?)",
                (month, product, amount, quantity),
            )

    conn.commit()
    conn.close()
    print(f"作成しました: {db_path}")


if __name__ == "__main__":
    main()
