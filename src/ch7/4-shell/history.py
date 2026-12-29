"""入力の履歴。ファイルに保存し、次に起動したときも使えるようにする。"""

from __future__ import annotations

import os

MAX_LINES = 1000


class History:
    """pathがNoneなら、ファイルには保存しない。"""

    def __init__(self, path: str | None = None) -> None:
        self.path = path
        self.lines: list[str] = []

    def load(self) -> None:
        """ファイルから読み込む。読めなければOSErrorを送出する。"""
        if self.path and os.path.exists(self.path):
            self.lines = self._read()[-MAX_LINES:]

    def add(self, line: str) -> bool:
        """記録したらTrueを返す。空の行と、空白で始まる行は記録しない。"""
        if not line.strip() or line[0].isspace():
            return False
        self.lines.append(line)
        del self.lines[:-MAX_LINES]
        return True

    def save(self, line: str) -> None:
        """1行をファイルに追記し、上限を超えたら古いものを消す。

        毎回追記するので、同時に開いた別のシェルの履歴を消さない。
        """
        if not self.path:
            return
        self._write([line], os.O_APPEND)
        lines = self._read()
        if len(lines) > MAX_LINES:
            self._write(lines[-MAX_LINES:], os.O_TRUNC)

    def _read(self) -> list[str]:
        with open(self.path, encoding="utf-8", errors="surrogateescape") as f:
            return [line.rstrip("\n") for line in f if line.strip()]

    def _write(self, lines: list[str], mode: int) -> None:
        # 秘密の値が含まれることもあるので、本人だけが読めるファイルにする
        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | mode, 0o600)
        with open(fd, "w", encoding="utf-8", errors="surrogateescape") as f:
            f.writelines(line + "\n" for line in lines)
