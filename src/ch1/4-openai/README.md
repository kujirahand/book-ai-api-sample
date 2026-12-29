# 4-openai

統一ライブラリ`llm-ai-api`を使って、OpenAIのAPIを直接呼び出すサンプルです。

## ファイル構成

- `hello_openai.py` : OpenAIにメッセージを送るプログラム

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
