import os
import sys

import pytest

import my_shell
from helpers import feed, python
from my_shell import Shell


# ---- プロンプト ----


def test_prompt_shows_folder_and_failed_status(shell, home):
    (home / "work").mkdir()
    assert shell.prompt() == "myshell:~$ "
    shell.run_line("cd work")
    assert shell.prompt() == f"myshell:~{os.sep}work$ "
    shell.run_line("no-such-command-xyz")
    assert shell.prompt() == f"myshell:~{os.sep}work [127]$ "
    shell.run_line("cd")
    assert shell.prompt() == "myshell:~$ "


def test_prompt_outside_home_is_not_shortened(shell, home, monkeypatch):
    (home / "me").mkdir()
    (home / "me2").mkdir()
    monkeypatch.setenv("HOME", str(home / "me"))
    monkeypatch.setenv("USERPROFILE", str(home / "me"))
    shell.run_line("cd me2")
    assert shell.prompt() == f"myshell:{os.getcwd()}$ "


@pytest.mark.skipif(os.name == "nt", reason="使用中のフォルダは削除できない")
def test_prompt_survives_deleted_folder(shell, home):
    (home / "gone").mkdir()
    shell.run_line("cd gone")
    (home / "gone").rmdir()
    assert shell.prompt() == "myshell:?$ "
    assert shell.run_line("pwd") == 1


# ---- 組み込みコマンド ----


def test_cd_and_pwd(shell, home, capsys):
    (home / "my work").mkdir()
    assert shell.run_line('cd "my work"') == 0
    assert shell.run_line("pwd") == 0
    assert capsys.readouterr().out.strip() == os.path.realpath(home / "my work")
    assert shell.run_line("cd ~") == 0
    assert os.getcwd() == os.path.realpath(home)


def test_cd_failure(shell, capsys):
    before = os.getcwd()
    assert shell.run_line("cd missing") == 1
    assert "missing" in capsys.readouterr().err
    assert os.getcwd() == before


def test_help_lists_all_builtins(shell, capsys):
    assert shell.run_line("help") == 0
    out = capsys.readouterr().out
    assert {"cd", "pwd", "history", "alias", "help", "exit"} <= set(shell.builtins)
    assert all(f"  {name}" in out for name in shell.builtins)


@pytest.mark.parametrize("line, status", [("exit", 0), ("exit 3", 3)])
def test_exit(shell, line, status):
    assert shell.run_line(line) == status
    assert not shell.running


@pytest.mark.parametrize("line", ["exit abc", "exit 256", "exit 1 2"])
def test_exit_with_bad_argument_does_not_exit(shell, line):
    assert shell.run_line(line) == 2
    assert shell.running


# ---- 外部コマンド ----


def test_external_command_output_and_status(shell, capfd):
    assert shell.run_line(python("print(123)")) == 0
    assert capfd.readouterr().out.strip() == "123"
    assert shell.run_line(python("raise SystemExit(5)")) == 5


def test_quoted_argument_is_one_argument(shell, capfd):
    code = "import sys; print(sys.argv[1:])"
    assert shell.run_line(python(code) + " \"a b\" 'c  d' e") == 0
    assert capfd.readouterr().out.strip() == "['a b', 'c  d', 'e']"


def test_command_not_found(shell, capsys):
    assert shell.run_line("no-such-command-xyz") == 127
    assert "no-such-command-xyz" in capsys.readouterr().err


@pytest.mark.skipif(os.name == "nt", reason="実行権限とシグナルはPOSIXのみ")
def test_posix_statuses(shell, home):
    (home / "data.txt").write_text("x")
    assert shell.run_line("./data.txt") == 126
    kill = "import os, signal; os.kill(os.getpid(), signal.SIGTERM)"
    assert shell.run_line(python(kill)) == 143


# ---- 失敗の記録 ----


def test_failure_records_line_status_and_stderr(shell, capsys):
    line = python("import sys; sys.stderr.write('boom'); sys.exit(4)")
    assert shell.run_line(line) == 4
    assert capsys.readouterr().err == "boom"
    failure = shell.last_failure
    assert (failure.line, failure.status, failure.stderr) == (line, 4, "boom")

    # 成功しても、最後に失敗したコマンドの情報は残る
    assert shell.run_line("pwd") == 0
    assert shell.last_failure is failure


def test_failure_records_shell_errors_separately(shell):
    shell.run_line("no-such-command-xyz")
    shell.run_line("cd missing")
    assert "missing" in shell.last_failure.stderr
    assert "no-such" not in shell.last_failure.stderr


def test_large_stderr_keeps_only_the_tail(shell, capsys):
    code = "import sys; sys.stderr.write('x' * 200000 + 'END'); sys.exit(1)"
    shell.run_line(python(code))
    assert len(shell.last_failure.stderr) == my_shell.MAX_STDERR_CHARS
    assert shell.last_failure.stderr.endswith("END")


# ---- 止まらないこと ----


def test_unclosed_quote_is_an_error(shell, capsys):
    assert shell.run_line('pwd "abc') == 2
    captured = capsys.readouterr()
    assert captured.out == "" and captured.err


def test_blank_line_keeps_status(shell):
    shell.run_line("no-such-command-xyz")
    assert shell.run_line("   ") == 127


@pytest.mark.parametrize(
    "error, status", [(RuntimeError("bug"), 1), (KeyboardInterrupt(), 130)]
)
def test_exception_in_command_does_not_escape(shell, error, status):
    def broken(args):
        raise error

    shell.builtins["broken"] = (broken, "broken", "")
    assert shell.run_line("broken") == status
    assert shell.running


# ---- 入力のループ ----


def test_loop_continues_after_ctrl_c_and_ends_with_ctrl_d(shell, monkeypatch, capsys):
    prompts = feed(monkeypatch, KeyboardInterrupt(), "pwd")
    assert shell.loop() == 0
    assert len(prompts) == 3
    assert os.getcwd() in capsys.readouterr().out


def test_loop_records_history_and_returns_exit_status(shell, monkeypatch, capsys):
    prompts = feed(monkeypatch, "pwd", "  ", "history", "exit 7", "pwd")
    assert shell.loop() == 7
    assert len(prompts) == 4
    assert shell.history.lines == ["pwd", "history", "exit 7"]
    assert "1  pwd" in capsys.readouterr().out


def test_confirm_can_be_replaced(home):
    assert Shell(confirm=lambda message: "yes").confirm("?") == "yes"
