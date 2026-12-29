"""pywebviewで作るAIデスクトップアシスタント"""
from pathlib import Path

import webview

import ai_client

# 画面になるHTMLファイルのパス --- (※1)
HTML_PATH = Path(__file__).resolve().parent / "static" / "index.html"


class Api:
    """JavaScriptから呼び出せるメソッドをまとめたクラス""" # --- (※2)

    def ask(self, question):
        """質問をAIに送って結果をdictで返す""" # --- (※3)
        if not question or not question.strip():
            return {"ok": False, "error": "質問が入力されていません"}
        try:
            answer = ai_client.ask_ai(question)
            return {"ok": True, "answer": answer}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def summarize_path(self, path):
        """指定したテキストファイルを要約する""" # --- (※4)
        try:
            file = Path(path)
            # 文字化けしても止まらないように読み込む
            text = file.read_text(encoding="utf-8", errors="replace")
            answer = ai_client.summarize_text(text)
            return {"ok": True, "answer": answer, "name": file.name}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def summarize_file(self):
        """ファイル選択ダイアログを開いて要約する""" # --- (※5)
        window = webview.windows[0]
        result = window.create_file_dialog(
            webview.FileDialog.OPEN,
            file_types=("テキストファイル (*.txt;*.md)",),
        )
        # キャンセルされたときは結果が空になる
        if not result:
            return {"ok": False, "error": "ファイルが選択されませんでした"}
        return self.summarize_path(result[0])


def main():
    """ウィンドウを作成してアプリを起動する""" # --- (※6)
    webview.create_window(
        "AIデスクトップアシスタント",
        url=str(HTML_PATH),
        js_api=Api(),
        width=900,
        height=640,
    )
    webview.start()


if __name__ == "__main__":
    main()
