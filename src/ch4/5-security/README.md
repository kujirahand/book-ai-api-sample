# 回数制限と招待コードを加えたカロリー管理アプリ

4章5節「公開したAIアプリの安全対策を考えよう」のサンプルプログラムです。4章2節のアプリ（[1-auth](../1-auth/)）に、回数制限、入力の検証、招待コードによる登録制限を加えています。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [main.py](main.py) | 登録、ログイン、食事の記録などのエンドポイントをまとめたアプリの本体 |
| [rate_limit.py](rate_limit.py) | ログイン、登録、カロリー推定の回数を、それぞれ1分間に3回までに制限する処理 |
| [security.py](security.py) | 招待コードの検証、パスワードのハッシュ化、ログイン中のユーザーを特定する認証の処理 |
| [store.py](store.py) | ユーザーと食事の記録をJSONファイルに読み書きする処理 |
| [ai_client.py](ai_client.py) | AIに食べ物のカロリーを推定させる処理 |
| [static/index.html](static/index.html) | 招待コードの入力欄を加えた、ログイン画面と記録画面の骨組み |
| [static/main.js](static/main.js) | 食事の記録と一覧表示を行う画面側の処理 |
| [static/style.css](static/style.css) | 画面のデザイン |
| [.gitignore](.gitignore) | Gitの管理から外すファイルの指定 |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |
| [uv.lock](uv.lock) | ライブラリのバージョンを固定するファイル（uvが自動で作成） |

## 実行方法

次の環境変数を設定します。

| 環境変数 | 説明 |
|---|---|
| `OPENROUTER_API_KEY` | OpenRouterのAPIキー |
| `INVITE_CODE` | ユーザー登録に必要な招待コード。未設定のときは、誰も登録できない |
| `HTTPS_ONLY` | `1`にすると、セッションCookieをHTTPSの通信だけで送る。HTTPSで公開するときに設定する |
| `SECRET_KEY` | セッションCookieの署名に使う秘密鍵。省略すると開発用の固定値になるため、公開するときは必ず設定する |

設定したら、このフォルダで次のコマンドを実行します。

```bash
uv run uvicorn main:app --reload
```

起動したら、ブラウザで「http://localhost:8000/」を開きます。
