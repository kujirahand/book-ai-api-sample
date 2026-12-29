# llm-ai-apiの基本を確認する短いプログラム

2章2節「いろいろなAPIを手軽に呼べるllm-ai-apiの使い方」のサンプルプログラムです。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [ask_basic.py](ask_basic.py) | メソッドaskで1回だけ質問する、基本のプログラム |
| [chat_history.py](chat_history.py) | メソッドchatに会話の履歴を渡して会話を続け、使用したトークン量も表示するプログラム |
| [list_models.py](list_models.py) | 利用できるモデルの件数と、先頭の10件を表示するプログラム（APIキーは不要） |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |

## 実行方法

環境変数「OPENROUTER_API_KEY」にOpenRouterのAPIキーを設定してから、このフォルダで次のコマンドを実行します。

```bash
# 1回だけ質問する
uv run python ask_basic.py
# 会話を続ける
uv run python chat_history.py
# モデルの一覧を表示する（APIキーは不要）
uv run python list_models.py
```
