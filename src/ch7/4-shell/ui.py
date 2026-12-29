"""画面の表示を装飾する。

色を使えないとき(出力先が画面でない、NO_COLORがある)は、文字だけを表示する。
「|」や「>」で渡す結果に、色の指定や枠線が混ざらないようにするため、表示のたびに調べる。

利用者やAIが書いた文字は、必ずTextにして渡す。文字列のまま渡すと、
「[red]」のような部分がrichの書式として解釈され、表示から消えてしまう。
"""

from __future__ import annotations

import contextlib
import sys
from collections.abc import Callable, Iterator
from typing import NamedTuple

import line_editor
import prompt

DELETE = "delete"
OVERWRITE = "overwrite"

# 確認の種類: (見出し, 色)
QUESTION_STYLES = {DELETE: ("削除の確認", "red"), OVERWRITE: ("上書きの確認", "yellow")}


class Question(str):
    """確認の質問文。文字列として使え、装飾のために内容と種類も持つ。"""

    body: str
    answer_prompt: str
    kind: str | None

    def __new__(cls, body: str, kind: str | None = None) -> Question:
        answer_prompt = "よろしいですか? [y/N] "
        question = super().__new__(cls, body + answer_prompt)
        question.body = body
        question.answer_prompt = answer_prompt
        question.kind = kind
        return question


class Styled(str):
    """コマンドの結果。文字列として使え、画面に出すときの見た目も持つ。

    画面用の文字は、文字列と違ってもよい(ファイルの大きさの単位など)。
    """

    show: Callable[[], None]

    def __new__(cls, text: str, show: Callable[[], None]) -> Styled:
        styled = super().__new__(cls, text)
        styled.show = show
        return styled


Segment = tuple[str, str]  # 文字と色(空なら色なし)


class Section(NamedTuple):
    """helpの1つのまとまり。"""

    title: str
    rows: list[tuple[str, str]]  # 使い方と説明
    note: str = ""


def ask(message: str) -> str:
    """質問文を表示して、答えを読む。"""
    if isinstance(message, Question) and prompt.use_color():
        from rich.text import Text

        if message.kind in QUESTION_STYLES:
            title, color = QUESTION_STYLES[message.kind]
            _print_panel(Text(message.body), title, color)
        else:
            _console().print(Text.assemble(("? ", "bold cyan"), (message.body, "bold")))
        return input(_paint_input(message.answer_prompt, prompt.YELLOW))
    # 改行を含むプロンプトはlibeditで表示が乱れるので、最後の行だけを渡す
    head, newline, last = message.rpartition("\n")
    print(head, end=newline, flush=True)
    return input(last)


def show_result(text: str) -> None:
    """コマンドの結果を画面に表示する。"""
    if isinstance(text, Styled) and prompt.use_color():
        text.show()
    elif text:
        print(text, end="" if text.endswith("\n") else "\n")


def show_lines(lines: list[list[Segment]]) -> None:
    """色を付けた行を表示する。件数が多いことがあるので、richを使わず直接出力する。"""
    for line in lines:
        print("".join(prompt.colored(t, color) if color else t for t, color in line))


def show_source(code: str, path: str, note: str = "") -> None:
    """ファイルの内容を、行番号と構文の色分けを付けて表示する。"""
    from rich.syntax import Syntax

    lexer = Syntax.guess_lexer(path, code)
    _console().print(Syntax(code, lexer, line_numbers=True, word_wrap=True))
    if note:
        print(prompt.colored(note, prompt.DIM))


def show_help(sections: list[Section]) -> None:
    if not prompt.use_color():
        for title, rows, note in sections:
            print(f"{title}:")
            for usage, description in rows:
                print(f"  {usage} : {description}")
            if note:
                print(note)
        return

    from rich.console import Group
    from rich.table import Table
    from rich.text import Text

    # 説明の始まりを、すべてのまとまりでそろえる
    widest = max(Text(usage).cell_len for s in sections for usage, _ in s.rows)
    width = min(widest, _console().width // 2)
    for title, rows, note in sections:
        table = Table.grid(padding=(0, 2))
        table.add_column(width=width, overflow="fold")
        table.add_column(overflow="fold")
        for usage, description in rows:
            name, space, rest = usage.partition(" ")
            table.add_row(
                Text.assemble((name, "bold cyan"), space, (rest, "green")),
                Text(description),
            )
        body = Group(table, Text(note, style="dim")) if note else table
        _print_panel(body, title, "blue", expand=True)


def show_proposal(command: str) -> None:
    """AIが提案したコマンド。"""
    if not prompt.use_color():
        print(f"提案: {command}")
        return
    from rich.text import Text

    _print_panel(Text(command, style="bold"), "AIの提案", "cyan")


def show_code(code: str) -> None:
    if not prompt.use_color():
        print(f"\n{code}\n")
        return
    from rich.syntax import Syntax

    # word_wrapがないと、画面の幅を超えた部分が表示されず、確認できない
    _print_panel(Syntax(code, "python", line_numbers=True, word_wrap=True), "コード", "cyan")


def show_warning(message: str) -> None:
    _show_label("注意", message, "bold black on yellow", "yellow")


def show_failure(line: str, status: int) -> None:
    message = f"{line} (終了コード {status})"
    _show_label("失敗したコマンド", message, "bold white on red", "")


def show_success(message: str) -> None:
    if not prompt.use_color():
        print(message)
        return
    from rich.text import Text

    _console().print(Text(message, style="green"))


def show_explanation(text: str) -> None:
    """AIによる失敗の説明。"""
    if not prompt.use_color():
        print(text)
        return
    from rich.text import Text

    body = Text(text)
    body.highlight_regex(r"`[^`\n]+`", "bold cyan")
    _print_panel(body, "原因と直し方", "cyan")


def show_error(message: str) -> None:
    label = "myshell:"
    if prompt.use_color(sys.stderr):
        label = prompt.colored(label, prompt.BOLD_RED)
    print(f"{label} {message}", file=sys.stderr, flush=True)


@contextlib.contextmanager
def waiting(message: str) -> Iterator[None]:
    """時間のかかる処理の間、待っていることを示す。"""
    if not prompt.use_color():
        print(f"{message}...", flush=True)
        yield
        return
    from rich.text import Text

    with _console().status(Text(message, style="cyan")):
        yield


# ---- 補助の関数 ----


def _console():
    from rich.console import Console

    return Console(file=sys.stdout, force_terminal=True, highlight=False)


def _print_panel(body, title: str, color: str, expand: bool = False) -> None:
    from rich.panel import Panel
    from rich.text import Text

    if isinstance(body, Text):
        body.overflow = "fold"  # 長い単語も省略せず、折り返してすべて表示する
    heading = Text(f" {title} ", style=f"bold {color}")
    _console().print(
        Panel(
            body,
            title=heading,
            title_align="left",
            border_style=color,
            padding=(0, 1),
            expand=expand,
        )
    )


def _show_label(label: str, message: str, label_style: str, style: str) -> None:
    if not prompt.use_color():
        print(f"{label}: {message}")
        return
    from rich.text import Text

    text = Text.assemble((f" {label} ", label_style), " ", (message, style))
    text.overflow = "fold"
    _console().print(text)


def _paint_input(text: str, color: str) -> str:
    """入力欄の文字に色を付ける。libeditでは表示が崩れるので付けない。"""
    if line_editor.IS_LIBEDIT:
        return text
    if line_editor.readline is not None:
        return prompt.colored_for_readline(text, color)
    return prompt.colored(text, color)
