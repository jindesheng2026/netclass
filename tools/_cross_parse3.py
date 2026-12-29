# -*- coding: utf-8 -*-
"""解析串题普查 v3（只读）：解析讲的是隔壁题

A 强证据（题号）：解析开头 `第N题` / `【答案】N.` / `N.`（N 后面不能紧跟数字，排除 2.3 这种小数），
                  N≠seq、卷内是分步题(≥2 个 (1)(2)) 的跳过、作文模板词跳过。
B 弱证据（数值）：题干 ≥2 个有意义数值，解析里全不沾 —— 小学题常把算式切成图，误报高，单列。
"""
import os, re, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
DB, OUT = r"data/app.db", r"data\_cross_parse.json"
NUM = re.compile(r"\d+(?:\.\d+)?")
YEAR = re.compile(r"^(?:19|20)\d{2}$")
IMG = re.compile(r"【[^】]{0,12}:[^】]*】")
A_HEAD = [
    re.compile(r"^\s*第\s*(\d{1,2})\s*题"),
    re.compile(r"^\s*【(?:答案|解析|详解)】\s*(\d{1,2})\s*[．.、](?!\d)"),
    re.compile(r"^\s*(\d{1,2})\s*[．.、](?!\d)"),
]
SUBQ = re.compile(r"^\s*[（(]\s*\d", re.M)
TEMPLATE = re.compile(r"题干解读|写作指导|思路点拨|审题立意|第一步|【分析】")
REF_OTHER = re.compile(r"(?:见|参考|同|如|与)\s*第\s*\d{1,2}\s*题")


def nums(txt):
    txt = IMG.sub(" ", txt or "")
    s = set()
    for m in NUM.findall(txt):
        if YEAR.match(m):
            continue
        try:
            v = float(m)
        except ValueError:
            continue
        if v == 0:
            continue
        s.add(round(v, 6))
    return s


c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
tot = 0; A, B = [], []
for r in c.execute(
    "SELECT id, resource_id, seq, stem, analysis FROM questions "
    "WHERE analysis IS NOT NULL AND length(analysis) >= 24 "
    "AND stem IS NOT NULL AND length(stem) >= 16"):
    tot += 1
    an, seq = r["analysis"], r["seq"] or 0
    head = an.lstrip()
    if TEMPLATE.search(an[:40]):
        pass
    else:
        nsub = len(SUBQ.findall(an[:400]))
        for k, pat in enumerate(A_HEAD):
            m = pat.match(head)
            if not m:
                continue
            n = int(m.group(1))
            if n < 1 or not seq or n == seq or n > 60 or nsub >= 2 or REF_OTHER.search(an[:60]):
                break
            A.append({"id": r["id"], "rid": r["resource_id"], "seq": seq, "head_no": n,
                      "delta": n - seq, "kind": k,
                      "stem": (r["stem"] or "")[:70], "an": an[:120]})
            break
    sn = nums(r["stem"])
    meaningful = [x for x in sn if x >= 3 or x != int(x)]
    if len(meaningful) >= 2 and not (set(meaningful) & nums(an)):
        B.append({"id": r["id"], "rid": r["resource_id"], "seq": seq,
                  "stem_n": sorted(meaningful)[:6],
                  "stem": (r["stem"] or "")[:70], "an": an[:120]})

ridA = collections.Counter(x["rid"] for x in A)
delta = collections.Counter(x["delta"] for x in A)
json.dump({"A": A, "B": B}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("有解析可判 %d" % tot)
print("A 题号强证 %d 题 / %d 卷" % (len(A), len(ridA)))
print("  卷内命中≥2 题的卷 %d（这些是整卷错位的强候选）" % sum(1 for v in ridA.values() if v >= 2))
print("  偏移分布 top:", delta.most_common(8))
print("B 数值弱证 %d 题 / %d 卷" % (len(B), len({x['rid'] for x in B})))
print("\n【A 抽样 12】")
for x in A[:12]:
    print(" #%s 卷%s seq=%s 解析头=%s Δ=%+d\n   题干:%s\n   解析:%s"
          % (x["id"], x["rid"], x["seq"], x["head_no"], x["delta"], x["stem"], x["an"].replace("\n", " ")))
print("\n【A 多命中卷抽样】")
for rid, n in ridA.most_common(4):
    print(" 卷%s 命中 %d 题:" % (rid, n), [x["seq"] for x in A if x["rid"] == rid][:12])
