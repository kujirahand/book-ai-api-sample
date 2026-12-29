import re
from pathlib import Path

import pytest

import improver
import my_shell
from completer import complete
from helpers import Confirm, FakeModel
from improver import FeatureFile, ImproveError, check, extract_code, find_risks
from my_shell import Shell

HELLO = '''def cmd_hello(args: list[str]) -> str:
    """hello [名前] : あいさつする"""
    return "こんにちは " + " ".join(args)'''


def make(code, confirm="y"):
    return Shell(confirm=Confirm(confirm), model=FakeModel(f"```python\n{code}\n```"))


def named(name, body="return ''"):
    return f"def cmd_{name}(args):\n    {body}"


def backups(path):
    folder = path.parent / "backup"
    return sorted(folder.iterdir()) if folder.exists() else []


# ---- 見本 ----


def test_now(shell, capsys):
    assert shell.run_line("now") == 0
    out = capsys.readouterr().out.strip()
    assert re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d", out)
    assert shell.run_line("now > t.txt") == 0


def test_real_features_file_can_be_loaded():
    path = Path(my_shell.__file__).with_name("features.py")
    assert "now" in FeatureFile(str(path)).load()  # 読むだけで、書き換えない


# ---- 追加 ----


def test_improve_adds_command_without_restart(home, features_path, capfd):
    before = features_path.read_bytes()
    shell = make(HELLO)
    assert shell.run_line("improve What's *new* | あいさつ") == 0
    out = capfd.readouterr().out
    assert HELLO in out and "追加しました: hello" in out
    assert "What's *new* | あいさつ" in shell.model.prompts[0]

    assert shell.run_line("hello 'a b' c") == 0
    assert capfd.readouterr().out == "こんにちは a b c\n"
    shell.run_line("help")
    assert "hello [名前] : あいさつする" in capfd.readouterr().out
    assert "hello " in complete("hel", shell.command_names())[1]
    assert shell.run_line("now") == 0

    [backup] = backups(features_path)
    assert backup.read_bytes() == before
    assert re.fullmatch(r"features_\d{8}_\d{6}_\d{6}\.py", backup.name)
    assert "hello" in Shell().features  # 次に起動したときも使える


def test_only_features_file_is_changed(home, features_path):
    others = features_path.parent / "my_shell.py"
    others.write_text("x = 1\n")
    make(HELLO).run_line("improve x")
    names = {p.name for p in features_path.parent.iterdir()}
    assert names == {"features.py", "my_shell.py", "backup"}
    assert others.read_text() == "x = 1\n"
    assert list(home.iterdir()) == []


@pytest.mark.parametrize("answer", ["n", "", "はい"])
def test_improve_needs_confirmation(home, features_path, answer, capsys):
    before = features_path.read_bytes()
    shell = make(HELLO, confirm=answer)
    assert shell.run_line("improve x") == 1
    assert HELLO in capsys.readouterr().out
    assert features_path.read_bytes() == before
    assert "hello" not in shell.features and backups(features_path) == []


@pytest.mark.parametrize("name", ["ls", "cd", "improve", "now", "myalias", "pytool"])
def test_existing_name_is_refused(home, features_path, monkeypatch, name):
    before = features_path.read_bytes()
    which = lambda n, *a: "/bin/pytool" if n == "pytool" else None  # noqa: E731
    monkeypatch.setattr(my_shell.shutil, "which", which)
    shell = make(named(name))
    shell.run_line("alias myalias=ls")
    assert shell.run_line("improve x") == 1
    assert shell.confirm.messages == []
    assert features_path.read_bytes() == before


# ---- 検査 ----


def test_check_returns_name():
    assert check(HELLO) == "hello"
    inner = "def helper(x):\n        return x\n    import json\n    return helper('')"
    assert check(named("a_1", inner)) == "a_1"


@pytest.mark.parametrize(
    "code",
    [
        "x = 1",
        "def hello(args):\n    return ''",
        named("a") + "\n\n" + named("b"),
        named("a", "def cmd_b(args):\n        pass\n    return ''"),
        "def outer(args):\n    def cmd_a(args):\n        pass",
        "import os\n" + named("a"),
        named("a") + "\nprint('動いてしまう')",
        "class X:\n    def cmd_a(self):\n        pass",
        "async " + named("a"),
        "@print\n" + named("a"),
        "def cmd_a():\n    pass",
        "def cmd_a(args, other):\n    pass",
        "def cmd_a(*args):\n    pass",
        "def cmd_a(args=print('動いてしまう')):\n    pass",
        "def cmd_a(args, *, x=1):\n    pass",
        named("Big"),
        named("日本"),
        named(""),
        named("a", "import requests"),
        named("a", "from numpy.linalg import norm"),
        named("a", "from . import my_shell"),
        named("a", "return ("),
        named("a", "x = '''\n# end improve: a\n'''"),
    ],
)
def test_check_refuses(home, features_path, code):
    with pytest.raises(ImproveError):
        check(code)
    before = features_path.read_bytes()
    shell = make(code)
    assert shell.run_line("improve x") == 1
    assert shell.confirm.messages == [] and features_path.read_bytes() == before


def test_extract_code():
    assert extract_code(HELLO) == HELLO
    assert extract_code(f"作りました。\n\n```python\n{HELLO}\n```\n説明") == HELLO
    for answer in ("", f"```\n{HELLO}\n```\n```\nx\n```", HELLO + "\x1b[2J"):
        with pytest.raises(improver.AIError):
            extract_code(answer)


@pytest.mark.parametrize(
    "body, risky",
    [
        ("import json; return json.dumps(args)", False),
        ("return open(args[0]).read().replace('a', 'b')", False),
        ("return open(args[0], 'rb').read()", False),
        ("import urllib.request", True),
        ("import subprocess", True),
        ("import os; os.remove(args[0])", True),
        ("from os import remove", True),
        ("open(args[0], 'w')", True),
        ("open(args[0], mode='r+')", True),
        ("from pathlib import Path; Path('x').open('a')", True),
        ("eval(args[0])", True),
    ],
)
def test_risks(body, risky):
    assert bool(find_risks(named("a", body))) == risky


def test_risk_is_shown_before_confirmation(home, capsys):
    shell = make(named("fetch_x", "import socket"), confirm="n")
    shell.run_line("improve x")
    assert "注意" in capsys.readouterr().out


# ---- 問題があれば元に戻す ----


def test_restores_when_result_is_broken(home, features_path, monkeypatch, capsys):
    before = features_path.read_bytes()
    monkeypatch.setattr(improver, "check", lambda code: "bad")
    monkeypatch.setattr(improver, "find_risks", lambda code: [])
    shell = make("def cmd_bad(args:\n    pass")
    assert shell.run_line("improve x") == 1
    assert "SyntaxError" in capsys.readouterr().err
    assert features_path.read_bytes() == before
    assert len(backups(features_path)) == 1
    assert shell.run_line("now") == 0


def test_restores_when_interrupted(features_path, monkeypatch):
    before = features_path.read_bytes()
    file = FeatureFile(str(features_path))

    def interrupted():
        raise KeyboardInterrupt

    monkeypatch.setattr(file, "load", interrupted)
    with pytest.raises(KeyboardInterrupt):
        file.add(HELLO)
    assert features_path.read_bytes() == before


def test_broken_features_file_does_not_stop_shell(home, features_path, capsys):
    for text in ("def broken(", "raise SystemExit(3)"):
        features_path.write_text(text)
        shell = Shell()
        assert "features.py" in capsys.readouterr().err
        assert shell.run_line("pwd") == 0


@pytest.mark.parametrize("body", ["raise ValueError('だめ')", "import sys; sys.exit(0)"])
def test_failing_feature_does_not_stop_shell(home, body):
    shell = make(named("fail_x", body))
    shell.run_line("improve x")
    assert shell.run_line("fail_x") == 1
    assert shell.running and shell.last_failure.line == "fail_x"


# ---- undo ----


def test_undo_removes_in_reverse_order(home, features_path, capsys):
    before = features_path.read_bytes()
    make(HELLO).run_line("improve x")
    make(named("second")).run_line("improve x")
    shell = Shell(confirm=Confirm("y"))
    capsys.readouterr()
    assert shell.run_line("undo") == 0
    assert "取り消しました: second" in capsys.readouterr().out
    assert "second" not in shell.features and "hello" in shell.features
    assert shell.run_line("undo") == 0
    assert features_path.read_bytes() == before
    assert len(backups(features_path)) == 4
    assert shell.run_line("undo") == 1  # 見本のnowは取り消さない
    assert "now" in shell.features


def test_undo_needs_confirmation(home, features_path):
    make(HELLO).run_line("improve x")
    before = features_path.read_bytes()
    shell = Shell(confirm=Confirm("n"))
    assert shell.run_line("undo") == 1
    assert "hello" in shell.confirm.messages[0]
    assert features_path.read_bytes() == before and "hello" in shell.features


def test_undo_keeps_code_written_by_hand(home, features_path):
    make(HELLO).run_line("improve x")
    with open(features_path, "a", encoding="utf-8") as f:
        f.write("\n\n" + named("mine") + "\n")
    shell = Shell(confirm=Confirm("y"))
    assert shell.run_line("undo") == 0
    assert set(shell.features) == {"now", "mine"}


@pytest.mark.parametrize("line", ["improve", "undo x", "undo | sort", "ls | improve x"])
def test_usage(home, line):
    shell = make(HELLO)
    assert shell.run_line(line) == 2
    assert shell.model.prompts == []
