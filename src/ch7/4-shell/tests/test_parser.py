import os

import pytest

from parser import ParseError, expand_word, parse

ENV = {"HOME": "/home/me", "SPACE": "a b", "STAR": "*", "EMPTY": ""}
posix_only = pytest.mark.skipif(os.name == "nt", reason="エスケープはPOSIXのみ")


def simple(line, aliases=None):
    """[[コマンドの引数, ...], ...], 書き込み先, 追記か を、Pipelineごとに返す。"""
    return [
        (
            [[a for word in c for a in expand_word(word)] for c in p.commands],
            p.output and expand_word(p.output)[0],
            p.append,
        )
        for p in parse(line, ENV, aliases)
    ]


def args(line):
    [([command], output, append)] = simple(line)
    assert output is None and not append
    return command


@pytest.fixture(autouse=True)
def empty_folder(home):
    return home


def test_blank():
    assert parse("", ENV) == parse("   ", ENV) == []


@pytest.mark.parametrize("line", ["a x | b > f && c >> g", "a x|b>f&&c>>g"])
def test_operators(line):
    assert simple(line) == [
        ([["a", "x"], ["b"]], "f", False),
        ([["c"]], "g", True),
    ]


def test_redirect_can_be_in_the_middle():
    assert simple("echo > f hello") == [([["echo", "hello"]], "f", False)]


# ---- 引用符 ----


@pytest.mark.parametrize("quote", ['"', "'"])
@pytest.mark.parametrize(
    "text", ["|", ">", ">>", "&&", "*", "?", "$HOME", "~", ";", "a | b > c", "`x`", "$(x)"]
)
def test_quoted_symbols_are_plain_text(empty_folder, quote, text):
    (empty_folder / "x").write_text("")  # * や ? が展開されれば一致する
    assert args(f"echo {quote}{text}{quote}") == ["echo", text]


@pytest.mark.parametrize(
    "line, expected",
    [
        ("a 'b c' \"d  e\"", ["a", "b c", "d  e"]),
        ("a x'|'y", ["a", "x|y"]),
        ("a ''", ["a", ""]),
        ("a \"it's\"", ["a", "it's"]),
        ("a # b", ["a", "#", "b"]),
    ],
)
def test_quotes(line, expected):
    assert args(line) == expected


@posix_only
@pytest.mark.parametrize(
    "line, expected",
    [
        (r"a b\ c", "b c"),
        (r"a \|", "|"),
        (r"a \$HOME", "$HOME"),
        (r"a \*", "*"),
        (r'a "\"x\\y\n"', '"x\\y\\n'),
        (r"a '\'", "\\"),
    ],
)
def test_backslash(line, expected):
    assert args(line) == ["a", expected]


# ---- 誤った書き方 ----


@pytest.mark.parametrize(
    "line",
    [
        "| a", "a |", "a | | b", "a || b",
        "&& a", "a &&", "a && && b", "a &", "a & b", "a &&& b",
        "a >", "> f", "a >> ", "a > | b", "a > f > g", "a > f | b", "a >>> f",
        "a > *.txt", "a > ''", "a > f && ", "a && > f",
        "a ; b", "a < f", "a 2> f", "a 2>&1", "a &> f",
        "a 'b", 'a "b', "a $(b)", "a `b`",
        "a $NO_SUCH", "a ${NO_SUCH}", "a ${}", "a ${b c}",
    ],
)  # fmt: skip
def test_syntax_errors(line):
    with pytest.raises(ParseError):
        parse(line, ENV)


@posix_only
def test_trailing_backslash_is_an_error():
    with pytest.raises(ParseError):
        parse("a \\", ENV)


# ---- 環境変数 ----


def test_variables():
    assert args("a $HOME $HOME/x ${HOME}y") == [
        "a", "/home/me", "/home/me/x", "/home/mey",
    ]  # fmt: skip
    assert args("a $ x$") == ["a", "$", "x$"]


def test_variable_value_is_plain_text(empty_folder):
    (empty_folder / "x").write_text("")
    assert args("a $SPACE $STAR") == ["a", "a b", "*"]
    assert args("a $EMPTY") == ["a", ""]


# ---- ファイル名の展開 ----


def test_wildcards(empty_folder):
    for name in ("a1.txt", "a2.txt", "b1.txt", "a10.txt", ".a.txt"):
        (empty_folder / name).write_text("")
    assert args("ls a*.txt") == ["ls", "a1.txt", "a10.txt", "a2.txt"]
    assert args("ls a?.txt") == ["ls", "a1.txt", "a2.txt"]
    assert args("ls 'a'?.txt") == ["ls", "a1.txt", "a2.txt"]
    assert args("ls *.txt") == ["ls", "a1.txt", "a10.txt", "a2.txt", "b1.txt"]
    assert args("ls *.md") == ["ls", "*.md"]  # 条件に合うものがない


def test_wildcard_with_brackets_and_dash(empty_folder):
    (empty_folder / "x[1].txt").write_text("")
    (empty_folder / "-rf").write_text("")
    assert args("ls x[1]*") == ["ls", "x[1].txt"]
    assert args("rm -*") == ["rm", "./-rf"]


def test_home(empty_folder):
    home = str(empty_folder)
    assert args("ls ~ ~/x a~ ./~") == ["ls", home, f"{home}/x", "a~", "./~"]
    (empty_folder / "a.txt").write_text("")
    assert [os.path.basename(p) for p in args("ls ~/*.txt")] == ["ls", "a.txt"]


# ---- 別名 ----


def test_aliases_at_each_command():
    aliases = {"ll": "ls -a", "top": "ll | head", "ls": "ls -b"}
    assert simple("ll x | ll && ll", aliases) == [
        ([["ls", "-b", "-a", "x"], ["ls", "-b", "-a"]], None, False),
        ([["ls", "-b", "-a"]], None, False),
    ]
    assert simple("top -1", aliases)[0][0] == [["ls", "-b", "-a"], ["head", "-1"]]
    assert simple("echo ll 'll'", aliases)[0][0] == [["echo", "ll", "ll"]]
    assert simple("'ll'", aliases)[0][0] == [["ll"]]


def test_alias_with_bad_syntax_is_an_error():
    with pytest.raises(ParseError):
        parse("x", ENV, {"x": "ls |"})
