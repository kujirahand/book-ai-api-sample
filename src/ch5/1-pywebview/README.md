# 質問と要約ができるAIデスクトップアシスタント

5章1節「AI搭載デスクトップアプリを作ろう - pywebview入門」のサンプルプログラムです。質問に答えるほか、テキストファイル（.txt、.md）を選んで要約できます。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [main.py](main.py) | ウィンドウを表示し、画面とPythonの処理をつなぐアプリの本体 |
| [pywebview_hello.py](pywebview_hello.py) | 最小限のウィンドウを表示する、最初に試すプログラム |
| [ai_client.py](ai_client.py) | 質問への回答と文章の要約をAIに依頼する処理 |
| [static/index.html](static/index.html) | 画面の骨組み |
| [static/main.js](static/main.js) | ボタンの操作を受け取り、Pythonの処理を呼び出す画面側の処理 |
| [static/style.css](static/style.css) | 画面のデザイン |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |

## 実行方法

環境変数「OPENROUTER_API_KEY」にOpenRouterのAPIキーを設定してから、このフォルダで次のコマンドを実行します。

```bash
uv run python main.py
```
