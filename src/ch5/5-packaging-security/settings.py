"""APIキーをOSの資格情報ストアに保存・取得するモジュール"""
import keyring
import keyring.errors

# 資格情報ストアに保存するときの名前 --- (※1)
SERVICE_NAME = "ai-chat-keyring"
KEY_NAME = "openrouter_api_key"


def save_api_key(api_key: str) -> None:
    """APIキーを資格情報ストアに保存する""" # --- (※2)
    # 空白だけのキーは保存しない
    if not api_key or not api_key.strip():
        raise ValueError("APIキーが入力されていません")
    # 前後の空白を取り除いて保存する
    try:
        keyring.set_password(SERVICE_NAME, KEY_NAME, api_key.strip())
    except keyring.errors.KeyringError as e:
        # 資格情報ストアが使えない環境では理由を添えて失敗させる
        raise ValueError(
            "資格情報ストアが使えないため保存できませんでした"
        ) from e


def load_api_key() -> str | None:
    """保存済みのAPIキーを返す(なければNone)""" # --- (※3)
    try:
        return keyring.get_password(SERVICE_NAME, KEY_NAME)
    except keyring.errors.KeyringError:
        # 資格情報ストアが使えない環境でも止まらないようにする
        return None


def delete_api_key() -> None:
    """保存済みのAPIキーを削除する""" # --- (※4)
    try:
        keyring.delete_password(SERVICE_NAME, KEY_NAME)
    except keyring.errors.KeyringError:
        # もともと保存されていないときやストアが使えないときは何もしない
        pass


def mask_key(api_key: str) -> str:
    """画面表示用に、末尾4文字以外を隠したキーを返す""" # --- (※5)
    # 短いキーは末尾も見せない
    if len(api_key) <= 4:
        return "****"
    return "****" + api_key[-4:]
