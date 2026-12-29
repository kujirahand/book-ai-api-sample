# ai-appプロジェクトのREADME

このプロジェクトは、ローカルLLM（LM StudioまたはStrata）を、統一ライブラリ`llm-ai-api`から呼び出すサンプルです。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [hello_local.py](hello_local.py) | 自分のPCで動くローカルLLMにメッセージを送り、返答を表示するプログラム |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |
| [uv.lock](uv.lock) | ライブラリのバージョンを固定するファイル（uvが自動で作成） |

## 使い方

1. LM StudioまたはStrataを起動し、ローカルサーバーを動かします。
2. `hello_local.py`の`MODEL`を、使うサーバーとモデル名に書き換えます。
3. 次のコマンドで実行します。

```bash
uv run python hello_local.py
```

接続先は自分のPCのローカルサーバーなので、APIキーの環境変数は不要です。
