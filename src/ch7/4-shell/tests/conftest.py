import pytest

import ai_helper
import my_shell
from my_shell import Shell


FEATURES = '''\
"""テスト用のfeatures.py"""

from __future__ import annotations


def cmd_now(args: list[str]) -> str:
    """現在の日時を表示する"""
    from datetime import datetime

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
'''


@pytest.fixture
def home(tmp_path, monkeypatch):
    """作業フォルダとホームを一時フォルダに差し替える。"""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def shell(home):
    return Shell()


@pytest.fixture(autouse=True)
def features_path(tmp_path_factory, monkeypatch):
    """features.pyは、一時フォルダに作ったものを使う。

    本体を複製すると、improveで追加したコマンドによって結果が変わってしまう。
    """
    path = tmp_path_factory.mktemp("shell") / "features.py"
    path.write_text(FEATURES, encoding="utf-8")
    monkeypatch.setattr(my_shell, "FEATURES_PATH", str(path))
    return path


@pytest.fixture(autouse=True)
def no_real_ai(monkeypatch):
    """テストから実際のAPIを呼ばないようにする。"""

    def refuse():
        raise AssertionError("テストで実際のモデルを作ろうとした")

    monkeypatch.setattr(ai_helper, "create_model", refuse)
