"""アクセスログ(Apache Combined形式)を解析するモジュール"""
import re
from collections import Counter

# Combined Log Formatの1行にマッチする正規表現 --- (※1)
LOG_PATTERN = re.compile(
    r"^(?P<ip>\S+) \S+ \S+ "
    r"\[(?P<time>[^\]]+)\] "
    r'"(?P<method>\S+) (?P<path>\S+) (?P<protocol>[^"]+)" '
    r"(?P<status>\d{3}) (?P<size>\d+|-) "
    r'"(?P<referer>[^"]*)" "(?P<agent>[^"]*)"'
)

def parse_line(line: str) -> dict | None:
    """ログ1行を解析する。解析できない行はNoneを返す""" # --- (※2)
    m = LOG_PATTERN.match(line.strip())
    if m is None:
        return None
    return {
        "ip": m["ip"],
        "time": m["time"],
        "method": m["method"],
        "path": m["path"],
        "status": int(m["status"]),
        "size": 0 if m["size"] == "-" else int(m["size"]),
    }

def status_group(status: int) -> str:
    """ステータスコードを2xxや4xxのグループ名にする""" # --- (※3)
    group = f"{status // 100}xx"
    return group if group in ("2xx", "3xx", "4xx", "5xx") else "other"

def analyze_log(lines) -> dict:
    """ログの行を集計して、結果をdictで返す""" # --- (※4)
    groups = {"2xx": 0, "3xx": 0, "4xx": 0, "5xx": 0, "other": 0}
    hourly = {str(h): 0 for h in range(24)}
    paths, ips = Counter(), Counter()
    not_found, server_errors = Counter(), Counter()
    total = 0
    for line in lines:
        item = parse_line(line)
        if item is None:
            continue
        total += 1
        groups[status_group(item["status"])] += 1
        # 時刻の文字列(18/Nov/2026:13:05:01 +0900)から時を取り出す
        hour = int(item["time"].split(":")[1])
        hourly[str(hour)] += 1
        paths[item["path"]] += 1
        ips[item["ip"]] += 1
        if item["status"] == 404:
            not_found[item["path"]] += 1
        elif item["status"] >= 500:
            server_errors[item["path"]] += 1
    return {
        "total": total,
        "status_groups": groups,
        "hourly": hourly,
        "top_paths": [list(p) for p in paths.most_common(10)],
        "top_ips": [list(p) for p in ips.most_common(5)],
        "not_found": [list(p) for p in not_found.most_common(10)],
        "server_errors": [list(p) for p in server_errors.most_common(10)],
    }

def mask_ip(ip: str) -> str:
    """IPアドレスを伏せ字にする""" # --- (※5)
    parts = ip.split(".")
    is_ipv4 = len(parts) == 4 and all(p.isdigit() for p in parts)
    if is_ipv4:
        return ".".join(parts[:3] + ["*"])
    return ip[:16] + "..."

def format_pairs(pairs: list) -> str:
    """[名前, 件数]のリストを1行の文字列にする""" # --- (※6)
    if not pairs:
        return "なし"
    return ", ".join(f"{name}({count}件)" for name, count in pairs)

def build_ai_summary(analysis: dict) -> str:
    """AI診断用に、集計結果をテキストにまとめる""" # --- (※7)
    total = analysis["total"]
    groups = analysis["status_groups"]
    ratios = ", ".join(
        f"{name}: {count / total:.0%}" if total else f"{name}: 0%"
        for name, count in groups.items()
    )
    hourly = analysis["hourly"]
    peak = max(hourly, key=lambda h: hourly[h])
    # アクセス元のIPアドレスは、必ず伏せ字にしてから渡す
    ips = [[mask_ip(ip), n] for ip, n in analysis["top_ips"]]
    return "\n".join([
        f"- 総アクセス数: {total}",
        f"- ステータス比率: {ratios}",
        f"- ピーク時間帯: {peak}時台({hourly[peak]}件)",
        f"- 404の多いパス: {format_pairs(analysis['not_found'])}",
        f"- 5xxのパス: {format_pairs(analysis['server_errors'])}",
        f"- アクセス元(上位): {format_pairs(ips)}",
    ])
