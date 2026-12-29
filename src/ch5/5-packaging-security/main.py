"""APIキーを安全に扱うAIチャットアプリ"""
from pathlib import Path

import webview

import ai_client
import settings

# 画面になるHTMLファイルのパス --- (※1)
HTML_PATH = Path(__file__).resolve().parent / "static" / "index.html"


class Api:
    """JavaScriptから呼び出せるメソッドをまとめたクラス""" # --- (※2)

    def get_key_status(self):
        """キーの保存状態を返す(キー本体は返さない)""" # --- (※3)
        key = settings.load_api_key()
        if key:
            return {"saved": True, "masked": settings.mask_key(key)}
        return {"saved": False, "masked": ""}

    def save_key(self, api_key):
        """入力されたキーを保存して状態を返す""" # --- (※4)
        try:
            settings.save_api_key(api_key)
        except ValueError as e:
            return {"saved": False, "masked": "", "error": str(e)}
        return self.get_key_status()

    def delete_key(self):
        """保存済みのキーを削除して状態を返す""" # --- (※5)
        settings.delete_api_key()
        return self.get_key_status()

    def ask(self, question):
        """保存済みのキーを使ってAIに質問する""" # --- (※6)
        key = settings.load_api_key()
        if not key:
            return {"ok": False, "error": "先にAPIキーを設定してください"}
        try:
            answer = ai_client.ask_ai(question, key)
            return {"ok": True, "answer": answer}
        except Exception as e:
            return {"ok": False, "error": str(e)}


def main():
    """ウィンドウを作成してアプリを起動する""" # --- (※7)
    webview.create_window(
        "AIチャット（キー設定つき）",
        url=str(HTML_PATH),
        js_api=Api(),
        width=900,
        height=640,
    )
    webview.start()


if __name__ == "__main__":
    main()
