# 会話の流れを覚えているAIチャットアプリ

3章3節「AIとチャットできるWebアプリを作ろう (会話履歴を活かそう)」のサンプルプログラムです。ここでは、書籍の本文に掲載していない「test_chat.py」の内容を詳しく解説します。そのほかのプログラムは、書籍の本文をご覧ください。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [main.py](main.py) | 会話履歴を受け取ってAIの返答を返すチャットAPI |
| [static/index.html](static/index.html) | チャット画面の骨組み |
| [static/chat.js](static/chat.js) | メッセージの送信と、会話履歴の管理 |
| [static/style.css](static/style.css) | チャット画面のデザイン |
| [test_chat.py](test_chat.py) | チャットAPIの自動テスト（APIキーは不要） |
| [.gitignore](.gitignore) | Gitの管理から外すファイルの指定 |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |
| [uv.lock](uv.lock) | ライブラリのバージョンを固定するファイル（uvが自動で作成） |

## テストの実行方法

このフォルダで、次のコマンドを実行します。APIキーは必要ありません。

```bash
uv run pytest test_chat.py
```

## 解説の読み方

プログラム中のコメントにある (※1) などの説明番号と、以下の解説の番号が対応しています。

## 自動テストのtest_chat.py

プログラム: [test_chat.py](test_chat.py)

(※1)では、FastAPIのインスタンスである変数「app」をTestClientに渡し、テスト用のクライアントを生成しています。

(※2)の関数test_read_rootでは、ルートパス「/」にアクセスしてステータスコードが200であること、HTML本文にタイトルが含まれていることを確認します。あわせて、静的ファイル「/static/chat.js」が配信されているかも検証しています。

(※3)の関数test_validation_errorでは、不正なリクエストに対して、Pydanticの入力チェックが正しく働き、ステータスコード422が返ることを検証しています。空のメッセージリスト、許可していない発言者の役割（定義外の値と「system」）、許可リストにないモデル名をそれぞれ送り、確実に弾けることを確認します。AIを呼び出す前にエラーとなるため、APIキーがなくても実行できます。
