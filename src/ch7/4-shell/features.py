"""後から追加したコマンド。improveコマンドが、このファイルの末尾に書き足す。

関数名は「cmd_コマンド名」とし、引数は文字列のリストだけにする。
表示する文字列を返す。docstringの1行目は、helpの説明になる。
"""

from __future__ import annotations


def cmd_now(args: list[str]) -> str:
    """現在の日時を表示する"""
    from datetime import datetime

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
