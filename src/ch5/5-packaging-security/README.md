# APIキーを守って配布できるデスクトップアプリ

5章5節「デスクトップアプリの配布とAPIキーの保護」のサンプルプログラムです。ここでは、書籍の本文に全文を載せていない「main.py」の内容を詳しく解説します。キーの保管（settings.py）とAIの呼び出し（ai_client.py）は、書籍の本文をご覧ください。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [main.py](main.py) | ウィンドウを表示し、画面とPythonの処理をつなぐアプリの本体 |
| [settings.py](settings.py) | APIキーをOSの資格情報ストアに保存、取得、削除する処理 |
| [ai_client.py](ai_client.py) | 受け取ったAPIキーを使って、AIに質問する処理 |
| [static/index.html](static/index.html) | 画面の骨組み |
| [static/main.js](static/main.js) | APIキーの登録と削除、質問の送信を行う画面側の処理 |
| [static/style.css](static/style.css) | 画面のデザイン |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |
| [uv.lock](uv.lock) | ライブラリのバージョンを固定するファイル（uvが自動で作成） |

## 実行方法

このフォルダで次のコマンドを実行します。APIキーは、起動した画面から入力します。

```bash
uv run python main.py
```

## 解説の読み方

プログラム中のコメントにある (※1) などの説明番号と、以下の解説の番号が対応しています。

## 画面とPythonをつなぐmain.py

プログラム: [main.py](main.py)

(※1)では画面となるHTMLファイルのパスを組み立て、(※2)のクラスApiでJavaScriptから呼び出せる窓口を定義しています。

(※3)のメソッドget_key_statusは、キーが保存されているかどうかと、関数settings.mask_keyでマスクした文字列だけを返します。キー本体は決して画面側へ返しません。(※4)のメソッドsave_keyは入力されたキーを資格情報ストアへ保存し、(※5)のメソッドdelete_keyは保存済みのキーを削除して、それぞれの最新状態を返します。

(※6)のメソッドaskは、キーが未設定ならAIを呼ぶ前にエラーを返し、設定済みなら資格情報ストアから取り出して関数ai_client.ask_aiへ渡します。(※7)の関数mainは、これまでと同じく関数create_windowでウィンドウを作り、関数startでアプリを起動します。
