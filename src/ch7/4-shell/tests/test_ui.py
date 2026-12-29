import os
import re
import sys

import pytest

import filer
import line_editor
import prompt
import ui
from helpers import Confirm, FakeModel, feed
from my_shell import Shell


def plain(text):
    """色の指定、枠線、行番号の後の空白、折り返しを取り除く。"""
    text = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", text)
    return re.sub(r"[│╭╮╰╯┌┐└┘─\s]", "", text)


@pytest.fixture
def screen(home, monkeypatch, capsys):
    """標準出力を、幅60文字の画面に見せかける。「>」などの出力先は変えない。"""
    # 「|」や「>」のときに使われるio.StringIOは、画面ではないまま残る
    monkeypatch.setattr(type(sys.stdout), "isatty", lambda self: True)
    monkeypatch.setattr(prompt, "_enable_windows_color", lambda: True)
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("COLUMNS", "60")
    monkeypatch.setenv("TERM", "xterm-256color")
    return capsys


def make(answer="", confirm="n"):
    return Shell(confirm=Confirm(confirm), model=FakeModel(answer))


def test_help_is_decorated_and_complete(screen, monkeypatch):
    monkeypatch.setenv("COLUMNS", "200")  # 折り返しで文章が分かれないようにする
    shell = make()
    assert shell.run_line("help") == 0
    out = screen.readouterr().out
    assert "\x1b[" in out and ("╭" in out or "┌" in out)  # Windowsでは角が違う
    text = plain(out)
    for section in shell._help_sections():
        for item in (section.title, section.note, *sum(section.rows, ())):
            assert plain(item) in text


@pytest.mark.parametrize("columns", ["20", "40"])
def test_help_on_narrow_screen_loses_nothing(screen, monkeypatch, columns):
    monkeypatch.setenv("COLUMNS", columns)
    make().run_line("help")
    out = screen.readouterr().out
    assert "…" not in out
    found = sorted(plain(out))
    for section in make()._help_sections():
        for char in plain("".join(sum(section.rows, ()))):
            found.remove(char)  # 足りない文字があればValueErrorになる


@pytest.mark.parametrize("line", ["help > out.txt", "help >> out.txt"])
def test_result_written_to_file_is_not_decorated(screen, home, line):
    assert make().run_line(line) == 0
    data = (home / "out.txt").read_bytes()
    assert b"\x1b" not in data and "╭".encode() not in data
    assert "  pwd : ".encode() in data


def test_help_sent_to_ai_is_not_decorated(screen):
    shell = make("ls")
    shell.run_line("ai x")
    assert "\x1b" not in shell.model.prompts[0] and "╭" not in shell.model.prompts[0]


def test_no_color_disables_decoration(screen, monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    shell = make("rm x")
    shell.run_line("help")
    shell.run_line("ai x")
    out = screen.readouterr().out
    assert "\x1b" not in out and "╭" not in out and "提案: rm x" in out


@pytest.mark.parametrize(
    "command", ["echo '[red]x[/red] [y/N] :smile:'", "echo " + "a" * 200, "rm x && ls"]
)
def test_proposal_is_shown_exactly(screen, command):
    make(command).run_line("ai x")
    out = screen.readouterr().out
    assert "\x1b[" in out and "AIの提案" in out
    assert plain(command) in plain(out)
    assert ("注意" in out) == ("&&" in command)


def test_long_code_line_is_not_cut(screen):
    code = f"def cmd_long(args):\n    return '{'[b]' * 60}END'"
    make(code).run_line("improve x")
    assert plain(screen.readouterr().out).count("[b]") == 60


def test_why_keeps_brackets(screen):
    shell = make("`ls [パス]` と[bold]入力[/bold]します")
    shell.run_line("ls missing")
    shell.run_line("why")
    text = plain(screen.readouterr().out)
    assert "`ls[パス]`と[bold]入力[/bold]します" in text and "lsmissing" in text


@pytest.mark.parametrize(
    "kind, title", [(ui.DELETE, "削除の確認"), (ui.OVERWRITE, "上書きの確認"), (None, "?")]
)
def test_question(screen, monkeypatch, kind, title):
    prompts = feed(monkeypatch, "y")
    assert ui.ask(ui.Question("ファイル [a].txt を\n処理します。", kind)) == "y"
    text = plain(screen.readouterr().out)
    assert title.replace(" ", "") in text and "ファイル[a].txtを処理します。" in text
    assert "よろしいですか? [y/N] " in prompts[0] and "\n" not in prompts[0]


@pytest.mark.parametrize("line, kind", [("rm a", ui.DELETE), ("ls > a", ui.OVERWRITE)])
def test_kind_of_question(home, line, kind):
    (home / "a").write_text("")
    shell = make()
    shell.run_line(line)
    assert shell.confirm.messages[0].kind == kind


def test_question_prompt_has_no_color_on_libedit(screen, monkeypatch):
    monkeypatch.setattr(line_editor, "IS_LIBEDIT", True)
    prompts = feed(monkeypatch, "y")
    ui.ask(ui.Question("実行します。"))
    assert prompts == ["よろしいですか? [y/N] "]


def test_error_is_red_but_recorded_plain(screen):
    shell = make()
    shell.run_line("ls missing")
    assert "\x1b[1;31mmyshell:\x1b[0m ls: missing" in screen.readouterr().err
    assert "\x1b" not in shell.last_failure.stderr


def test_ai_error_and_interrupt_while_waiting(screen):
    shell = make(RuntimeError("接続できません"))
    assert shell.run_line("ai x") == 1
    shell.model.answer = KeyboardInterrupt()
    assert shell.run_line("ai x") == 130
    out = screen.readouterr().out
    assert out.count("\x1b[?25l") == out.count("\x1b[?25h") == 2  # カーソルを戻す
    assert shell.running


# ---- ls / tree / view ----


@pytest.fixture
def files(home):
    (home / "docs").mkdir()
    (home / "docs" / "[red]x.txt").write_text("")
    (home / "big.txt").write_text("x" * 5300)
    (home / "code.py").write_text("def f():\n\n    return '[b]'\n\n\n")
    return home


def test_ls_on_screen(screen, files):
    assert make().run_line("ls") == 0
    out = screen.readouterr().out
    assert f"\x1b[1;34mdocs{os.sep}\x1b[0m" in out
    assert "5.2 KB" in out and "5,300" not in out


@pytest.mark.skipif(os.name == "nt", reason="実行権限とリンクはPOSIXのみ")
def test_colors_by_kind(screen, files):
    (files / "run.sh").write_text("")
    (files / "run.sh").chmod(0o755)
    (files / "good").symlink_to("docs")
    (files / "broken").symlink_to("nowhere")
    for command in ("ls", "tree"):
        make().run_line(command)
        out = screen.readouterr().out
        assert "\x1b[32mrun.sh\x1b[0m" in out
        assert "\x1b[36mgood\x1b[0m\x1b[2m -> docs" in out
        assert "\x1b[31mbroken\x1b[0m" in out


@pytest.mark.parametrize("command", ["ls", "tree", "view code.py", "view -n 1 code.py"])
def test_file_commands_are_plain_in_file(
    screen, files, command, monkeypatch, tmp_path_factory
):
    shell = make()
    output = tmp_path_factory.mktemp("result") / "out"  # 一覧に映らない場所
    assert shell.run_line(f"{command} > '{output}'") == 0
    written = output.read_text("utf-8")
    assert "\x1b" not in written and " KB" not in written
    assert ("5,300" in written) == (command == "ls")
    monkeypatch.setenv("NO_COLOR", "1")
    screen.readouterr()
    shell.run_line(command)
    assert screen.readouterr().out == written


def test_tree_on_screen_keeps_text(screen, files):
    make().run_line("tree")
    out = screen.readouterr().out
    assert "[red]x.txt" in out and "\x1b[2m└── \x1b[0m" in out


def test_view_on_screen_shows_all_lines(screen, files):
    make().run_line("view code.py")
    out = re.sub(r"\x1b\[[0-9;]*m", "", screen.readouterr().out)
    rows = [line.split() for line in out.splitlines()]
    assert [row[0] for row in rows] == ["1", "2", "3", "4", "5"]
    assert rows[2][1:] == ["return", "'[b]'"]
    make().run_line("view -n 1 code.py")
    assert "続きがあります" in screen.readouterr().out
    make().run_line("view big.txt")
    assert screen.readouterr().out.count("x") == 5300  # 長い行も欠けない


@pytest.mark.parametrize("text", ["a", "a\n", "a\n\n\n", "\n\na\n", "\n"])
def test_view_shows_the_same_number_of_lines(screen, home, monkeypatch, text):
    (home / "a.txt").write_text(text)
    make().run_line("view a.txt")
    decorated = screen.readouterr().out.splitlines()
    monkeypatch.setenv("NO_COLOR", "1")
    make().run_line("view a.txt")
    assert len(decorated) == len(screen.readouterr().out.splitlines())


def test_empty_results(screen, files):
    (files / "empty").write_text("")
    (files / "none").mkdir()
    for command in ("view empty", "ls none"):
        assert make().run_line(command) == 0
        assert screen.readouterr().out == ""


@pytest.mark.parametrize(
    "size, text",
    [(0, "0 B"), (1023, "1023 B"), (1024, "1.0 KB"), (1024**2 - 1, "1.0 MB"),
     (1024**3 * 5, "5.0 GB"), (1024**5, "1024.0 TB")],
)  # fmt: skip
def test_readable_size(size, text):
    assert filer._readable_size(size) == text
