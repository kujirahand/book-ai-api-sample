"""SQLiteデータベースを安全に読み取るモジュール"""
import re
import sqlite3
from pathlib import Path

# 実行を禁止する破壊的なキーワード --- (※1)
FORBIDDEN = (
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE",
    "ATTACH", "DETACH", "PRAGMA", "VACUUM", "REPLACE",
)

# 結果として返す最大行数
MAX_ROWS = 200


def open_readonly(path) -> sqlite3.Connection:
    """データベースを読み取り専用で開く""" # --- (※2)
    # パスに「?」や「#」があっても正しく開けるようにURIへ変換する
    uri = Path(path).resolve().as_uri()
    conn = sqlite3.connect(f"{uri}?mode=ro", uri=True)
    # 列名でアクセスできるようにする
    conn.row_factory = sqlite3.Row
    return conn


def list_tables(conn) -> list[str]:
    """テーブル名の一覧を名前順で返す""" # --- (※3)
    rows = conn.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' "
        "ORDER BY name"
    ).fetchall()
    return [row["name"] for row in rows]


def get_schema(conn) -> dict:
    """テーブルごとのカラム名と型を辞書にして返す""" # --- (※4)
    schema = {}
    for table in list_tables(conn):
        cols = conn.execute(f'PRAGMA table_info("{table}")').fetchall()
        schema[table] = [{"name": c["name"], "type": c["type"]} for c in cols]
    return schema


def schema_text(conn) -> str:
    """AIに渡すためのスキーマ文字列を作る""" # --- (※5)
    lines = []
    for table, cols in get_schema(conn).items():
        col_text = ", ".join(f"{c['name']} {c['type']}" for c in cols)
        lines.append(f"{table}({col_text})")
    return "\n".join(lines)


def check_safe_sql(sql: str) -> str:
    """AIが作ったSQLが安全か検査して、整形したSQLを返す""" # --- (※6)
    # 前後の空白と、末尾のセミコロンを取り除く
    sql = sql.strip().rstrip(";").strip()
    # 途中にセミコロンがあれば、複数の文とみなして拒否する
    if ";" in sql:
        raise ValueError("複数のSQL文は実行できません")
    # SELECTかWITHで始まる文だけを許可する
    if not re.match(r"(SELECT|WITH)\b", sql, re.IGNORECASE):
        raise ValueError("SELECT文だけ実行できます")
    # 破壊的なキーワードが単語として含まれていたら拒否する
    for word in FORBIDDEN:
        if re.search(rf"\b{word}\b", sql, re.IGNORECASE):
            raise ValueError(f"禁止されたキーワードです: {word}")
    return sql


def to_json_value(value):
    """JSONにできる型はそのまま、それ以外は文字列にする""" # --- (※7)
    if value is None or isinstance(value, (int, float, str)):
        return value
    return str(value)


def run_query(conn, sql: str) -> dict:
    """検査したSQLを実行して、列名と行のdictを返す""" # --- (※8)
    safe_sql = check_safe_sql(sql)
    cursor = conn.execute(safe_sql)
    columns = [d[0] for d in cursor.description]
    rows = [
        [to_json_value(v) for v in row]
        for row in cursor.fetchmany(MAX_ROWS)
    ]
    return {"columns": columns, "rows": rows}
