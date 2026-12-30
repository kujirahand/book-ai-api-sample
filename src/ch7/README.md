# 7章のサンプル

この章では、AI APIとAIエージェントを活用して、本格的なAIアプリを作る方法を学びます。AIに独自の知識を与えるRAGと、iOS/Androidアプリへの組み込みを扱ったあと、AIエージェントと一緒に、エディタ、シェル、ブラウザを段階的に自作します。

## サンプル一覧

| 節 | サンプル | 内容 |
|---|---|---|
| 1節 | [1-rag](1-rag/) | 社内規程に答えるRAG Q&Aアプリ |
| 2節 | [2-mobile](2-mobile/) | AIに質問できるスマートフォンアプリ |
| 3節 | [3-editor](3-editor/) | AIリライト付きの自分専用テキストエディタ |
| 4節 | [4-shell](4-shell/) | AIと一緒に育つPython製の自作シェル |
| 5節 | [5-browser](5-browser/) | ターミナルで使える小さなオリジナルブラウザ |

## 実行前の準備

AIを使う機能の実行には、環境変数`OPENROUTER_API_KEY`の設定が必要です。設定方法は、[ルートのREADME](../../README.md)を参照してください。3節から5節のフォルダには、AIエージェントへの依頼文（プロンプトやIssue）も収録しています。

## 発展版

書籍の執筆完了後に、4節のシェルと、5節のブラウザは、大幅に機能を追加したものを次のURLでOSSとして公開しています。

- [4節のシェルの発展 - KAI Shell](https://github.com/kujirahand/tui-browser-python)
- [5節のブラウザの発展 - KTB Browser](https://github.com/kujirahand/tui-browser-python)
