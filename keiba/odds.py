#!/usr/bin/env python3
"""有馬記念2026 3連単オッズを取得し、買い目ごとの払戻とトリガミを表示する。"""
import json, sys, urllib.request
from itertools import product

RACE_ID = "202606050811"
URL = "https://race.netkeiba.com/api/api_get_jra_odds.html?race_id=%s&type=%d&action=update"

# (名前, 1着, 2着, 3着, 1点金額)
BOUGHT = [
    ("(1) 11の1着固定", [11], [1, 2, 8, 10, 16], [1, 2, 3, 4, 8, 10, 11, 13, 16], 500),
    ("(2) 11の2着固定", [2, 8, 10], [11], [1, 2, 3, 4, 8, 10, 11, 13, 16], 300),
]
EXTRA = [
    ("① 1→11", [1], [11], [2, 3, 4, 7, 8, 10, 13, 16], 500),
    ("② 11→相手→7", [11], [1, 2, 8, 10, 16], [7], 500),
    ("③ 相手→11→7", [2, 8, 10], [11], [7], 300),
]

def fetch(t):
    req = urllib.request.Request(URL % (RACE_ID, t), headers={"User-Agent": "Mozilla/5.0"})
    d = json.load(urllib.request.urlopen(req, timeout=30))
    return d["data"]["official_datetime"], d["data"]["odds"][str(t)]

def expand(tickets):
    out = {}
    for name, a, b, c, yen in tickets:
        for x, y, z in product(a, b, c):
            if len({x, y, z}) == 3:
                out[(x, y, z)] = (name, yen)
    return out

def report(title, tickets, odds):
    combos = expand(tickets)
    total = sum(y for _, y in combos.values())
    rows = []
    for (x, y, z), (name, yen) in combos.items():
        o = float(odds["%02d%02d%02d" % (x, y, z)][0].replace(",", ""))
        rows.append((o * yen, o, "%d→%d→%d" % (x, y, z), yen, name))
    rows.sort()
    loss = [r for r in rows if r[0] < total]
    print("\n== %s: %d点 / 投資 %s円 ==" % (title, len(combos), format(total, ",")))
    print("トリガミ: %d点 / %d点" % (len(loss), len(rows)))
    for pay, o, c, yen, name in loss:
        need = -(-total // (o * 100)) * 100
        print("  %-9s %7.1f倍 ×%d円 = %7s円 (元を取るには %d円)" % (c, o, yen, format(int(pay), ","), need))
    print("最高払戻: %s %.1f倍 = %s円" % (rows[-1][2], rows[-1][1], format(int(rows[-1][0]), ",")))

t, win = fetch(1)
_, tri = fetch(8)
print("オッズ時刻:", t)
names = sorted(win.items(), key=lambda kv: int(kv[1][2]))
print("単勝:", "  ".join("%s番 %s倍" % (int(k), v[0]) for k, v in names[:8]))
report("購入済み(画像の2枚)", BOUGHT, tri)
if "--extra" in sys.argv:
    report("購入済み+追加①②③", BOUGHT + EXTRA, tri)
