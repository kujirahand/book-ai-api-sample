# AIが診断するアクセスログ解析アプリ

5章4節「アクセスログを解析・可視化するデスクトップアプリを作ろう」のサンプルプログラムです。ここでは、書籍の本文に掲載していない「make_dummy_log.py」と「main.py」の内容を詳しく解説します。ログの集計（log_parser.py）とAIの呼び出し（ai_client.py）は、書籍の本文をご覧ください。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [main.py](main.py) | ウィンドウを表示し、画面とPythonの処理をつなぐアプリの本体 |
| [log_parser.py](log_parser.py) | アクセスログを解析、集計し、AIに渡す要約を作る処理 |
| [ai_client.py](ai_client.py) | 集計結果の診断をAIに依頼する処理 |
| [make_dummy_log.py](make_dummy_log.py) | 練習用のアクセスログ「sample_access.log」を作るプログラム |
| [sample_access.log](sample_access.log) | 練習用のアクセスログ（架空のデータ） |
| [static/index.html](static/index.html) | 画面の骨組み |
| [static/main.js](static/main.js) | 画面の操作と、集計結果やグラフの表示 |
| [static/style.css](static/style.css) | 画面のデザイン |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |

## 実行方法

環境変数「OPENROUTER_API_KEY」にOpenRouterのAPIキーを設定してから、このフォルダで次のコマンドを実行します。

```bash
uv run python main.py
```

ダミーログ「sample_access.log」は同梱してあります。作り直すときは、次のコマンドを実行します。

```bash
uv run python make_dummy_log.py
```

## 解説の読み方

プログラム中のコメントにある (※1) などの説明番号と、以下の解説の番号が対応しています。番号はファイルごとに (※1) から始まります。

## ダミーログを作るmake_dummy_log.py

プログラム: [make_dummy_log.py](make_dummy_log.py)

(※1)では、通常の利用者を想定したIPアドレスの一覧と、脆弱性スキャンを行う怪しいIPアドレスを定義しています。ここで使うIPアドレスは、すべてプライベートアドレスまたはドキュメント用の例示アドレスです。

(※2)は、アクセス先となるパスの候補です。通常のページ、画像やCSSなどの静的ファイル、存在しないページに加えて、攻撃者が探りやすいパス（「/.env」や「/wp-login.php」など）を分けて用意しています。

(※3)の関数make_lineは、行番号から1行分のログを機械的に組み立てます。乱数を使わず行番号だけで内容を決めるため、何度実行しても同じログが生成され、集計結果の検証がしやすくなります。

(※4)では、15行ごとの周期でアクセスの種類を振り分けています。通常のページ閲覧に混ぜて、静的ファイルへのアクセス、404エラー、注文APIの500エラーを発生させ、さらに後半では特定のIPアドレスからの脆弱性スキャン風のアクセスが続くように仕込んでいます。

(※5)の関数mainは、120行分のログを生成して「sample_access.log」へ書き出します。

## 画面とPythonをつなぐmain.py

プログラム: [main.py](main.py)

(※1)では画面となるHTMLファイルのパスを組み立て、(※2)のクラスApiでJavaScriptへ公開する窓口を定義しています。

(※3)のメソッドload_log_pathは、指定されたログファイルを読み込み、関数analyze_logで集計した結果を保持して返します。文字化けした行があっても止まらないよう「errors="replace"」を指定しています。(※4)のメソッドload_logは、ファイル選択ダイアログを開いて利用者にログファイルを選ばせ、選ばれたパスをメソッドload_log_pathへ渡します。

(※5)のメソッドdiagnoseは、保持している集計結果をAIへ渡して診断レポートを取得します。ログがまだ読み込まれていない状態で呼ばれた場合は、AIを呼び出す前にエラーを返して無駄な通信を防いでいます。

(※6)の関数mainでは、関数create_windowでウィンドウを作成し、関数startでアプリを起動します。
