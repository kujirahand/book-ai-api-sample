# 4-openai

統一ライブラリ`llm-ai-api`を使って、OpenAIのAPIを直接呼び出すサンプルです。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [hello_openai.py](hello_openai.py) | OpenAIにメッセージを送り、返答を表示するプログラム |
| [.python-version](.python-version) | 使用するPythonのバージョンの指定 |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |
| [uv.lock](uv.lock) | ライブラリのバージョンを固定するファイル（uvが自動で作成） |

## 環境変数の登録

OpenAIのAPIキーを、環境変数`OPENAI_API_KEY`に登録します。`llm-ai-api`が自動的に読み込みます。

```bash
# macOS / Linux
export OPENAI_API_KEY="（OpenAIのAPIキー）"
```

```powershell
# Windows（PowerShell）
$env:OPENAI_API_KEY = "（OpenAIのAPIキー）"
```

## 使い方

ターミナルでこのフォルダに移動し、次のコマンドを実行します。

```bash
uv run python hello_openai.py
```
