import os

import pytest

import ai_helper
from ai_helper import AIError, extract_command, find_warnings
from helpers import Confirm, FakeModel
from my_shell import Shell
from parser import parse


def make(answer, confirm="y"):
    return Shell(confirm=Confirm(confirm), model=FakeModel(answer))


# ---- 返答からコマンドを取り出す ----


@pytest.mark.parametrize(
    "answer, expected",
    [
        ("ls", "ls"),
        ("  ls *.txt \n", "ls *.txt"),
        ("```\nls\n```", "ls"),
        ("```sh\nls | head\n```", "ls | head"),
        ("```ls```", "ls"),
        ("`ls`", "ls"),
        ("$ ls", "ls"),
        ("```console\n$ ls\n```", "ls"),
        ("次のコマンドです。\n\n```bash\n# 一覧\nls\n```\n一覧を表示します。", "ls"),
        ("`tree -L 2` を使います。", "tree -L 2"),
        ("echo $HOME", "echo $HOME"),
    ],
)
def test_extract_command(answer, expected):
    assert extract_command(answer) == expected


@pytest.mark.parametrize(
    "answer",
    ["", "```\n```", "ls\npwd", "```\nls\nrm x\n```", "```\nls\n```\n```\npwd\n```",
     "ls \x1b[8mrm x", "ls \u202egnp.exe"],
)  # fmt: skip
def test_extract_command_refuses(answer):
    with pytest.raises(AIError):
        extract_command(answer)


# ---- 注意 ----


@pytest.mark.parametrize(
    "command, words",
    [
        ("ls", []),
        ("ls | sort >> log.txt", []),
        ("cp a b", []),
        ("docker run --rm x", []),
        ("echo form", []),
        ("rm a", ["削除"]),
        ("/bin/rm -rf a", ["削除"]),
        ("find . -name x | xargs rm", ["削除"]),
        ("find . -delete", ["削除"]),
        ("sh -c 'rm -rf x'", ["削除"]),
        ("ls > a.txt", ["上書き"]),
        ("ls | tee a.txt", ["上書き"]),
        ("/bin/cp a b", ["上書き"]),
        ("sed -i s/a/b/ x", ["上書き"]),
        ("sh -c 'ls > x'", ["上書き"]),
        ("mkdir a && cd a", ["&&"]),
        ("ls > a && rm b", ["削除", "上書き", "&&"]),
    ],
)
def test_warnings(command, words):
    warnings = find_warnings(parse(command, {}))
    assert len(warnings) == len(words)
    assert all(word in text for word, text in zip(words, warnings))


def test_warnings_see_through_aliases(home, capsys):
    shell = make("clean", confirm="n")
    shell.run_line('alias clean="rm x"')
    shell.run_line("ai 掃除して")
    assert "注意: ファイルなどを削除" in capsys.readouterr().out


# ---- ai ----


def test_ai_runs_only_after_confirmation(home, capsys):
    for answer in ("n", "", "はい"):
        shell = make("mkdir made", confirm=answer)
        assert shell.run_line("ai フォルダを作って") == 1
        assert "提案: mkdir made" in capsys.readouterr().out
        assert not (home / "made").exists()
    shell = make("```\nmkdir made\n```", confirm="yes")
    assert shell.run_line("ai フォルダを作って") == 0
    assert (home / "made").is_dir()
    assert shell.history.lines == ["mkdir made"]


def test_ai_sends_context_but_not_failure(home):
    shell = make("ls")
    shell.run_line("no-such-secret-command")
    shell.run_line("ai 一覧を見たい")
    [prompt] = shell.model.prompts
    assert "一覧を見たい" in prompt and os.getcwd() in prompt
    assert ai_helper.platform.system() in prompt and "tree [-L" in prompt
    assert "no-such-secret-command" not in prompt


@pytest.mark.parametrize("text", ["What's this?", "*.txt を数えて | $X && 'a", "a  b"])
def test_ai_passes_text_as_is(home, text):
    (home / "a.txt").write_text("")
    shell = make("ls")
    assert shell.run_line(f"ai {text}") == 0
    assert f"やりたいこと: {text}\n" in shell.model.prompts[0]


def test_suggested_rm_still_asks(home):
    (home / "a.txt").write_text("")
    shell = make("rm a.txt")
    answers = iter(["y", "n"])
    shell.confirm = lambda message: next(answers)
    assert shell.run_line("ai 消して") == 1
    assert (home / "a.txt").exists()


@pytest.mark.parametrize("answer", ["ls; pwd", "ai もう一度", "why", "ls | cd x"])
def test_unusable_suggestion_is_shown_but_not_run(home, answer, capsys):
    shell = make(answer)
    assert shell.run_line("ai x") == 1
    assert f"提案: {answer}" in capsys.readouterr().out
    assert shell.confirm.messages == [] and len(shell.model.prompts) == 1


def test_failure_of_suggested_command_can_be_explained(home):
    shell = make("ls missing")
    assert shell.run_line("ai x") == 1
    assert shell.last_failure.line == "ls missing"
    assert "missing" in shell.last_failure.stderr


# ---- why ----


def test_why_explains_without_running(home, capsys):
    shell = make("mkdir made\x1b[2J\nと入力します。")
    shell.run_line("view made")
    failure = shell.last_failure
    assert shell.run_line("why") == 0
    out = capsys.readouterr().out
    assert "mkdir made[2J\nと入力します。" in out and "\x1b" not in out
    assert not (home / "made").exists()
    assert shell.confirm.messages == [] and shell.last_failure is failure
    [prompt] = shell.model.prompts
    assert "view made" in prompt and "終了コード: 1" in prompt and "見つかりません" in prompt


def test_why_without_failure_does_not_call_ai(home, capsys):
    shell = make("x")
    assert shell.run_line("why") == 0
    assert "ありません" in capsys.readouterr().out
    assert shell.model.prompts == []


def test_only_last_2000_characters_are_sent():
    model = FakeModel("説明")
    ai_helper.explain(model, "x", 1, "A" + "B" * 2000, "")
    assert "B" * 2000 in model.prompts[0] and "AB" not in model.prompts[0]


# ---- 失敗しても動き続ける ----


@pytest.mark.parametrize("answer", [RuntimeError("接続できません"), "", "a\nb"])
def test_ai_failure_keeps_shell_running(home, answer, capsys):
    shell = make(answer)
    shell.run_line("ls missing")
    failure = shell.last_failure
    assert shell.run_line("ai x") == 1
    assert "AIを利用できませんでした" in capsys.readouterr().err
    assert shell.running and shell.last_failure is failure  # whyの対象は変わらない
    assert shell.run_line("pwd") == 0


def test_missing_api_key_is_reported(home, monkeypatch, capsys):
    monkeypatch.undo()  # create_modelの差し替えをやめる。作るだけで通信はしない
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.chdir(home)
    assert Shell().run_line("ai x") == 1
    assert "AIを利用できませんでした" in capsys.readouterr().err


def test_ctrl_c_while_waiting(home):
    shell = make(KeyboardInterrupt())
    assert shell.run_line("ai x") == 130
    assert shell.running


@pytest.mark.parametrize("line", ["ai", "why x", "why | sort", "ls | ai x"])
def test_usage(home, line):
    shell = make("ls")
    assert shell.run_line(line) == 2
    assert shell.model.prompts == []
