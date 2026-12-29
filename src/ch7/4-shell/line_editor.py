"""readlineとの橋渡し。readlineがない環境では何もしない。"""

from __future__ import annotations

import sys
from collections.abc import Callable, Iterable

try:
    import readline
except ImportError:  # Windowsなど
    readline = None

# macOSで配布されているPythonの多くは、GNU readlineではなくlibeditを使う
IS_LIBEDIT = readline is not None and "libedit" in (readline.__doc__ or "")

Complete = Callable[[str], tuple[int, list[str]]]


def install(complete: Complete, history: Iterable[str]) -> bool:
    """Tabキーの補完と上下キーの履歴を使えるようにする。使えなければFalse。"""
    if readline is None or not (sys.stdin.isatty() and sys.stdout.isatty()):
        return False
    readline.set_completer(_make_completer(complete))
    readline.set_completer_delims(" \t\n")
    if IS_LIBEDIT:
        readline.parse_and_bind("bind ^I rl_complete")
    else:
        readline.parse_and_bind("tab: complete")
    # 確認への答えや空白で始まる入力が混ざらないように、履歴は自分で追加する
    readline.set_auto_history(False)
    for line in history:
        readline.add_history(line)
    return True


def add_history(line: str) -> None:
    if readline is not None:
        readline.add_history(line)


def fit_to_text(line: str, text: str, start: int, found: list[str]) -> list[str]:
    """startからの候補を、readlineが置き換える範囲textに合わせて切り詰める。

    readlineは引用符やエスケープを考えずに空白で区切るので、
    「"my fo」では「fo」だけが置き換えの対象になる。
    """
    begin = len(line) - len(text)
    if start > begin:  # 「ls|so」のように、空白を入れずに記号でつないだとき
        return [line[begin:start] + item for item in found]
    keep = line[start:begin]
    return [item[len(keep) :] for item in found if item.startswith(keep)]


def _make_completer(complete: Complete) -> Callable[[str, int], str | None]:
    matches: list[str] = []

    def completer(text: str, state: int) -> str | None:
        nonlocal matches
        if state == 0:
            line = readline.get_line_buffer()[: readline.get_endidx()]
            matches = fit_to_text(line, text, *complete(line))
        return matches[state] if state < len(matches) else None

    return completer
