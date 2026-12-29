"""複数のテストで使う関数。"""

import os
import shlex
import sys


def python(code, *args):
    """Pythonを外部コマンドとして動かす入力行を作る。"""
    quote = (lambda s: f'"{s}"') if os.name == "nt" else shlex.quote
    return " ".join(quote(a) for a in [sys.executable, "-c", code, *args])


def feed(monkeypatch, *items):
    """inputを差し替える。例外を渡すと送出し、使い切るとCtrl+Dになる。"""
    prompts = []
    queue = list(items)

    def fake_input(prompt=""):
        prompts.append(prompt)
        item = queue.pop(0) if queue else EOFError()
        if isinstance(item, BaseException):
            raise item
        return item

    monkeypatch.setattr("builtins.input", fake_input)
    return prompts


class FakeModel:
    """決まった答えを返し、受け取った文章を記録するモデル。"""

    def __init__(self, answer):
        self.answer = answer
        self.prompts = []

    def ask(self, prompt, *, system):
        self.prompts.append(prompt)
        if isinstance(self.answer, BaseException):
            raise self.answer
        return self.answer


class Confirm:
    """確認に決まった答えを返し、質問文を記録する。"""

    def __init__(self, answer="y"):
        self.answer = answer
        self.messages = []

    def __call__(self, message):
        self.messages.append(message)
        return self.answer
