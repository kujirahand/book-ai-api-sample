"""「|」「>」「&&」でつないだ実行のテスト。"""

import os
import time

import pytest

import my_shell
from helpers import Confirm, feed, python
from my_shell import Shell

UPPER = python("import sys; sys.stdout.write(sys.stdin.read().upper())")


@pytest.fixture
def work(home):
    (home / "a.txt").write_text("alpha\n")
    (home / "b.txt").write_text("beta\n")
    return home


def out(code):
    return python(f"print({code!r})")


# ---- | ----


def test_pipe_between_external_commands(shell, capfd):
    assert shell.run_line(f"{out('abc')} | {UPPER} | {UPPER}") == 0
    assert capfd.readouterr().out.strip() == "ABC"


def test_pipe_from_shell_commands(shell, work, capfd):
    assert shell.run_line(f"ls | {UPPER}") == 0
    assert "A.TXT" in capfd.readouterr().out
    assert shell.run_line(f"tree | {UPPER}") == 0
    assert "B.TXT" in capfd.readouterr().out
    assert shell.run_line(f"pwd | {UPPER}") == 0
    assert capfd.readouterr().out.strip() == os.getcwd().upper()


def test_pipe_into_shell_command(shell, work, capfd):
    assert shell.run_line(f"{out('ignored')} | view a.txt") == 0
    captured = capfd.readouterr().out
    assert "alpha" in captured and "ignored" not in captured


def test_pipe_uses_last_status(shell, capfd):
    # 入力を読まずに終わると、前のコマンドのエラーが記録に混ざることがある
    code = "import sys; sys.stdin.read(); sys.stderr.write('oops'); sys.exit(3)"
    fail = python(code)
    assert shell.run_line(f"{out('x')} | {fail} | {UPPER}") == 0
    assert shell.run_line(f"{out('x')} | {fail}") == 3
    assert shell.last_failure.stderr == "oops"
    assert shell.run_line(f"ls missing | {UPPER}") == 0
    assert shell.run_line(f"{out('x')} | ls missing") == 1


def test_large_data_and_early_exit(shell, capfd):
    big = python("print('x' * 1000000)")
    count = python("import sys; print(len(sys.stdin.read()))")
    assert shell.run_line(f"{big} | {count}") == 0
    assert capfd.readouterr().out.strip() == "1000001"
    # 後のコマンドが読まずに終わっても、前のコマンドで止まらない
    forever = python("while True: print('y')")
    started = time.monotonic()
    assert shell.run_line(f"{forever} | {python('pass')}") == 0
    assert time.monotonic() - started < 20


def test_shell_result_larger_than_pipe_buffer(shell, work, capfd):
    (work / "big.txt").write_text("x" * 300000)
    count = python("import sys; print(len(sys.stdin.read()) > 300000)")
    assert shell.run_line(f"view big.txt | {count}") == 0
    assert capfd.readouterr().out.strip() == "True"
    assert shell.run_line(f"view big.txt | {python('pass')}") == 0


def test_missing_command_in_pipe_runs_nothing(work, capfd):
    shell = Shell(confirm=Confirm())
    assert shell.run_line("rm a.txt | no-such-command-xyz") == 127
    assert shell.run_line("no-such-command-xyz > b.txt") == 127
    assert (work / "a.txt").exists()
    assert (work / "b.txt").read_text() == "beta\n"
    assert shell.confirm.messages == []


# ---- > と >> ----


def test_write_and_append(shell, work, capfd):
    assert shell.run_line(f"{out('one')} > new.txt") == 0
    assert shell.run_line(f"{out('two')} >> new.txt") == 0
    assert (work / "new.txt").read_text().split() == ["one", "two"]
    assert shell.run_line(f"{out('abc')} | {UPPER} > up.txt") == 0
    assert (work / "up.txt").read_text().strip() == "ABC"
    assert capfd.readouterr().out == ""


def test_write_result_of_shell_commands(shell, work, capfd):
    for command in ("ls", "tree", "help"):
        assert shell.run_line(f"{command} >> list.txt") == 0
    text = (work / "list.txt").read_text("utf-8")
    assert "a.txt" in text and "└── " in text and "組み込みコマンド" in text
    assert capfd.readouterr().out == ""


@pytest.mark.parametrize("command", [out("new"), "ls"])
def test_overwrite_needs_confirmation(work, command, capfd):
    shell = Shell(confirm=Confirm("n"))
    assert shell.run_line(f"{command} > a.txt") == 1
    assert (work / "a.txt").read_text() == "alpha\n"
    assert "a.txt" in shell.confirm.messages[0]

    shell = Shell(confirm=Confirm("yes"))
    assert shell.run_line(f"{command} > a.txt") == 0
    assert "alpha" not in (work / "a.txt").read_text()


def test_append_and_devnull_need_no_confirmation(work):
    shell = Shell(confirm=Confirm("n"))
    assert shell.run_line(f"{out('x')} >> a.txt") == 0
    assert shell.run_line(f"{out('x')} > {os.devnull}") == 0
    assert shell.run_line(f"ls > {os.devnull}") == 0
    assert shell.confirm.messages == []


def test_failed_shell_command_keeps_file(work):
    shell = Shell(confirm=Confirm())
    assert shell.run_line("view missing > a.txt") == 1
    assert (work / "a.txt").read_text() == "alpha\n"
    assert shell.run_line("view a.txt > a.txt") == 0
    assert "1  alpha" in (work / "a.txt").read_text()


def test_unwritable_target_does_not_run_command(work, capfd):
    shell = Shell(confirm=Confirm())
    (work / "dir").mkdir()
    for target in ("dir", "missing/x"):
        assert shell.run_line(f"rm a.txt > {target}") == 1
    assert (work / "a.txt").exists()


# ---- && ----


def test_and_runs_next_only_after_success(shell, work, capfd):
    assert shell.run_line("mkdir d && cd d && pwd") == 0
    assert capfd.readouterr().out.strip().endswith(f"{os.sep}d")
    shell.run_line("cd ..")
    assert shell.run_line("ls missing && mkdir e") == 1
    assert not (work / "e").exists()
    assert shell.run_line("cp a.txt c.txt && ls c*") == 0
    assert "c.txt" in capfd.readouterr().out


def test_exit_stops_the_rest(shell, work):
    assert shell.run_line("exit 0 && mkdir d") == 0
    assert not shell.running and not (work / "d").exists()


# ---- 誤りがあれば何も実行しない ----


@pytest.mark.parametrize(
    "rest", ["&&", "&& ls |", "&& ls > ", "&& 'x", "&& ls $NO_SUCH_VAR", "; ls",
             "&& cd / | ls", "&& ls | exit", "&& cd / > f"]
)  # fmt: skip
def test_nothing_runs_when_line_has_an_error(shell, work, rest, capfd):
    assert shell.run_line(f"mkdir made {rest}") == 2
    assert not (work / "made").exists()
    assert shell.running and capfd.readouterr().err


# ---- 複数のファイル ----


def test_rm_shows_all_targets_and_asks_once(work, capfd):
    (work / "dir").mkdir()
    (work / "dir" / "x.txt").write_text("")
    shell = Shell(confirm=Confirm("n"))
    assert shell.run_line("rm *.txt dir") == 1
    [message] = shell.confirm.messages
    assert all(name in message for name in ("a.txt", "b.txt", "dir", "3件"))
    assert (work / "a.txt").exists() and (work / "dir").exists()

    shell = Shell(confirm=Confirm("y"))
    assert shell.run_line("rm *.txt dir dir/x.txt") == 0
    assert list(work.iterdir()) == []


def test_question_with_many_lines_is_split(work, monkeypatch, capsys):
    prompts = feed(monkeypatch, "n")
    assert Shell().run_line("rm *.txt") == 1
    assert "a.txt" in capsys.readouterr().out
    assert "\n" not in prompts[0] and "2件" in prompts[0]


def test_rm_checks_all_before_asking(work):
    shell = Shell(confirm=Confirm())
    assert shell.run_line("rm a.txt missing") == 1
    assert (work / "a.txt").exists() and shell.confirm.messages == []


@pytest.mark.parametrize("name", ["cp", "mv"])
def test_cp_and_mv_many_files(shell, work, name):
    (work / "d").mkdir()
    assert shell.run_line(f"{name} *.txt d") == 0
    assert sorted(os.listdir(work / "d")) == ["a.txt", "b.txt"]
    assert (work / "a.txt").exists() == (name == "cp")


@pytest.mark.parametrize("name", ["cp", "mv"])
def test_cp_and_mv_change_nothing_on_conflict(shell, work, name):
    (work / "d").mkdir()
    (work / "e").mkdir()
    (work / "e" / "a.txt").write_text("other")
    (work / "d" / "b.txt").write_text("keep")
    assert shell.run_line(f"{name} a.txt b.txt d") == 1
    assert shell.run_line(f"{name} a.txt b.txt new") == 1
    assert shell.run_line(f"{name} a.txt e/a.txt d") == 1
    assert os.listdir(work / "d") == ["b.txt"]
    assert (work / "d" / "b.txt").read_text() == "keep"
    assert (work / "a.txt").exists()


def test_alias_with_operators(shell, work, capfd):
    shell.run_line(f"alias big={my_shell.shlex.quote('ls | ' + UPPER)}")
    assert shell.run_line("big") == 0
    assert "A.TXT" in capfd.readouterr().out


def test_broken_builtin_in_pipe_stops_processes(shell, capfd):
    def broken(args):
        raise RuntimeError("bug")

    shell.builtins["broken"] = (broken, "broken", "")
    wait = python("import time; time.sleep(60)")
    started = time.monotonic()
    assert shell.run_line(f"{wait} | broken") == 1
    assert time.monotonic() - started < 20


def test_text_survives_encoding_without_japanese(shell, work, monkeypatch, capfd):
    """英語版のWindowsのような、日本語を表せない文字コードでも化けない。"""
    monkeypatch.setattr(my_shell, "_encoding", lambda: "cp1252")
    assert shell.run_line("tree > tree.txt") == 0
    assert "└── " in (work / "tree.txt").read_text("utf-8")
    shell.run_line("view missing")
    assert "見つかりません" in shell.last_failure.stderr
    assert shell.run_line(f"tree | {UPPER}") == 0  # 表せない文字でも失敗しない


def test_split_characters_in_stderr_are_recorded(shell, monkeypatch, capfd):
    monkeypatch.setattr(my_shell, "_encoding", lambda: "utf-8")
    code = (
        "import sys, time; e = sys.stderr.buffer\n"
        "for b in 'あい'.encode(): e.write(bytes([b])); e.flush(); time.sleep(0.02)\n"
        "sys.exit(1)"
    )
    shell.run_line(python(code))
    assert shell.last_failure.stderr == "あい"
