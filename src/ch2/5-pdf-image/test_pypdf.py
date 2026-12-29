# pypdfを使ったテキスト抽出の基本形
from pypdf import PdfReader

reader = PdfReader("sample_report.pdf")  # PDFを読み込む
for page in reader.pages:
    text = page.extract_text(extraction_mode="layout")  # テキストの抽出
    text = text.replace("\n", "")  # 改行を削除
    print(text)

