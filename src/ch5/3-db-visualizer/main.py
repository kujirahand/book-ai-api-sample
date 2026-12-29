"""pywebviewで作るDB可視化ツール"""
from contextlib import closing
from pathlib import Path

import webview

import ai_client
import db

# 画面になるHTMLファイルのパス --- (※1)
HTML_PATH = Path(__file__).resolve().parent / "static" / "index.html"


class Api:
    """JavaScriptから呼び出せるメソッドをまとめたクラス""" # --- (※2)

    def __init__(self):
        # 選択中のデータベースのパスと、AIに渡すスキーマ文字列
        # メソッドは別々のスレッドで動くため、DB接続は保持しない
        self.db_path = None
        self.schema = ""

    def open_db_path(self, path):
        """指定したデータベースを読み取り専用で開く""" # --- (※3)
        try:
            # 接続は使い終わったらすぐに閉じる
            with closing(db.open_readonly(path)) as conn:
                tables = db.get_schema(conn)
                schema = db.schema_text(conn)
            # 正しく読み取れたときだけ、選択中のデータベースを切り替える
            # Pathのままだと画面側にファイル操作まで公開されるので文字列にする
            self.db_path = str(path)
            self.schema = schema
            return {"ok": True, "name": Path(path).name, "tables": tables}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def open_db(self):
        """ファイル選択ダイアログを開いてデータベースを開く""" # --- (※4)
        window = webview.windows[0]
        result = window.create_file_dialog(
            webview.FileDialog.OPEN,
            file_types=("SQLiteデータベース (*.db)",),
        )
        # キャンセルされたときは結果が空になる
        if not result:
            return {"ok": False, "error": "ファイルが選択されませんでした"}
        return self.open_db_path(result[0])

    def ask(self, question):
        """質問をSQLに変換して実行し、グラフと要約を返す""" # --- (※5)
        if self.db_path is None:
            return {"ok": False, "error": "DBが開かれていません"}
        try:
            # 質問からSQLを作り、安全を確認してから実行する
            sql = ai_client.generate_sql(question, self.schema)
            with closing(db.open_readonly(self.db_path)) as conn:
                result = db.run_query(conn, sql)
            columns, rows = result["columns"], result["rows"]
            # 結果に合うグラフと、AIによる要約を得る
            chart = ai_client.choose_chart(question, columns, rows)
            summary = ai_client.summarize_result(question, columns, rows)
            return {
                "ok": True,
                "sql": sql,
                "columns": columns,
                "rows": rows,
                "chart": chart,
                "summary": summary,
            }
        except Exception as e:
            return {"ok": False, "error": str(e)}


def main():
    """ウィンドウを作成してアプリを起動する""" # --- (※6)
    webview.create_window(
        "DB可視化ツール",
        url=str(HTML_PATH),
        js_api=Api(),
        width=1000,
        height=720,
    )
    webview.start()


if __name__ == "__main__":
    main()
