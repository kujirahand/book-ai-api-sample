import os

import pytest

from completer import complete
from line_editor import fit_to_text
from parser import expand_word, parse

COMMANDS = ["cd", "help", "history"]
posix_only = pytest.mark.skipif(os.name == "nt", reason="エスケープはPOSIXのみ")


@pytest.fixture
def work(home, monkeypatch):
    monkeypatch.setenv("PATH", str(home / "bin"))
    (home / "bin").mkdir()
    (home / "docs" / "my notes").mkdir(parents=True)
    (home / "docs" / "memo.txt").write_text("")
    (home / "docs" / "my notes" / "a b.txt").write_text("")
    (home / "data.txt").write_text("")
    (home / ".hidden").write_text("")
    return home


def texts(line):
    return complete(line, COMMANDS)[1]


def test_first_word_completes_commands(work):
    assert texts("h") == ["help ", "history "]
    assert texts("  hel") == ["help "]
    assert texts("") == ["cd ", "help ", "history "]
    assert texts("zzz") == []


@posix_only
def test_first_word_completes_external_commands(work):
    (work / "bin" / "hexec").write_text("")
    (work / "bin" / "hexec").chmod(0o755)
    (work / "bin" / "hdata").write_text("")
    (work / "bin" / "hdata").chmod(0o644)
    assert texts("h") == ["help ", "hexec ", "history "]


def test_other_words_complete_paths(work):
    assert texts("ls d") == ["data.txt ", "docs" + os.sep]
    assert texts("help h") == []
    assert texts("ls ") == ["bin" + os.sep, "data.txt ", "docs" + os.sep]
    assert texts("ls .h") == [".hidden "]
    assert texts(f"ls docs{os.sep}me") == [f"docs{os.sep}memo.txt "]
    assert texts(f"ls ~{os.sep}da") == [f"~{os.sep}data.txt "]
    assert texts(f"ls missing{os.sep}x") == []


def test_first_word_with_separator_completes_paths(work):
    assert texts(f"docs{os.sep}me") == [f"docs{os.sep}memo.txt "]


def test_start_is_beginning_of_word(work):
    assert complete("ls da", COMMANDS)[0] == 3
    assert complete('ls "docs/my n', COMMANDS)[0] == 3
    assert complete("ls ", COMMANDS)[0] == 3


@posix_only
@pytest.mark.parametrize(
    "line, expected",
    [
        ("ls docs/my", "docs/my\\ notes/"),
        ("ls docs/my\\ n", "docs/my\\ notes/"),
        ('ls "docs/my n', '"docs/my notes/'),
        ("ls 'docs/my n", "'docs/my notes/"),
        ('ls docs/"my n', 'docs/"my notes/'),
        ('ls "docs"/my', '"docs"/my\\ notes/'),
        ("ls docs/my\\ notes/a", "docs/my\\ notes/a\\ b.txt "),
        ('ls "docs/my notes/a', '"docs/my notes/a b.txt" '),
    ],
)
def test_names_with_spaces(work, line, expected):
    assert texts(line) == [expected]


@posix_only
@pytest.mark.parametrize("name", ["a'b", 'q"r', "x\\y", "p|q", "$HOME", "s*t", "日 本"])
@pytest.mark.parametrize("opening", ["", '"', "'"])
def test_completed_word_is_read_back_as_the_same_name(work, name, opening):
    (work / "only").mkdir()
    (work / "only" / name).write_text("")
    found = texts(f"ls {opening}only/")
    if opening == "'" and "'" in name:
        assert found == []
    else:
        [pipeline] = parse("ls " + found[0], {})
        assert expand_word(pipeline.commands[0][1]) == [f"only/{name}"]


def test_fit_to_text_removes_what_readline_keeps():
    line = 'ls "docs/my n'
    assert fit_to_text(line, "n", 3, ['"docs/my notes/']) == ["notes/"]
    assert fit_to_text("ls|he", "ls|he", 3, ["help "]) == ["ls|help "]
    assert fit_to_text("ls da", "da", 3, ["data.txt "]) == ["data.txt "]


def test_word_after_operator(work):
    assert texts("ls | hel") == ["help "]
    assert texts("ls|hel") == ["help "]
    assert texts("ls && hel") == ["help "]
    assert texts("ls > da") == ["data.txt "]
    assert texts('ls "|" da') == ["data.txt "]
    assert complete("ls|hel", COMMANDS)[0] == 3


@posix_only
def test_quoted_tilde_is_not_home(work):
    assert texts('ls "~/da') == []
    (work / "~x").write_text("")
    assert texts("ls \\~") == ["\\~x "]
