"""学習用のダミーのアクセスログを作るスクリプト

実行すると、同じフォルダにsample_access.logを作る(120行)
行番号から機械的に内容を決めるので、実行するたびに同じログができる
"""
from pathlib import Path

# 通常のユーザーのIPアドレス --- (※1)
USERS = [
    "192.168.1.10", "192.168.1.21", "10.0.0.5",
    "172.16.4.8", "198.51.100.23",
]
# 脆弱性スキャンを行う怪しいIPアドレス
SCANNER = "203.0.113.99"

# 通常のページ、画像やCSS、存在しないページ --- (※2)
PAGES = [
    "/", "/products/1", "/products/2", "/products/3",
    "/blog/hello", "/blog/ai-tips", "/about",
]
ASSETS = [
    "/static/style.css", "/static/logo.png",
    "/static/app.js", "/images/hero.jpg",
]
NOT_FOUND = [
    "/old-page.html", "/products/999", "/blog/missing",
    "/favicon.ico", "/contact",
]
# 脆弱性スキャンで狙われるパスと、返されるステータス
SCAN = [
    ("/.env", 404), ("/wp-admin/", 403), ("/wp-login.php", 404),
    ("/phpmyadmin/", 404), ("/.git/config", 404),
]


def make_line(i: int) -> str:
    """行番号iから、Combined形式のログ1行を作る""" # --- (※3)
    cycle, r = divmod(i, 15)
    # 6分ごとにアクセスがあり、8時台から19時台まで続く
    hour, minute, second = 8 + i // 10, (i % 10) * 6, (i * 13) % 60
    time = f"18/Nov/2026:{hour:02d}:{minute:02d}:{second:02d} +0900"
    ip, agent, method = USERS[i % 5], "Mozilla/5.0", "GET"

    # 15行ごとの何番目かで、アクセスの種類を決める --- (※4)
    if r in (7, 8):
        path, status, size = ASSETS[i % 4], 200, 5000 + (i * 91) % 20000
    elif r == 9:
        path, status, size = NOT_FOUND[cycle % 5], 404, 512
    elif r == 10:
        # 注文APIは、1回おきにサーバーエラーになる
        method, path = "POST", "/api/order"
        status = 500 if cycle % 2 == 0 else 200
        size = 128 if status == 500 else 340
    elif r >= 11 and cycle >= 4:
        # 後半は、特定のIPが脆弱性スキャンを繰り返す
        ip, agent = SCANNER, "curl/8.4.0"
        path, status = SCAN[(i + cycle) % 5]
        size = 199 if status == 403 else 512
    else:
        path, status, size = PAGES[i % 7], 200, 2000 + (i * 37) % 3000

    request = f"{method} {path} HTTP/1.1"
    return f'{ip} - - [{time}] "{request}" {status} {size} "-" "{agent}"'


def main():
    """sample_access.logを作り直す""" # --- (※5)
    log_path = Path(__file__).resolve().parent / "sample_access.log"
    lines = [make_line(i) for i in range(120)]
    log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"作成しました: {log_path}({len(lines)}行)")


if __name__ == "__main__":
    main()
