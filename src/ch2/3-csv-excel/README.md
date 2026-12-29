# 問い合わせを分類してExcelに保存するプログラム

2章3節「CSVやExcelのデータをAIで処理しよう」のサンプルプログラムです。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [classify_csv.py](classify_csv.py) | CSVの問い合わせを1件ずつAIに渡してカテゴリと緊急度を判定し、結果をExcelに保存するプログラム |
| [feedback.csv](feedback.csv) | 練習用の問い合わせデータ（ID、日付、名前、問い合わせ内容） |
| [.gitignore](.gitignore) | Gitの管理から外すファイルの指定 |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |
| [uv.lock](uv.lock) | ライブラリのバージョンを固定するファイル（uvが自動で作成） |

## 実行方法

環境変数「OPENROUTER_API_KEY」にOpenRouterのAPIキーを設定してから、このフォルダで次のコマンドを実行します。

```bash
uv run python classify_csv.py
```

実行すると、同じフォルダにExcelファイル「feedback-result.xlsx」が作られます。
