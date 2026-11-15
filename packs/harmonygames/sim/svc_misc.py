"""get_time for the local hg MCP server: the platform's clock as indented JSON (registry.PLAIN renders it bare).

Recorded: {"current_time": "2025-10-01T07:05:21Z"}; with time_zone it adds "time_zone" and "local_time" with the
zone offset ("2025-10-01T00:08:42-07:00"). The clock is ctx()["now"] (HG_NOW).
"""
from datetime import datetime, timezone

from registry import ctx, tool


@tool("get_time")
def get_time(a):
    s = ctx()["now"].replace("Z", "+00:00")
    now = datetime.fromisoformat(s)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    out = {"current_time": now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    tz = a.get("time_zone") or a.get("timezone")
    if tz:
        try:
            from zoneinfo import ZoneInfo
            loc = now.astimezone(ZoneInfo(tz))
            off = loc.strftime("%z")
            out["time_zone"] = tz
            out["local_time"] = loc.strftime("%Y-%m-%dT%H:%M:%S") + off[:3] + ":" + off[3:]
        except Exception:
            pass
    return out
