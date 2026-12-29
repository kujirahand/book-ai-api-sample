# PDF要約と領収書読み取りのプログラム

2章5節「PDFや画像、文書ファイルをAIに解析させよう」のサンプルプログラムです。ここでは、書籍の本文に全文を載せていない「summarize_pdf.py」の内容を詳しく解説します。「test_pypdf.py」と「analyze_receipt.py」は、書籍の本文をご覧ください。

## 実行方法

環境変数「OPENROUTER_API_KEY」にOpenRouterのAPIキーを設定してから、このフォルダで次のコマンドを実行します。

```bash
# PDFからテキストを抽出する（APIキーは不要）
uv run python test_pypdf.py
# PDFを要約して保存する
uv run python summarize_pdf.py
# 領収書の画像から項目を抽出する
uv run python analyze_receipt.py
```

## PDFを要約するsummarize_pdf.py

プログラム: [summarize_pdf.py](summarize_pdf.py)

プログラム中のコメントにある説明番号と、以下の解説の番号が対応しています。

(※1) では、利用するAIモデルを変数「MODEL_NAME」に定義しています。

(※2) の関数extract_text_from_pdfでは、クラスPdfReaderでファイルを開き、属性pagesの各ページに対してメソッドextract_textを呼び出します。引数extraction_modeに「layout」を指定して、文字ごとに改行が入ってしまうのを防いでいます。各ページのテキストは、改行で結合します。

(※3) の関数summarize_textでは、メソッドchatの引数systemにシステムプロンプト、引数messagesに抽出した本文を渡して要約を取得します。回答は、応答の属性textから取り出します。

(※4) の関数process_pdfでは、テキストの抽出、要約、保存を順に行います。スキャン画像だけのPDFなどで、文字を1文字も取り出せなかった場合は、例外ValueErrorを発生させて処理を中断します。

(※5) の関数mainでは、クライアントを作成し、入力ファイルの有無を確かめてから処理を開始します。
