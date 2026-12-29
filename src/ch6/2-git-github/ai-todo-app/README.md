# ToDoアプリ

6章2節「AI開発に必須のGit/GitHubとは？」で、AIエージェントと作るToDoアプリです。FastAPIとSQLiteを使います。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [main.py](main.py) | タスクの追加、一覧表示、完了の切り替え、削除を行うAPIと、画面のエンドポイント |
| [static/index.html](static/index.html) | ToDoアプリの画面（デザインと画面側の処理を含む） |
| [.gitignore](.gitignore) | Gitの管理から外すファイルの指定 |
| [.python-version](.python-version) | 使用するPythonのバージョンの指定 |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |
| [uv.lock](uv.lock) | ライブラリのバージョンを固定するファイル（uvが自動で作成） |

## 実行方法

APIキーは不要です。このフォルダで次のコマンドを実行します。

```bash
uv run uvicorn main:app --reload
```

起動したら、ブラウザで「http://127.0.0.1:8000/」を開きます。タスクを保存するデータベース「todo.db」は、起動時に自動で作られます。
