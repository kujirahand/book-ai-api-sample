"""エディタの中核処理のテスト（GUIは起動せずeditor_coreを検証する）

main.pyはpywebviewのウィンドウを開くため、ここではGUIに依存しない
editor_core.pyを対象に、保存と読み込みの往復、検索、位置の計算を確認する。
AIリライトはダミーのモデルに差し替えて確認し、実際のAPIは呼ばない。
"""
import importlib
import sys
from pathlib import Path

import pytest

EDITOR_DIR = Path(__file__).resolve().parent.parent


@pytest.fixture
def core(monkeypatch):
    """editor_coreをimportして返す"""
    monkeypatch.syspath_prepend(str(EDITOR_DIR))
    sys.modules.pop("editor_core", None)
    module = importlib.import_module("editor_core")
    yield module
    sys.modules.pop("editor_core", None)


# --- 保存と読み込み ---


def test_save_and_load_roundtrip(core, tmp_path):
    """保存した文字列を読み込むと同じ内容に戻る"""
    path = tmp_path / "memo.txt"
    text = "1行目\n日本語の2行目\n\n最後の行😀\n"
    core.save_text(path, text)
    assert path.exists()
    assert core.load_text(path) == text


def test_save_overwrites(core, tmp_path):
    """同じファイルに保存し直すと内容が置き換わる"""
    path = tmp_path / "memo.txt"
    core.save_text(path, "古い内容です")
    core.save_text(str(path), "新しい内容")
    assert core.load_text(str(path)) == "新しい内容"


def test_save_uses_utf8(core, tmp_path):
    """保存したファイルはBOMなしのUTF-8になる"""
    path = tmp_path / "memo.txt"
    core.save_text(path, "あいう")
    assert path.read_bytes() == "あいう".encode("utf-8")


def test_load_utf8_with_bom(core, tmp_path):
    """BOM付きのUTF-8はBOMを除いて読み込む"""
    path = tmp_path / "bom.txt"
    path.write_bytes("﻿こんにちは".encode("utf-8"))
    assert core.load_text(path) == "こんにちは"


def test_load_non_utf8_raises(core, tmp_path):
    """UTF-8でないファイルはUnicodeDecodeErrorになる"""
    path = tmp_path / "sjis.txt"
    path.write_bytes("こんにちは".encode("shift_jis"))
    with pytest.raises(UnicodeDecodeError):
        core.load_text(path)


# --- ファイルビュー ---


def test_list_folder_order(core, tmp_path):
    """フォルダを先にして、それぞれ名前の順に並ぶ"""
    for name in ("b.txt", "A.md"):
        (tmp_path / name).write_text("", encoding="utf-8")
    for name in ("z_dir", "c_dir"):
        (tmp_path / name).mkdir()
    items = core.list_folder(tmp_path)
    assert [i["name"] for i in items] == ["c_dir", "z_dir", "A.md", "b.txt"]
    assert [i["is_dir"] for i in items] == [True, True, False, False]
    assert items[2]["path"] == str(tmp_path / "A.md")


def test_list_folder_skips_hidden(core, tmp_path):
    """隠しファイルと不要なフォルダは一覧に含めない"""
    (tmp_path / ".env").write_text("", encoding="utf-8")
    for name in (".git", "__pycache__", "node_modules"):
        (tmp_path / name).mkdir()
    assert core.list_folder(tmp_path) == []


def test_list_folder_missing_raises(core, tmp_path):
    """存在しないフォルダはOSErrorになる"""
    with pytest.raises(OSError):
        core.list_folder(tmp_path / "nothing")


# --- 検索 ---


def test_find_text_returns_position(core):
    """一致した位置が返る"""
    assert core.find_text("abcabc", "bc") == 1
    assert core.find_text("今日は晴れです", "晴れ") == 3


def test_find_text_next(core):
    """開始位置を指定すると次の一致が返る"""
    text = "abcabc"
    first = core.find_text(text, "bc")
    second = core.find_text(text, "bc", first + len("bc"))
    assert second == 4


def test_find_text_wraps_around(core):
    """末尾まで見つからなければ先頭に戻って探す"""
    assert core.find_text("abcabc", "ab", 5) == 0


def test_find_text_not_found(core):
    """見つからないときは-1が返る"""
    assert core.find_text("abcabc", "xyz") == -1
    assert core.find_text("abcabc", "xyz", 3) == -1
    assert core.find_text("", "a") == -1


def test_find_text_empty_keyword(core):
    """検索語が空のときは見つからない扱いになる"""
    assert core.find_text("abc", "") == -1


# --- 行と列、位置の変換 ---


def test_line_col(core):
    """位置から行と列（どちらも1から数える）を求める"""
    text = "ab\ncde\nf"
    assert core.line_col(text, 0) == (1, 1)
    assert core.line_col(text, 1) == (1, 2)
    assert core.line_col(text, 3) == (2, 1)
    assert core.line_col(text, 5) == (2, 3)
    assert core.line_col(text, 7) == (3, 1)


def test_js_index_roundtrip(core):
    """絵文字を含む文字列でもJavaScriptの位置と相互に変換できる"""
    text = "A😀B日本"
    # 😀はUTF-16で2単位なのでBの位置はPythonで2、JavaScriptで3になる
    assert core.to_js_index(text, 2) == 3
    assert core.from_js_index(text, 3) == 2
    for pos in range(len(text) + 1):
        js_pos = core.to_js_index(text, pos)
        assert core.from_js_index(text, js_pos) == pos


def test_from_js_index_past_end(core):
    """末尾を超える位置は文字列の長さになる"""
    assert core.from_js_index("abc", 10) == 3


# --- AIリライト（ダミーのモデルを使い実APIは呼ばない） ---


class DummyModel:
    """askの引数を記録して決まった返答を返すダミーのモデル"""

    def __init__(self, reply="書き直した文章です。"):
        self.reply = reply
        self.calls = []

    def ask(self, prompt, system=None):
        self.calls.append({"prompt": prompt, "system": system})
        return self.reply


def test_rewrite_text_returns_reply(core):
    """モデルの返答をそのまま返す"""
    m = DummyModel("今日はとても良い天気です。😀")
    result = core.rewrite_text(m, "きょうはいい天気", "誤字脱字を直す")
    assert result == "今日はとても良い天気です。😀"
    assert len(m.calls) == 1


def test_rewrite_text_passes_prompt(core):
    """システムプロンプトと本文と方針がモデルへ渡る"""
    m = DummyModel()
    core.rewrite_text(m, "元の文章です。\n2行目です。", "短くまとめる")
    call = m.calls[0]
    assert call["system"] == core.REWRITE_PROMPT
    assert "元の文章です。\n2行目です。" in call["prompt"]
    assert "短くまとめる" in call["prompt"]


def test_rewrite_prompt_rules(core):
    """意味を変えないことと書き直した文章だけを返すことを指示している"""
    assert "意味" in core.REWRITE_PROMPT
    assert "書き直した文章だけを返し" in core.REWRITE_PROMPT


@pytest.mark.parametrize("text", ["", "   ", "\n\n"])
def test_rewrite_text_empty_raises(core, text):
    """空の文章ではAIを呼ばずにValueErrorになる"""
    m = DummyModel()
    with pytest.raises(ValueError):
        core.rewrite_text(m, text, "分かりやすく書き直す")
    assert m.calls == []
