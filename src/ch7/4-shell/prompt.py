"""プロンプトの文字列を作る。"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import TextIO

CYAN = "36"
MAGENTA = "35"
YELLOW = "33"
GREEN = "32"
RED = "31"
BOLD_BLUE = "1;34"
DIM = "2"
BOLD_RED = "1;31"

MARK = "$ "  # プロンプトの終わり


def build(folder: str, branch: str | None, status: int, paint) -> str:
    """paint は、文字列と色を受け取り、色を付けて返す関数。"""
    text = f"myshell:{paint(folder, CYAN)}"
    if branch:
        text += " " + paint(f"({branch})", MAGENTA)
    if status:
        text += " " + paint(f"[{status}]", BOLD_RED)
    return text + MARK


def plain(text: str, color: str) -> str:
    return text


def colored(text: str, color: str) -> str:
    return f"\033[{color}m{text}\033[0m"


def colored_for_readline(text: str, color: str) -> str:
    """色の指定を幅0として扱わせる印を付ける。ないと長い入力で表示が崩れる。"""
    return f"\001\033[{color}m\002{text}\001\033[0m\002"


def use_color(stream: TextIO | None = None) -> bool:
    """streamに色を付けて表示してよいか。省略時は標準出力を調べる。"""
    stream = stream or sys.stdout
    if "NO_COLOR" in os.environ or not stream.isatty():
        return False
    return os.name != "nt" or _enable_windows_color()


def _enable_windows_color() -> bool:
    """Windowsのコンソールで、色の指定を解釈させる。"""
    import ctypes

    kernel32 = ctypes.windll.kernel32
    handle = kernel32.GetStdHandle(-11)  # 標準出力
    mode = ctypes.c_uint32()
    if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
        return False
    return bool(kernel32.SetConsoleMode(handle, mode.value | 4))


def git_branch(folder: str) -> str | None:
    """Gitのブランチ名。管理外ならNone。

    プロンプトのたびに呼ばれるので、gitを起動せずにファイルを直接読む。
    """
    try:
        for parent in (Path(folder), *Path(folder).parents):
            git = parent / ".git"
            if git.is_file():  # worktreeやサブモジュール
                text = git.read_text(encoding="utf-8").strip()
                git = parent / text.removeprefix("gitdir:").strip()
            head = git / "HEAD"
            if head.is_file():
                text = head.read_text(encoding="utf-8").strip()
                if text.startswith("ref:"):
                    return text.removeprefix("ref:").strip().removeprefix("refs/heads/")
                return text[:7]  # ブランチではなくコミットを直接開いている
    except (OSError, UnicodeDecodeError):
        pass
    return None
