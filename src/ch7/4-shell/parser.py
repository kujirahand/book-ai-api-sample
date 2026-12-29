"""入力した1行を解釈する。コマンドは実行しない。

1行は「&&」でつないだPipelineのリストになり、Pipelineは「|」でつないだ
コマンドのリストになる。コマンドは単語(Word)のリストで、単語は引用符の中と外で
扱いが変わるので、Partに分けて持つ。
"""

from __future__ import annotations

import glob
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import NamedTuple

PIPE = "|"
AND = "&&"
WRITE = ">"
APPEND = ">>"
OPERATORS = {PIPE, AND, WRITE, APPEND}

ESCAPE = "" if os.name == "nt" else "\\"  # C:\work をそのまま入力できるようにする
VARIABLE = re.compile(r"\$(?:(\w+)|\{([^}]*)\}|\{)", re.ASCII)


class ParseError(Exception):
    """書き方の誤り。"""


class Part(NamedTuple):
    text: str
    quoted: bool  # Trueなら、記号もただの文字として扱う


Word = tuple[Part, ...]


@dataclass(frozen=True)
class Pipeline:
    commands: list[list[Word]]
    output: Word | None = None  # 「>」や「>>」の行き先
    append: bool = False


def parse(
    line: str, env: Mapping[str, str], aliases: Mapping[str, str] | None = None
) -> list[Pipeline]:
    """1行を解釈する。誤りがあればParseErrorを送出する。"""
    tokens = _expand_aliases(tokenize(line), aliases or {})
    tokens = [t if isinstance(t, str) else _expand_variables(t, env) for t in tokens]
    if not tokens:
        return []
    return [_parse_pipeline(part) for part in _split(tokens, AND)]


def tokenize(line: str) -> list[Word | str]:
    """1行を、単語(Word)と記号(文字列)に分ける。"""
    tokens: list[Word | str] = []
    parts: list[Part] = []

    def add(text: str, quoted: bool) -> None:
        if parts and parts[-1].quoted == quoted:
            text = parts.pop().text + text
        parts.append(Part(text, quoted))

    def end_word() -> None:
        if parts:
            tokens.append(tuple(parts))
            parts.clear()

    i = 0
    while i < len(line):
        char = line[i]
        if char.isspace():
            end_word()
            i += 1
        elif char in "'\"":
            text, i = _read_quoted(line, i)
            add(text, True)
        elif char == ESCAPE:
            if i + 1 == len(line):
                raise ParseError("「\\」の後に文字がありません")
            add(line[i + 1], True)
            i += 2
        elif char in "|&<>;":
            operator = re.match(r"[|&<>;]+", line[i:]).group()
            if operator not in OPERATORS:
                raise ParseError(f"「{operator}」は使えません")
            if operator[0] == ">" and _is_number(parts):
                raise ParseError(f"「{parts[0].text}{operator}」は使えません")
            end_word()
            tokens.append(operator)
            i += len(operator)
        elif char == "`" or line.startswith("$(", i):
            raise ParseError("コマンドの結果を埋め込む書き方は使えません")
        else:
            add(char, False)
            i += 1
    end_word()
    return tokens


def expand_word(word: Word) -> list[str]:
    """「~」「*」「?」を展開する。条件に合うファイルがなければ、元の文字のまま返す。"""
    word = _expand_home(word)
    text = _text(word)
    if not has_wildcard(word):
        return [text]
    pattern = "".join(
        # 「[」には対応しないので、引用符の外でもただの文字として扱う
        glob.escape(p.text) if p.quoted else p.text.replace("[", "[[]")
        for p in word
    )
    # 「-」で始まるファイル名が、オプションと解釈されないようにする
    found = [f"./{p}" if p.startswith("-") else p for p in sorted(glob.glob(pattern))]
    return found or [text]


def has_wildcard(word: Word) -> bool:
    return any(not p.quoted and ("*" in p.text or "?" in p.text) for p in word)


# ---- 補助の関数 ----


def _read_quoted(line: str, start: int) -> tuple[str, int]:
    """引用符の中身と、閉じる引用符の次の位置を返す。"""
    quote = line[start]
    text = ""
    i = start + 1
    while i < len(line):
        if line[i] == quote:
            return text, i + 1
        # 二重引用符の中では、「"」と「\」だけをエスケープできる
        if quote == '"' and line[i] == ESCAPE and line[i + 1 : i + 2] in ('"', "\\"):
            i += 1
        text += line[i]
        i += 1
    raise ParseError(f"引用符「{quote}」が閉じていません")


def _is_number(parts: list[Part]) -> bool:
    return len(parts) == 1 and not parts[0].quoted and parts[0].text.isdecimal()


def _text(word: Word) -> str:
    return "".join(part.text for part in word)


def _split(tokens: list[Word | str], operator: str) -> list[list[Word | str]]:
    """記号で区切る。記号の前後が空なら誤りとする。"""
    groups: list[list[Word | str]] = [[]]
    for token in tokens:
        if token == operator:
            groups.append([])
        else:
            groups[-1].append(token)
    if not all(groups):
        raise ParseError(f"「{operator}」の前か後にコマンドがありません")
    return groups


def _parse_pipeline(tokens: list[Word | str]) -> Pipeline:
    groups = _split(tokens, PIPE)
    for group in groups[:-1]:
        if WRITE in group or APPEND in group:
            raise ParseError("「>」は、最後のコマンドだけに使えます")
    command: list[Word] = []
    output, append = None, False
    rest = iter(groups[-1])
    for token in rest:
        if not isinstance(token, str):
            command.append(token)
            continue
        if output is not None:
            raise ParseError("書き込む先は1つだけ指定できます")
        output, append = next(rest, None), token == APPEND
        if output is None or isinstance(output, str):
            raise ParseError(f"「{token}」の後にファイル名がありません")
        if has_wildcard(output):
            raise ParseError(f"「{token}」の後に「*」や「?」は使えません")
        if not _text(output):
            raise ParseError(f"「{token}」の後のファイル名が空です")
    if not command:
        raise ParseError(f"「{WRITE}」の前にコマンドがありません")
    return Pipeline([*groups[:-1], command], output, append)


def _expand_aliases(
    tokens: list[Word | str], aliases: Mapping[str, str], used: frozenset = frozenset()
) -> list[Word | str]:
    """各コマンドの先頭にある別名を置き換える。

    同じ別名は一度だけ使い、循環を防ぐ。引用符で囲んだ名前は置き換えない。
    """
    result: list[Word | str] = []
    for token in tokens:
        at_start = not result or result[-1] in (PIPE, AND)
        if at_start and not isinstance(token, str) and not any(p.quoted for p in token):
            name = _text(token)
            if name in aliases and name not in used:
                inner = tokenize(aliases[name])
                result += _expand_aliases(inner, aliases, used | {name})
                continue
        result.append(token)
    return result


def _expand_variables(word: Word, env: Mapping[str, str]) -> Word:
    """引用符の外の「$HOME」や「${HOME}」を値に置き換える。

    値の中の空白や記号は、ただの文字として扱う。
    """
    parts: list[Part] = []
    for part in word:
        if part.quoted:
            parts.append(part)
            continue
        end = 0
        for match in VARIABLE.finditer(part.text):
            name = match[1] or match[2]
            if match[0] == "${":
                raise ParseError("「${」が閉じていません")
            # 空文字に置き換えると、「rm $DIR/x」が「rm /x」になってしまう
            if not name or name not in env:
                raise ParseError(f"環境変数「{name or match[0]}」がありません")
            if match.start() > end:
                parts.append(Part(part.text[end : match.start()], False))
            parts.append(Part(env[name], True))
            end = match.end()
        if end < len(part.text):
            parts.append(Part(part.text[end:], False))
    return tuple(parts)


def _expand_home(word: Word) -> Word:
    """先頭の「~」を、ホームフォルダに置き換える。"""
    first = word[0]
    if first.quoted or not first.text.startswith("~"):
        return word
    separators = os.sep + (os.altsep or "")
    end = next((i for i, c in enumerate(first.text) if c in separators), None)
    if end is None:
        if len(word) > 1:
            return word
        end = len(first.text)
    home = Part(os.path.expanduser(first.text[:end]), True)
    return (home, Part(first.text[end:], False), *word[1:])
