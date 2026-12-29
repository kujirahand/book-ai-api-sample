# SQLiteで進捗を管理するバッチ処理

コラム「大量データを効率よく処理しよう - SQLite / DB」のサンプルプログラムです。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [batch_sqlite.py](batch_sqlite.py) | 問い合わせ文をAIで分類し、進捗と結果をSQLiteに記録するプログラム。途中で止まっても、再実行すると未処理とエラーの分だけを処理する |

## 実行方法

環境変数「OPENROUTER_API_KEY」にOpenRouterのAPIキーを設定してから、このフォルダで次のコマンドを実行します。

```bash
uv run --with llm-ai-api python batch_sqlite.py
```

実行すると、同じフォルダに進捗を記録するデータベース「batch_tasks.db」が作られます。最初からやり直したいときは、このファイルを削除してください。
