# データベースで永続化するカロリー管理アプリ

4章3節「データベースに保存しよう」のサンプルプログラムです。ここでは、書籍の本文に全文を載せていない「create_user.py」「main.py」「security.py」の内容を詳しく解説します。データベースの読み書き（database.py）は、書籍の本文をご覧ください。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [main.py](main.py) | ログインや食事の記録などのエンドポイントをまとめたアプリの本体 |
| [database.py](database.py) | ユーザーと食事の記録をSQLiteに読み書きする処理 |
| [security.py](security.py) | パスワードのハッシュ化と、JWTによる認証の処理 |
| [create_user.py](create_user.py) | ターミナルからユーザーを登録するプログラム |
| [ai_client.py](ai_client.py) | AIに食べ物のカロリーを推定させる処理 |
| [static/index.html](static/index.html) | ログイン画面と記録画面の骨組み |
| [static/auth.js](static/auth.js) | ログイン、ログアウトと、アクセストークンの管理 |
| [static/main.js](static/main.js) | 食事の記録と一覧表示を行う画面側の処理 |
| [static/style.css](static/style.css) | 画面のデザイン |
| [conftest.py](conftest.py) | 自動テストの共通設定（一時的なデータベースを使い、AIの呼び出しを模擬の関数に差し替える） |
| [test_auth.py](test_auth.py) | ログインとユーザー登録の自動テスト |
| [test_database.py](test_database.py) | データが保存され続けることを確かめる自動テスト |
| [test_records.py](test_records.py) | カロリーの推定と記録の自動テスト |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |
| [uv.lock](uv.lock) | ライブラリのバージョンを固定するファイル（uvが自動で作成） |

## 実行方法

環境変数「OPENROUTER_API_KEY」にOpenRouterのAPIキーを設定してから、このフォルダで次のコマンドを順に実行します。1つ目のコマンドでは、ユーザー「demo」を登録します。

```bash
uv run python create_user.py demo
uv run uvicorn main:app --reload
```

起動したら、ブラウザで「http://127.0.0.1:8000」を開きます。

## 解説の読み方

プログラム中のコメントにある (※1) などの説明番号と、以下の解説の番号が対応しています。番号はファイルごとに (※1) から始まります。

## ユーザーを登録するcreate_user.py

プログラム: [create_user.py](create_user.py)

(※1)では、コマンドラインでの実行方法を示しています。ユーザー名はコマンドライン引数で渡し、パスワードは実行時に入力します。

(※2)の関数add_userでは、ユーザーをデータベースに追加します。2節では関数store.load_usersで読み込んだリストに追加してJSONファイルに書き込んでいましたが、本節では関数database.init_dbでテーブルが存在することを確認し、ハッシュ化したパスワードとともに関数database.create_userを呼び出してデータベースへ保存します。

(※3)では、関数database.create_userの戻り値をそのまま返しています。関数database.create_userは、内部でUNIQUE制約違反（sqlite3.IntegrityError）を検知すると「None」を返すため、同じユーザー名が既に登録されている場合は関数add_userも「None」を返します。

(※4)の関数mainでは、コマンドライン引数からユーザー名を受け取り、標準ライブラリのgetpassモジュール（関数getpass）でパスワードを画面に表示させずに入力させます。関数add_userを呼び出して登録し、結果のメッセージを出力します。パスワードが72バイトを超えるときは、登録せずに理由を表示します。

## アプリを組み立てるmain.py

プログラム: [main.py](main.py)

(※1)では、FastAPIアプリケーションのインスタンスを生成しています。

(※2)では、起動時にテーブルがなければ作成するため、関数database.init_dbを呼び出しています。

(※3)の関数loginでは、ユーザー名とパスワードを照合し、失敗時はどちらの誤りかを区別せず401エラーを返します。成功時は関数create_access_tokenでJWTを発行し、「access_token」「token_type」（"bearer"）「username」の辞書を返します。なお、JWT方式ではブラウザ側でトークンを消すだけでログアウトできるため、2節にあったログアウト用APIは不要です。

(※4)の関数read_meでは、引数「current_user」にDependsで関数get_current_userを指定してトークンを検証し、ログイン中のユーザー情報を返します（パスワードのハッシュは返しません）。

(※5)の関数estimate_and_recordは、2節と同じくAIでカロリーを推定するAPIです（Dependsで認証を必須とし、AI呼び出し失敗時は502エラー）。続いて(※6)で関数database.add_recordによりSQLiteへ記録を保存し、(※7)で関数database.list_recordsからその日の記録一覧と合計カロリーを返します。

(※8)の関数get_recordsでは、指定日（省略時は今日）の記録一覧と合計カロリーをSQLiteから取得して返します。

(※9)の関数read_indexでは、画面のHTMLファイル（index.html）をそのまま返します。サーバー側ではJWTによるログイン状態が分からないため、ログイン画面と記録画面の切り替えはJavaScriptが担当します。

## 認証を担当するsecurity.py

プログラム: [security.py](security.py)

(※1)では、JWTの署名に使う秘密鍵「SECRET_KEY」、署名方式「ALGORITHM」（HS256）、有効期限「ACCESS_TOKEN_EXPIRE_MINUTES」（24時間）を設定しています。秘密鍵は環境変数「JWT_SECRET_KEY」から読み込み、未設定時は開発用の仮の値を使います。本番運用時は必ず推測されにくい強い秘密鍵を設定してください。

(※2)では、2節と同じくbcryptを使ってパスワードをハッシュ化する関数get_password_hash（72バイトを超えるとValueErrorを発生）と、入力パスワードを照合する関数verify_passwordを定義しています。

(※3)の関数create_access_tokenでは、ログイン済みの証明となるJWTを発行します。現在のUTC時刻に24時間を足した有効期限「exp」、ユーザーIDの「sub」、ユーザー名「username」をペイロードにまとめ、関数jwt.encodeで秘密鍵を使って署名したトークン文字列を返します。

(※4)では、リクエストの「Authorization」ヘッダーから「Bearer <トークン>」を取り出す仕組みを用意しています。「auto_error=False」とすることで、ヘッダーがない場合も後続の関数で分かりやすい日本語のエラーメッセージを返せるようにしています。

(※5)の関数get_current_userは、FastAPIの「Depends」経由で各APIから呼ばれ、ログイン中のユーザーを特定します。トークンがなければ401エラーを返し、トークンがあれば関数jwt.decodeで署名と有効期限を検証してユーザーID（「sub」）を取り出します。検証に失敗した場合や、関数database.find_user_by_idで該当ユーザーが見つからない場合も401エラーを返します。
