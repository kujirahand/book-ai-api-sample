import csv
from pathlib import Path


def load_inquiries(path: Path) -> list[dict]:
    """CSVからIDと問い合わせ本文だけを読み込む""" # --- (※1)
    with path.open(encoding="utf-8-sig", newline="") as fp:
        reader = csv.DictReader(fp)
        if not {"ID", "問い合わせ内容"} <= set(reader.fieldnames or []):
            raise ValueError("CSVにはID列と問い合わせ内容列が必要です")
        rows = [
            {"id": int(row["ID"]), "inquiry": row["問い合わせ内容"].strip()}
            for row in reader
        ]
    ids = [row["id"] for row in rows]
    if not rows or len(ids) != len(set(ids)):
        raise ValueError("入力は1件以上でIDは重複しないようにします")
    if any(not row["inquiry"] for row in rows):
        raise ValueError("問い合わせ本文が空です")
    return rows
