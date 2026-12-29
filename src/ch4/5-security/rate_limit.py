from collections import deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

# 操作ごとに、全利用者の合計回数を制限する --- (※1)
LIMITS = {
    "/api/auth/login": 3,
    "/api/auth/signup": 3,
    "/api/estimate": 3,
}
PERIOD = 60
MESSAGE = "回数の上限です。しばらくしてからお試しください。"
history = {path: deque() for path in LIMITS}
history_lock = Lock()


def count_request(path: str) -> int:
    """回数を記録して0を返す（上限なら記録せず待ち秒数を返す）"""  # --- (※2)
    with history_lock:
        now = monotonic()
        times = history[path]
        # 1分以上前の記録を取り除く --- (※3)
        while times and times[0] <= now - PERIOD:
            times.popleft()
        if len(times) >= LIMITS[path]:
            return max(1, int(PERIOD - (now - times[0]) + 1))
        times.append(now)
        return 0


async def limit_auth_requests(request: Request, call_next):
    """ログインと登録のPOSTを、本来の処理の前に数える"""  # --- (※4)
    path = request.url.path
    targets = ("/api/auth/login", "/api/auth/signup")
    if request.method != "POST" or path not in targets:
        return await call_next(request)
    wait = count_request(path)
    if wait > 0:
        return JSONResponse(
            {"detail": MESSAGE},
            status_code=429,
            headers={"Retry-After": str(wait)},
        )
    return await call_next(request)


def limit_estimate() -> None:
    """カロリー推定を数える（認証と入力の検証の後に呼ぶ）"""  # --- (※5)
    wait = count_request("/api/estimate")
    if wait > 0:
        raise HTTPException(
            status_code=429,
            detail=MESSAGE,
            headers={"Retry-After": str(wait)},
        )
