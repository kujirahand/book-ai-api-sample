# AIが質問に答えるWeb API

3章2節「PythonでAI Web APIを作ろう」のサンプルプログラムです。ここでは、書籍の本文に全文を載せていない「test.html」の内容を詳しく解説します。そのほかのプログラムは、書籍の本文をご覧ください。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [main.py](main.py) | 質問を受け取ってAIの回答を返すWeb API |
| [test.html](test.html) | Web APIをブラウザから試すためのテスト用の画面 |
| [test_api.py](test_api.py) | Web APIの自動テスト（一部のテストはAIを呼び出すため、APIキーが必要） |
| [.gitignore](.gitignore) | Gitの管理から外すファイルの指定 |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |
| [uv.lock](uv.lock) | ライブラリのバージョンを固定するファイル（uvが自動で作成） |

## 実行方法

環境変数「OPENROUTER_API_KEY」にOpenRouterのAPIキーを設定してから、このフォルダで次のコマンドを実行します。

```bash
uv run uvicorn main:app --reload
```

起動したら、ブラウザで「http://127.0.0.1:8000/test」を開きます。

## 解説の読み方

プログラム中のコメントにある (※1) などの説明番号と、以下の解説の番号が対応しています。

## テスト用Web画面のtest.html

プログラム: [test.html](test.html)

まず(※1)では、JavaScriptの「addEventListener」を使い、「送信」ボタンがクリックされたときの処理を登録しています。入力欄から質問テキストを取得し、「AIが回答を生成中です...」というメッセージを表示して処理を開始します。

続いて(※2)では、ブラウザ標準の関数fetchを用いて、FastAPIサーバーの「/api/ask」エンドポイントへPOSTリクエストを送信しています。JSON形式でデータを送るため、「method: "POST"」と「headers: {"Content-Type": "application/json"}」を指定し、メソッドJSON.stringifyでオブジェクトをJSONテキストへ変換して「body」に渡しています。

そして(※3)では、「response.ok」でAPIの成否を判定しています。リクエストが成功したときは、サーバーから返ってきた回答テキストとモデル名を画面に表示します。もし質問文が空文字などでバリデーションエラー（HTTP 422）になった場合は、サーバーから届いたエラー詳細メッセージを取り出して画面に表示します。
