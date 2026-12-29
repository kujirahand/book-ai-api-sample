# 1章のサンプル

この章では、PythonからAI APIを利用するための基礎知識を学び、開発環境を整えます。uvでPythonの環境を構築し、統一ライブラリ「llm-ai-api」を使って、OpenAI、OpenRouter、Claude APIに順番に接続します。自分のPCで動かすローカルLLMの呼び出しも試します。

## サンプル一覧

| 節 | サンプル | 内容 |
|---|---|---|
| 3節 | [3-setup-env](3-setup-env/) | Pythonの動作を確認するプログラム |
| 4節 | [4-openai](4-openai/) | OpenAIのAPIを呼び出すプログラム |
| 5節 | [5-openrouter](5-openrouter/) | OpenRouter経由でAIを呼び出すプログラム |
| 6節 | [6-claude-api](6-claude-api/) | Claude APIを呼び出すプログラムと、会話が続くチャットアプリ |
| 8節 | [8-local-llm](8-local-llm/) | LM StudioのローカルLLMを呼び出すプログラム |

## 実行前の準備

4節は`OPENAI_API_KEY`、5節は`OPENROUTER_API_KEY`、6節は`ANTHROPIC_API_KEY`を環境変数に設定してから実行します。3節と8節にAPIキーは不要です。設定方法は、[ルートのREADME](../../README.md)を参照してください。
