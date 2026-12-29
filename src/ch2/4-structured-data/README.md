# 問い合わせの分類結果を集計してグラフにするツール

2章4節「JSON形式でAIの返答を受け取ろう/データを視覚化しよう」のサンプルプログラムです。ここでは、書籍の本文に全文を載せていない「extract_json.py」「inquiry_csv.py」「visualize_report.py」の内容を詳しく解説します。「inquiry_config.py」と「structured_pydantic.py」は、書籍の本文をご覧ください。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [extract_json.py](extract_json.py) | 1件の問い合わせをAIで分類し、JSON形式で保存するプログラム |
| [structured_pydantic.py](structured_pydantic.py) | 複数の問い合わせをまとめて分類し、Pydanticで検証して保存するプログラム |
| [visualize_report.py](visualize_report.py) | 保存した分類結果を集計し、グラフとレポートを作るプログラム（APIキーは不要） |
| [inquiry_config.py](inquiry_config.py) | モデル名やシステムプロンプトなど、AIの呼び出しに関する設定 |
| [inquiry_csv.py](inquiry_csv.py) | CSVファイルから問い合わせを読み込む処理 |
| [feedback.csv](feedback.csv) | 練習用の問い合わせデータ |
| [.gitignore](.gitignore) | Gitの管理から外すファイルの指定 |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |
| [uv.lock](uv.lock) | ライブラリのバージョンを固定するファイル（uvが自動で作成） |

## 実行方法

環境変数「OPENROUTER_API_KEY」にOpenRouterのAPIキーを設定してから、このフォルダで次のコマンドを順に実行します。

```bash
# 1件の問い合わせを分類する
uv run python extract_json.py
# 複数の問い合わせを分類して保存する
uv run python structured_pydantic.py
# 保存した結果からグラフとレポートを作る
uv run python visualize_report.py
```

## 解説の読み方

プログラム中のコメントにある (※1) などの説明番号と、以下の解説の番号が対応しています。番号はファイルごとに (※1) から始まります。

## 1件の問い合わせを分類するextract_json.py

プログラム: [extract_json.py](extract_json.py)

(※1) では、モデル名と4つのカテゴリを指定し、辞書形式のJSONスキーマを変数「INQUIRY_SCHEMA」に定義しています。

(※2) の関数parse_resultでは、構造化された辞書の項目を検証します。キーが「category」と「summary」のみであること、カテゴリが選択肢に含まれること、要約が1〜60文字の文字列であることを確認します。

(※3) の関数extract_jsonでは、スキーマを指定してAPIを呼び出します。例外StructuredOutputErrorや、関数parse_resultの例外ValueErrorが発生したときは、指示を補足してもう1回だけ呼び直します。2回とも失敗した場合は、例外を発生させて中断します。

(※4) の関数mainでは、「llm(MODEL_NAME, max_retries=0)」でクライアントを作成します。ライブラリ側の自動再試行は無効にし、(※3) の再試行だけを行います。検証済みの結果は、関数json.dumpsでJSONに戻して「inquiry.json」に保存します。例外が発生すると、その種類を表示して終了コード1で終了します。

## CSVから問い合わせを読み込むinquiry_csv.py

プログラム: [inquiry_csv.py](inquiry_csv.py)

(※1) の関数load_inquiriesは、CSVの「ID」と「問い合わせ内容」の2列を読み込みます。AIに渡すときは、それぞれ「id」と「inquiry」というキーに対応させます。IDの重複や、空の問い合わせがあれば、エラーとして止めます。

## グラフとレポートを作るvisualize_report.py

プログラム: [visualize_report.py](visualize_report.py)

(※1) の「Agg」は、画面を開かず画像ファイルへ描画するための設定です。

(※2) の関数create_reportでは、保存済みのJSONをクラスInquiryListで読み込み、クラスCounterでカテゴリ別の件数を数えます。空の結果やIDの重複も確認します。クラスInquiryListは「structured_pydantic.py」から読み込むため、このファイルと「inquiry_config.py」「inquiry_csv.py」を、「visualize_report.py」と同じフォルダに置いてください。

(※3) では、メソッドbarで棒グラフを描き、メソッドbar_labelで件数を表示します。メソッドsavefigで「feedback-chart.png」に保存し、関数plt.closeで図を閉じます。グラフの見た目を変える場合は、変数「CHART_TITLE」や「CHART_COLOR」を変更して、このプログラムだけを再実行してください。

(※4) では、画像への相対リンクと集計表を「feedback-report.md」に保存します。レポートを別の場所に移すときは、画像も一緒に移してください。

(※5) の関数mainでは、「feedback-result.json」を読み込んでレポートを作ります。AIのAPIを呼び出さないため、APIキーがなくても実行できます。
