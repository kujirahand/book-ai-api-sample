# 5章のサンプル

この章では、軽量GUIライブラリ「pywebview」を使って、AIを組み込んだデスクトップアプリやゲームを作る方法を学びます。RPGゲーム、データベースの可視化ツール、アクセスログの解析ツールを作り、最後に、アプリの配布とAPIキーの保護を扱います。

## サンプル一覧

| 節 | サンプル | 内容 |
|---|---|---|
| 1節 | [1-pywebview/pywebview_hello.py](1-pywebview/pywebview_hello.py) | ウィンドウを表示する最初のプログラム |
| 1節 | [1-pywebview](1-pywebview/) | 質問への回答とファイルの要約ができるAIデスクトップアシスタント |
| 2節 | [2-rpg-game](2-rpg-game/) | AIのNPCと会話できるRPGゲーム |
| 3節 | [3-db-visualizer](3-db-visualizer/) | 日本語で質問できるデータベース可視化アプリ |
| 4節 | [4-log-analyzer](4-log-analyzer/) | AIが診断するアクセスログ解析アプリ |
| 5節 | [5-packaging-security](5-packaging-security/) | APIキーを守って配布できるデスクトップアプリ |

## 実行前の準備

1節から4節のAIを使うサンプルの実行には、環境変数`OPENROUTER_API_KEY`の設定が必要です。設定方法は、[ルートのREADME](../../README.md)を参照してください。5節のサンプルは、アプリの画面からAPIキーを登録します。
