from collections import deque
from time import monotonic

from fastapi import Request
from fastapi.responses import JSONResponse

# パスごとに、全利用者の合計回数を制限する --- (※1)
LIMITS = {
    "/api/auth/login": 3,
    "/api/auth/signup": 3,
    "/api/estimate": 3,
}
PERIOD = 60
history = {path: deque() for path in LIMITS}


async def limit_requests(request: Request, call_next):
    """対象のPOSTを1分間の上限まで受け付ける"""  # --- (※2)
    path = request.url.path
    if request.method != "POST" or path not in LIMITS:
        return await call_next(request)

    now = monotonic()
    times = history[path]
    # 1分以上前の記録を取り除く --- (※3)
    while times and times[0] <= now - PERIOD:
        times.popleft()
    if len(times) >= LIMITS[path]:
        wait = max(1, int(PERIOD - (now - times[0]) + 1))
        return JSONResponse(
            {"detail": "回数の上限です。しばらくしてからお試しください。"},
            status_code=429,
            headers={"Retry-After": str(wait)},
        )
    times.append(now)
    return await call_next(request)
