import flet as ft
import httpx

# サーバーのベースURL --- (※1)
# Androidエミュレーターからは10.0.2.2で開発PCに接続できる
# 実機で動かすときは開発PCのIPアドレスに書き換える
# BASE_URL = "http://10.0.2.2:8000"
# ローカルサーバーでテストする場合
BASE_URL = "http://localhost:8000"


# サーバーから返されたエラーを表す例外 --- (※2)
class ApiError(Exception):
    pass


# サーバーに質問を送って回答を受け取る --- (※3)
async def fetch_answer(question: str) -> str:
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            f"{BASE_URL}/api/ask", json={"question": question})
    # HTMLのエラー画面など、JSONでない応答もサーバーのエラーとして扱う
    try:
        data = response.json()
    except ValueError:
        raise ApiError("サーバーエラーです")
    # 200以外ならサーバーのエラーメッセージを取り出す --- (※4)
    if response.status_code != 200:
        detail = data.get("detail")
        if not isinstance(detail, str):
            detail = "サーバーエラーです"
        raise ApiError(detail)
    return data["answer"]


# 質問画面を作る --- (※5)
def main(page: ft.Page):
    page.title = "FletでAIに質問"
    # 画面の部品を用意する --- (※6)
    title = ft.Text("FletでAIに質問", size=24, weight=ft.FontWeight.BOLD)
    question = ft.TextField(label="質問", multiline=True, min_lines=3)
    answer = ft.Text(selectable=True)
    error = ft.Text(color=ft.Colors.RED)
    progress = ft.ProgressRing(visible=False)
    send = ft.FilledButton("送信")

    # 送信ボタンが押されたときの処理 --- (※7)
    async def on_send(e):
        text = (question.value or "").strip()
        if not text:
            return
        # 送信中はボタンを押せなくして進み具合を表示する --- (※8)
        send.disabled = True
        progress.visible = True
        error.value = ""
        page.update()
        try:
            result = await fetch_answer(text)
        except ApiError as ex:
            # サーバーからのエラーはそのまま表示する --- (※9)
            error.value = str(ex)
            answer.value = ""
        except Exception as ex:
            # 接続できないときは例外の内容も手がかりにする
            error.value = f"サーバーに接続できませんでした: {ex}"
            answer.value = ""
        else:
            answer.value = result
            error.value = ""
        # 送信が終わったらボタンを押せる状態に戻す --- (※10)
        send.disabled = False
        progress.visible = False
        page.update()

    send.on_click = on_send
    # 部品を縦に並べて画面に配置する --- (※11)
    page.add(ft.SafeArea(
        ft.Column([title, question, send, progress, error, answer],
                  expand=True),
        expand=True,
    ))


if __name__ == "__main__":
    ft.run(main)
