"""AIを呼び出す処理をまとめたモジュール"""
import json

from llm_ai_api import llm

import game

# 利用するモデルを指定する --- (※1)
MODEL = "openrouter:openai/gpt-6-luna"

# イベント生成用のsystemプロンプト --- (※2)
EVENT_SYSTEM = (
    "あなたはRPGのゲームマスターです。\n"
    "プレイヤーの行動に対するイベントを、次のJSONだけで出力します。\n"
    '{"text": 説明文, "hp_change": 数値, '
    '"gold_change": 数値, "item": アイテム名か空文字}\n'
    "HPの増減は-15〜+10、所持金の増減は-20〜+30の範囲にします。\n"
    "世界観は中世ファンタジーです。JSON以外は出力しません"
)

# 解析に失敗したときの代わりのイベント --- (※3)
FALLBACK_EVENT = {
    "text": "何も起こらなかった",
    "hp_change": 0,
    "gold_change": 0,
    "item": "",
}


def talk_to_npc(npc_name: str, message: str, state) -> str:
    """NPCとして会話の返事を生成する""" # --- (※4)
    system = game.build_npc_prompt(npc_name, state)
    return llm(MODEL).ask(message, system=system)


def parse_event_json(text: str) -> dict:
    """AIの出力をJSONとして解析してdictにする""" # --- (※5)
    try:
        # コードフェンスがあれば取り除く
        body = text.strip()
        if body.startswith("```"):
            body = body.split("\n", 1)[1] if "\n" in body else ""
            body = body.rsplit("```", 1)[0]
        data = json.loads(body.strip())
        if not isinstance(data, dict):
            raise ValueError("JSONがオブジェクトではありません")
        return data
    except Exception:
        # 失敗しても例外は投げず、代わりのイベントを返す
        return dict(FALLBACK_EVENT)


def generate_event(action: str, state) -> dict:
    """プレイヤーの行動からイベントを生成する""" # --- (※6)
    prompt = (
        f"場所: {state.location}\n"
        f"HP: {state.hp}/{state.max_hp}\n"
        f"所持金: {state.gold}G\n"
        f"プレイヤーの行動: {action}"
    )
    text = llm(MODEL).ask(prompt, system=EVENT_SYSTEM)
    return parse_event_json(text)
