"""pywebviewで作る自分専用のテキストエディタ"""
from pathlib import Path

import webview
from llm_ai_api import llm

import editor_core

# 画面になるHTMLファイルのパス --- (※1)
HTML_PATH = Path(__file__).resolve().parent / "web" / "index.html"
# 開くダイアログで選べるファイルの種類
FILE_TYPES = (
    "テキストファイル (*.txt;*.md;*.py)",
    "すべてのファイル (*.*)",
)
# AIリライトに使うAIモデル
MODEL_NAME = "openrouter:openai/gpt-6-luna"
# 未保存のまま閉じようとしたときに表示する文章
LOCALIZATION = {
    "global.quitConfirmation":
        "未保存の変更があります。破棄して閉じますか？",
    "global.quit": "閉じる",
    "global.cancel": "キャンセル",
}


class EditorApi:
    """JavaScriptから呼び出せるメソッドをまとめたクラス""" # --- (※2)

    def open_file(self):
        """ダイアログでファイルを選んで内容を返す""" # --- (※3)
        window = webview.windows[0]
        result = window.create_file_dialog(
            webview.FileDialog.OPEN, file_types=FILE_TYPES
        )
        # キャンセルされたときは結果が空になる
        if not result:
            return {"ok": False, "error": "キャンセルしました"}
        return self.read_file(result[0])

    def read_file(self, path):
        """指定されたパスのファイルを読み込んで返す""" # --- (※4)
        try:
            text = editor_core.load_text(path)
        except UnicodeDecodeError:
            return {"ok": False, "error": "UTF-8のファイルではありません"}
        except OSError as e:
            return {"ok": False, "error": str(e)}
        return {
            "ok": True, "path": path,
            "name": Path(path).name, "text": text,
        }

    def open_folder(self):
        """ダイアログでフォルダを選んでパスと名前を返す""" # --- (※5)
        window = webview.windows[0]
        result = window.create_file_dialog(webview.FileDialog.FOLDER)
        if not result:
            return {"ok": False, "error": "キャンセルしました"}
        path = result[0]
        return {"ok": True, "path": path, "name": Path(path).name}

    def list_folder(self, path):
        """ファイルビューに表示するフォルダの中身を返す""" # --- (※6)
        try:
            return {"ok": True, "items": editor_core.list_folder(path)}
        except OSError as e:
            return {"ok": False, "error": str(e)}

    def save_file(self, path, text):
        """ファイルに保存してパスを返す""" # --- (※7)
        # まだ一度も保存していなければ保存先を尋ねる
        if not path:
            path = self.ask_save_path()
            if not path:
                return {"ok": False, "error": "キャンセルしました"}
        try:
            editor_core.save_text(path, text)
        except OSError as e:
            return {"ok": False, "error": str(e)}
        return {"ok": True, "path": path, "name": Path(path).name}

    def ask_save_path(self):
        """保存ダイアログを開いて保存先のパスを返す""" # --- (※8)
        window = webview.windows[0]
        result = window.create_file_dialog(
            webview.FileDialog.SAVE, save_filename="untitled.txt"
        )
        # 環境によって文字列かタプルで返るため文字列にそろえる
        if isinstance(result, (tuple, list)):
            result = result[0] if result else None
        return result

    def set_unsaved(self, flag):
        """未保存の変更があれば閉じる前に確認させる""" # --- (※9)
        webview.windows[0].confirm_close = flag

    def find(self, text, keyword, js_start):
        """検索して見つかった範囲を画面用の位置で返す""" # --- (※10)
        start = editor_core.from_js_index(text, js_start)
        pos = editor_core.find_text(text, keyword, start)
        if pos == -1:
            return {"found": False}
        line, col = editor_core.line_col(text, pos)
        end = pos + len(keyword)
        return {
            "found": True,
            "start": editor_core.to_js_index(text, pos),
            "end": editor_core.to_js_index(text, end),
            "line": line,
            "col": col,
        }

    def rewrite(self, text, js_start, js_end, style):
        """選択範囲をAIで書き直して置き換える範囲と一緒に返す""" # --- (※11)
        # 画面の位置をPythonの位置に変換する --- (※12)
        start = editor_core.from_js_index(text, js_start)
        end = editor_core.from_js_index(text, js_end)
        # 何も選択していなければ全文を対象にする
        if start == end:
            start, end = 0, len(text)
        try:
            # APIキーは環境変数OPENROUTER_API_KEYから自動で読まれる --- (※13)
            with llm(MODEL_NAME) as m:
                new_part = editor_core.rewrite_text(
                    m, text[start:end], style)
        except ValueError as e:
            return {"ok": False, "error": str(e)}
        except Exception as e:
            # 詳しい原因はターミナルにだけ表示する
            print(f"AI呼び出しエラー: {e}")
            return {"ok": False, "error": "AIの呼び出しに失敗しました"}
        # 置き換える範囲をJavaScriptの位置に戻して返す --- (※14)
        return {
            "ok": True,
            "text": new_part,
            "start": editor_core.to_js_index(text, start),
            "end": editor_core.to_js_index(text, end),
        }


def main():
    """ウィンドウを作成してエディタを起動する""" # --- (※15)
    webview.create_window(
        "マイエディタ",
        url=str(HTML_PATH),
        js_api=EditorApi(),
        width=1080,
        height=720,
        min_size=(760, 480),
        localization=LOCALIZATION,
    )
    webview.start()


if __name__ == "__main__":
    main()
