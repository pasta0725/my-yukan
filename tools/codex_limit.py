#!/usr/bin/env python3
"""Codex の記録に「利用上限」があれば、上限が終わるまでの秒数を出す（codex-images.yml が使う）。
  python3 tools/codex_limit.py <記録>   → 待つ秒数を出して 0 で終わる。上限でない・90分より先・時刻が読めないときは 1
  python3 tools/codex_limit.py --selftest"""
import datetime as dt
import re
import sys

MAX = 90 * 60


def wait(text, now):
    if not re.search(r"hit your usage limit", text, re.I):
        return None
    # 日付つき（週の上限）は待たない。時刻だけのもの（GitHub の時計＝UTC）だけを読む
    m = re.search(r"try again at (\d{1,2}):(\d{2}) ([AP])M", text)
    if not m:
        return None
    hour = int(m[1]) % 12 + (12 if m[3] == "P" else 0)
    end = now.replace(hour=hour, minute=int(m[2]), second=0, microsecond=0)
    if end < now - dt.timedelta(minutes=5):
        end += dt.timedelta(days=1)
    s = max(0, int((end - now).total_seconds())) + 90
    return s if s <= MAX else None


def selftest():
    now = dt.datetime(2026, 12, 26, 8, 54, 0)
    msg = "ERROR: You’ve hit your usage limit. Upgrade to Pro, or try again at %s."
    assert wait(msg % "9:34 AM", now) == 40 * 60 + 90
    assert wait(msg % "9:34 PM", now) is None
    assert wait(msg % "Dec 30th, 2026 9:34 AM", now) is None
    assert wait("try again at 9:34 AM", now) is None
    assert wait(msg % "12:10 AM", dt.datetime(2026, 12, 26, 23, 50)) == 20 * 60 + 90
    assert wait(msg % "8:53 AM", now) == 90
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        s = wait(open(sys.argv[1], encoding="utf-8", errors="replace").read(), dt.datetime.now())
        if s is None:
            sys.exit(1)
        print(s)
