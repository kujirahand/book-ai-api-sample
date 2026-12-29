"""pywebviewで作るアクセスログ解析ツール"""
from pathlib import Path

import webview

import ai_client
import log_parser

# 画面になるHTMLファイルのパス --- (※1)
HTML_PATH = Path(__file__).resolve().parent / "static" / "index.html"


class Api:
    """JavaScriptから呼び出せるメソッドをまとめたクラス""" # --- (※2)

    def __init__(self):
        # 最後に解析した結果を保持する
        self.analysis = None

    def load_log_path(self, path):
        """指定したログファイルを読み込んで集計する""" # --- (※3)
        try:
            file = Path(path)
            # 文字化けしても止まらないように読み込む
            text = file.read_text(encoding="utf-8", errors="replace")
            self.analysis = log_parser.analyze_log(text.splitlines())
            return {"ok": True, "name": file.name, "analysis": self.analysis}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def load_log(self):
        """ファイル選択ダイアログを開いてログを読み込む""" # --- (※4)
        window = webview.windows[0]
        result = window.create_file_dialog(
            webview.FileDialog.OPEN,
            file_types=("ログファイル (*.log;*.txt)",),
        )
        # キャンセルされたときは結果が空になる
        if not result:
            return {"ok": False, "error": "ファイルが選択されませんでした"}
        return self.load_log_path(result[0])

    def diagnose(self):
        """集計結果をAIに診断してもらう""" # --- (※5)
        if self.analysis is None:
            return {"ok": False, "error": "ログが読み込まれていません"}
        try:
            report = ai_client.diagnose(self.analysis)
            return {"ok": True, "report": report}
        except Exception as e:
            return {"ok": False, "error": str(e)}


def main():
    """ウィンドウを作成してアプリを起動する""" # --- (※6)
    webview.create_window(
        "アクセスログ解析",
        url=str(HTML_PATH),
        js_api=Api(),
        width=1000,
        height=720,
    )
    webview.start()


if __name__ == "__main__":
    main()
