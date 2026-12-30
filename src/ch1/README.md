# 1章のサンプル

この章では、PythonからAI APIを利用するための基礎知識を学び、開発環境を整えます。uvでPythonの環境を構築し、統一ライブラリ「llm-ai-api」を使って、まずOpenRouterに接続します。OpenAIやClaude APIへの直接接続と、自分のPCで動かすローカルLLMの呼び出しも試します。

## サンプル一覧

| 節 | サンプル | 内容 |
|---|---|---|
| 3節 | [3-setup-env](3-setup-env/) | Pythonの動作を確認するプログラム |
| 4節 | [4-openrouter](4-openrouter/) | OpenRouter経由でAIを呼び出すプログラム |
| 5節 | [5-other-providers](5-other-providers/) | OpenAIのAPI、Claude API、LM StudioのローカルLLMを呼び出すプログラムと、会話が続くチャットアプリ |

## 実行前の準備

4節は`OPENROUTER_API_KEY`を環境変数に設定してから実行します。5節は、OpenAIなら`OPENAI_API_KEY`、Claude APIなら`ANTHROPIC_API_KEY`を設定します。3節と、5節のローカルLLMにAPIキーは不要です。設定方法は、[ルートのREADME](../../README.md)を参照してください。
