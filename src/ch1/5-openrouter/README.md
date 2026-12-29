# 5-openrouter

統一ライブラリ`llm-ai-api`を使って、OpenRouter経由でAIモデルを呼び出すサンプルです。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [hello_openrouter.py](hello_openrouter.py) | OpenRouter経由でClaudeにメッセージを送り、返答を表示するプログラム |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |
| [uv.lock](uv.lock) | ライブラリのバージョンを固定するファイル（uvが自動で作成） |

## 環境変数の登録

OpenRouterのAPIキーを、環境変数`OPENROUTER_API_KEY`に登録します。`llm-ai-api`が自動的に読み込みます。

```bash
# macOS / Linux
export OPENROUTER_API_KEY="（OpenRouterのAPIキー）"
```

```powershell
# Windows（PowerShell）
$env:OPENROUTER_API_KEY = "（OpenRouterのAPIキー）"
```

## 使い方

ターミナルでこのフォルダに移動し、次のコマンドを実行します。

```bash
uv run python hello_openrouter.py
```
