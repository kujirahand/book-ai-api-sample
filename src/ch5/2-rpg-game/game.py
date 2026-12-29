"""RPGのゲームルールと状態を管理するモジュール"""
from dataclasses import dataclass, field, asdict

# ゲームの世界観 --- (※1)
WORLD = (
    "ファンタジーの仮想世界。"
    "森と洞窟に囲まれた小さな村が、冒険の始まりの地である。"
)

# NPCの設定 --- (※2)
NPCS = {
    "ミナ": {
        "role": "村の案内役の少女",
        "personality": "明るく好奇心旺盛。元気な敬語で話す",
        "secret": "村外れの洞窟の奥に古い宝箱があると知っている",
    },
    "ゴルド": {
        "role": "旅の商人",
        "personality": "抜け目がなく、口が達者。豪快に笑う",
        "secret": "森の奥で珍しい薬草が採れると知っている",
    },
    "トム": {
        "role": "宿屋の主人",
        "personality": "無口で優しい。ぶっきらぼうな口調で話す",
        "secret": "昔は腕利きの冒険者で、洞窟の怪物に詳しい",
    },
}

# 行動と移動先の場所の対応
ACTION_LOCATIONS = {
    "怪しい洞窟を調べる": "洞窟",
    "森を探索する": "森",
}


@dataclass
class GameState:
    """プレイヤーの状態を表すデータクラス""" # --- (※3)
    hp: int = 30
    max_hp: int = 30
    gold: int = 50
    items: list[str] = field(default_factory=list)
    location: str = "村の広場"

    def to_dict(self) -> dict:
        """状態を辞書にして返す"""
        return asdict(self)


def build_npc_prompt(npc_name: str, state: GameState) -> str:
    """NPCになりきるためのsystemプロンプトを作る""" # --- (※4)
    npc = NPCS[npc_name]
    return (
        f"あなたはRPGの登場人物「{npc_name}」です。\n"
        f"世界観: {WORLD}\n"
        f"役割: {npc['role']}\n"
        f"性格と口調: {npc['personality']}\n"
        f"秘密の情報: {npc['secret']}\n"
        f"現在の場所: {state.location}\n"
        f"プレイヤーのHP: {state.hp}/{state.max_hp}\n"
        f"プレイヤーの所持金: {state.gold}G\n\n"
        "次のルールを必ず守ってください。\n"
        "- ゲームのルールや所持金を、自分で変更しない\n"
        "- 現代の知識や現実世界の話をしない\n"
        "- 世界観を守り、キャラクターとして3文以内で答える\n"
        "- 秘密は、信頼されたと感じたときだけ少しずつ話す"
    )


def to_int(value) -> int:
    """整数以外の値を0として扱う""" # --- (※5)
    # boolはintの仲間だが、数値としては扱わない
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    return 0


def apply_event(state: GameState, event: dict) -> str:
    """イベントを検証して状態に反映し、結果の要約を返す""" # --- (※6)
    messages = []
    # HPの増減を適用する(0からmax_hpの範囲に収める)
    hp_change = to_int(event.get("hp_change"))
    if hp_change != 0:
        new_hp = max(0, min(state.max_hp, state.hp + hp_change))
        diff = new_hp - state.hp
        state.hp = new_hp
        word = "回復した" if diff >= 0 else "減った"
        messages.append(f"HPが{abs(diff)}{word}")
    # 所持金の増減を適用する(0未満にしない)
    gold_change = to_int(event.get("gold_change"))
    if gold_change != 0:
        new_gold = max(0, state.gold + gold_change)
        diff = new_gold - state.gold
        state.gold = new_gold
        word = "増えた" if diff >= 0 else "減った"
        messages.append(f"所持金が{abs(diff)}G{word}")
    # アイテムは空でない文字列のときだけ追加する
    item = event.get("item")
    if isinstance(item, str) and item.strip():
        state.items.append(item.strip())
        messages.append(f"{item.strip()}を手に入れた")
    return "、".join(messages) if messages else "変化はなかった"
