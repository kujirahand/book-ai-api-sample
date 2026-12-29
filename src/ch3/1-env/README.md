# 料理のカロリーを推定するWebアプリ

3章1節「AI Webアプリの開発環境を準備しよう」のサンプルプログラムです。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [main.py](main.py) | 画面のHTMLを返す処理と、料理のカロリーをAIで推定するAPIをまとめたFastAPIのプログラム |
| [index.html](index.html) | 料理名を入力してAPIを呼び出し、結果を表示する画面 |
| [.gitignore](.gitignore) | Gitの管理から外すファイルの指定 |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |
| [uv.lock](uv.lock) | ライブラリのバージョンを固定するファイル（uvが自動で作成） |

## 実行方法

環境変数「OPENROUTER_API_KEY」にOpenRouterのAPIキーを設定してから、このフォルダで次のコマンドを実行します。

```bash
uv run uvicorn main:app --reload
```

起動したら、ブラウザで「http://127.0.0.1:8000/」を開きます。
