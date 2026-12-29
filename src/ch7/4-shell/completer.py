"""Tabキーの補完候補を作る。readlineには依存しない。"""

from __future__ import annotations

import os
import re
from collections.abc import Iterable
from typing import NamedTuple

import parser

SEPARATORS = os.sep + (os.altsep or "")
# 引用符なしで書くときに、エスケープが必要な文字
SPECIAL = re.compile(r"""[\s\\'"|&;<>()$*?`#]""")


class Word(NamedTuple):
    """入力の途中にある、最後の単語。"""

    start: int  # 行の中での開始位置
    is_first: bool  # 先頭の単語か
    folder_raw: str  # 最後の区切り文字まで(入力されたままの文字)
    folder: str  # 最後の区切り文字まで(引用符などを外した文字)
    name: str  # 区切り文字より後ろ(引用符などを外した文字)
    quote_before_name: str  # nameの直前で開いている引用符
    quote: str  # 行末で開いている引用符


def last_word(line: str) -> Word:
    """parser.tokenizeと同じ規則で、行の最後の単語を取り出す。"""
    escape = parser.ESCAPE
    start = len(line)
    words = 0
    in_word = False
    folder_end = start
    value, folder, quote, quote_before_name = "", "", "", ""
    i = 0
    while i < len(line):
        char = line[i]
        if not quote and char.isspace():
            in_word = False
            i += 1
            continue
        if not quote and char in "|&;<>":
            in_word = False
            # 「|」や「&&」の後は新しいコマンド、「>」の後はファイル名
            words = max(words, 1) if char in "<>" else 0
            i += 1
            continue
        if not in_word:
            in_word = True
            words += 1
            start = folder_end = i
            value = folder = quote_before_name = ""
        if quote and char == quote:
            quote = ""
        elif not quote and char in "'\"":
            quote = char
        else:
            if char == escape and quote != "'" and i + 1 < len(line):
                # 二重引用符の中では、「"」と「\」だけをエスケープできる
                if not quote or line[i + 1] in '"\\':
                    i += 1
                    char = line[i]
            value += char
            if char in SEPARATORS:
                folder, folder_end, quote_before_name = value, i + 1, quote
        i += 1
    if not in_word:
        return Word(len(line), words == 0, "", "", "", "", "")
    return Word(
        start,
        words == 1,
        line[start:folder_end],
        folder,
        value[len(folder) :],
        quote_before_name,
        quote,
    )


def complete(line: str, commands: Iterable[str]) -> tuple[int, list[str]]:
    """カーソルまでの入力から、置き換えを始める位置と候補を返す。

    commands は、シェル自身が持つコマンド名。
    """
    word = last_word(line)
    if not word.is_first or word.folder:
        return word.start, _path_candidates(word)
    names = {name for name in commands if name.startswith(word.name)}
    if word.name:  # 何も入力していないときは、多すぎるので外部コマンドを出さない
        names |= _external_commands(word.name)
    found = (_quoted(word, name, False) for name in sorted(names))
    return word.start, [text for text in found if text is not None]


def _path_candidates(word: Word) -> list[str]:
    prefix = os.path.normcase(word.name)
    found = []
    try:
        folder = word.folder
        if word.folder_raw.startswith("~"):  # 引用符の中の「~」は展開しない
            folder = os.path.expanduser(folder)
        with os.scandir(folder or ".") as entries:
            for entry in entries:
                if not os.path.normcase(entry.name).startswith(prefix):
                    continue
                if entry.name.startswith(".") and not word.name.startswith("."):
                    continue  # 隠しファイルは「.」を入力したときだけ
                found.append((entry.name, entry.is_dir()))
    except OSError:
        return []
    texts = (_quoted(word, name, is_dir) for name, is_dir in sorted(found))
    return [text for text in texts if text is not None]


def _external_commands(prefix: str) -> set[str]:
    """環境変数PATHにある、prefixで始まるコマンドの名前。"""
    extensions = os.environ.get("PATHEXT", ".EXE;.CMD;.BAT").lower().split(";")
    names = set()
    for folder in os.get_exec_path():
        try:
            with os.scandir(folder or ".") as entries:
                for entry in entries:
                    name = entry.name
                    if not os.path.normcase(name).startswith(os.path.normcase(prefix)):
                        continue
                    if os.name == "nt":
                        name, extension = os.path.splitext(name)
                        if extension.lower() not in extensions:
                            continue
                    if entry.is_file() and os.access(entry.path, os.X_OK):
                        names.add(name)
        except OSError:
            continue
    return names


def _quoted(word: Word, name: str, is_dir: bool) -> str | None:
    """候補を、そのまま入力できる形にする。表せないときはNone。"""
    if not name.isprintable():
        return None
    # フォルダは続けて中を補完できるように、引用符を閉じず空白も付けない
    quote = word.quote
    if quote:
        if quote == "'" and "'" in name:
            return None
        if quote == '"' and os.name != "nt":
            name = re.sub(r'(["\\])', r"\\\1", name)
        opening = "" if word.quote_before_name else quote
        return word.folder_raw + opening + name + (os.sep if is_dir else quote + " ")
    if word.quote_before_name:
        return None  # 名前の途中で引用符を閉じている
    if os.name == "nt" and SPECIAL.search(name):
        if '"' in word.folder_raw or "'" in word.folder_raw:
            return None
        return f'"{word.folder_raw}{name}' + (os.sep if is_dir else '" ')
    if os.name != "nt":
        name = SPECIAL.sub(r"\\\g<0>", name)
        if name.startswith("~") and not word.folder_raw:
            name = "\\" + name
    return word.folder_raw + name + (os.sep if is_dir else " ")
