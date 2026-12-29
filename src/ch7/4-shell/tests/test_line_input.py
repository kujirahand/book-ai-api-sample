"""履歴、別名、設定ファイル、プロンプトのテスト。"""

import os
import sys

import pytest

import line_editor
import my_shell
import prompt
from helpers import feed
from history import MAX_LINES, History
from my_shell import Shell

# ---- 履歴 ----


def test_history_is_saved_and_loaded(home, monkeypatch, capsys):
    path = str(home / "hist")
    feed(monkeypatch, "pwd", " secret", "", "help 日本語")
    Shell(history_path=path).loop()
    assert (home / "hist").read_text("utf-8") == "pwd\nhelp 日本語\n"

    feed(monkeypatch, "history")
    capsys.readouterr()
    shell = Shell(history_path=path)
    shell.loop()
    assert shell.history.lines == ["pwd", "help 日本語", "history"]
    assert "2  help 日本語" in capsys.readouterr().out


def test_history_keeps_latest_lines(home):
    path = home / "hist"
    path.write_text("".join(f"c{i}\n" for i in range(MAX_LINES + 5)))
    history = History(str(path))
    history.load()
    assert len(history.lines) == MAX_LINES and history.lines[0] == "c5"
    history.add("new")
    history.save("new")
    lines = path.read_text().splitlines()
    assert lines == history.lines
    assert len(lines) == MAX_LINES and lines[-1] == "new"


def test_two_shells_do_not_erase_each_other(home):
    first, second = History(str(home / "hist")), History(str(home / "hist"))
    first.load(), second.load()
    first.save("one")
    second.save("two")
    assert (home / "hist").read_text() == "one\ntwo\n"


@pytest.mark.skipif(os.name == "nt", reason="POSIXの権限")
def test_history_file_is_private(home):
    History(str(home / "hist")).save("x")
    assert (home / "hist").stat().st_mode & 0o077 == 0


def test_unusable_history_file_does_not_stop_shell(home, monkeypatch, capsys):
    (home / "hist").mkdir()
    feed(monkeypatch, "pwd", "pwd", "exit 0")
    shell = Shell(history_path=str(home / "hist"))
    assert shell.loop() == 0
    assert len(shell.history.lines) == 3
    assert capsys.readouterr().err.count("保存できません") == 1


# ---- 別名 ----


def test_alias(shell, home, capsys):
    (home / "my dir").mkdir()
    assert shell.run_line('alias ll="ls" go="cd \'my dir\'"') == 0
    assert shell.run_line("ll") == 0
    assert "my dir" in capsys.readouterr().out
    assert shell.run_line("go") == 0
    assert os.path.basename(os.getcwd()) == "my dir"
    assert "ll" in shell.command_names()


def test_alias_passes_arguments_and_refers_to_other_alias(shell, home, capsys):
    (home / "a.txt").write_text("1\n2\n")
    shell.run_line('alias v="view -n 1"')
    shell.run_line("alias vv=v")
    assert shell.run_line("vv a.txt") == 0
    out = capsys.readouterr().out
    assert "1  1" in out and "2  2" not in out


def test_alias_does_not_loop(shell, capsys):
    shell.run_line('alias pwd="pwd"')
    assert shell.run_line("pwd") == 0
    shell.run_line("alias a=b")
    shell.run_line("alias b=a")
    assert shell.run_line("a") == 127


def test_alias_listing_can_be_typed_back(shell, capsys):
    shell.run_line("""alias g="cd 'my dir'" """)
    capsys.readouterr()
    assert shell.run_line("alias") == 0
    listing = capsys.readouterr().out.strip()
    other = Shell()
    assert other.run_line(listing) == 0
    assert other.aliases == shell.aliases


@pytest.mark.parametrize("line", ["alias x", "alias =ls", "alias x=", "alias ll = ls"])
def test_bad_alias(shell, line):
    assert shell.run_line(line) != 0
    assert shell.aliases == {}


# ---- 設定ファイル ----


def test_config_runs_lines_and_continues_after_errors(shell, home, capsys):
    (home / "rc").write_text(
        '# 設定\n\nalias ll="ls"\nno-such-command-xyz\npwd "x\nalias p="pwd"\n', "utf-8"
    )
    shell.run_config(str(home / "rc"))
    assert set(shell.aliases) == {"ll", "p"}
    err = capsys.readouterr().err
    assert "4行目" in err and "5行目" in err
    assert shell.running and shell.last_status == 0
    assert shell.history.lines == []


def test_missing_or_unreadable_config(shell, home, capsys):
    shell.run_config(str(home / "missing"))
    assert capsys.readouterr().err == ""
    shell.run_config(str(home))  # フォルダは読めない
    assert "設定ファイル" in capsys.readouterr().err
    assert shell.running


def test_main_uses_files_in_home(home, monkeypatch, capsys):
    (home / ".myshellrc").write_text('alias here="pwd"\n')
    if not hasattr(sys.stdout, "reconfigure"):
        pytest.skip("標準出力を設定できない環境")
    feed(monkeypatch, "here", "exit 0")
    assert my_shell.main() == 0
    assert os.getcwd() in capsys.readouterr().out
    assert (home / ".myshell_history").read_text() == "here\nexit 0\n"


# ---- プロンプト ----


def test_prompt_shows_branch(shell, home):
    (home / "repo" / ".git").mkdir(parents=True)
    (home / "repo" / "src").mkdir()
    head = home / "repo" / ".git" / "HEAD"
    head.write_text("ref: refs/heads/feature/x\n")
    assert "(" not in shell.prompt()
    shell.run_line("cd repo")
    shell.run_line("cd src")
    assert shell.prompt() == f"myshell:~{os.sep}repo{os.sep}src (feature/x)$ "
    head.write_text("0123456789abcdef\n")
    assert prompt.git_branch(os.getcwd()) == "0123456"


def test_branch_of_worktree_and_broken_repository(home):
    (home / "real").mkdir()
    (home / "real" / "HEAD").write_text("ref: refs/heads/wt\n")
    (home / "tree").mkdir()
    (home / "tree" / ".git").write_text("gitdir: ../real\n")
    assert prompt.git_branch(str(home / "tree")) == "wt"
    (home / "tree" / ".git").write_bytes(b"\xff\xfe")
    assert prompt.git_branch(str(home / "tree")) is None


def test_color_is_only_for_screen(monkeypatch):
    monkeypatch.setattr(prompt, "_enable_windows_color", lambda: True)
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True, raising=False)
    assert prompt.use_color()
    monkeypatch.setenv("NO_COLOR", "1")
    assert not prompt.use_color()
    monkeypatch.delenv("NO_COLOR")
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False, raising=False)
    assert not prompt.use_color()


def test_status_stands_out():
    text = prompt.build("~", "main", 127, prompt.colored)
    assert "\033[1;31m[127]\033[0m" in text
    assert "[" not in prompt.build("~", None, 0, prompt.plain)


@pytest.mark.parametrize(
    "has_readline, is_libedit, last_line",
    [
        (True, True, "$ "),
        (True, False, "myshell:\001\033[36m\002~\001\033[0m\002$ "),
        (False, False, "myshell:\033[36m~\033[0m$ "),
    ],
)
def test_colored_prompt_for_each_environment(
    shell, monkeypatch, capsys, has_readline, is_libedit, last_line
):
    monkeypatch.setattr(prompt, "use_color", lambda: True)
    monkeypatch.setattr(line_editor, "install", lambda *args: has_readline)
    monkeypatch.setattr(line_editor, "IS_LIBEDIT", is_libedit)
    prompts = feed(monkeypatch)
    shell.loop()
    assert prompts == [last_line]
    out = capsys.readouterr().out
    assert out == ("myshell:\033[36m~\033[0m\n\n" if is_libedit else "\n")


def test_works_without_readline(home, monkeypatch, capsys):
    monkeypatch.setattr(line_editor, "readline", None)
    feed(monkeypatch, "pwd")
    assert Shell().loop() == 0
    assert os.getcwd() in capsys.readouterr().out
