"""pywebviewで作るAI RPGゲーム"""
from pathlib import Path

import webview

import ai_client
import game

# 画面になるHTMLファイルのパス --- (※1)
HTML_PATH = Path(__file__).resolve().parent / "static" / "index.html"


class Api:
    """JavaScriptから呼び出せるメソッドをまとめたクラス""" # --- (※2)

    def __init__(self):
        # ゲームの状態を保持する
        self.state = game.GameState()

    def get_state(self):
        """現在の状態を返す""" # --- (※3)
        return self.state.to_dict()

    def talk(self, npc_name, message):
        """村の広場でNPCに話しかけて返事を得る""" # --- (※4)
        try:
            self.state.location = "村の広場"
            reply = ai_client.talk_to_npc(npc_name, message, self.state)
            return {
                "ok": True,
                "reply": reply,
                "state": self.get_state(),
            }
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def act(self, action):
        """行動を実行してイベントを適用する""" # --- (※5)
        try:
            if action in game.ACTION_LOCATIONS:
                self.state.location = game.ACTION_LOCATIONS[action]
            event = ai_client.generate_event(action, self.state)
            # AIの出力は、検証してから状態に反映する
            effect = game.apply_event(self.state, event)
            return {
                "ok": True,
                "text": event["text"],
                "effect": effect,
                "state": self.get_state(),
            }
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def reset(self):
        """ゲームの状態を初期化する""" # --- (※6)
        self.state = game.GameState()
        return self.get_state()


def main():
    """ウィンドウを作成してゲームを起動する""" # --- (※7)
    webview.create_window(
        "AI RPG",
        url=str(HTML_PATH),
        js_api=Api(),
        width=960,
        height=1000,
    )
    webview.start()


if __name__ == "__main__":
    main()
