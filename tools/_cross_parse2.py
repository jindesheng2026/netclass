# -*- coding: utf-8 -*-
"""解析串题普查 v2（只读）：解析讲的是隔壁题

口径修正：
 - 题干先剥掉【IMG:…】标记再取数字（文件名里的 p32540_152 会污染）
 - A 类只认「第X题」「【答案】X.」「X.」（半角点，且不是 (1)(2) 分步编号）
"""
import os, re, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")

DB = r"data/app.db"
OUT = r"data\_cross_parse.json"
NUM = re.compile(r"\d+(?:\.\d+)?")
YEAR = re.compile(r"^(?:19|20)\d{2}$")
IMG = re.compile(r"【[^】]{0,12}:[^】]*】")
A_HEAD = [
    re.compile(r"^\s*第\s*(\d{1,2})\s*题"),
    re.compile(r"^\s*【(?:答案|解析|详解)】\s*(\d{1,2})\s*[．.、]"),
    re.compile(r"^\s*(\d{1,2})\s*[．.、]\s*(?!\D{0,2}[）)])"),
]
SUBQ = re.compile(r"^\s*[（(]\s*\d", re.M)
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


def main():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    tot = 0
    A, B = [], []
    for r in c.execute(
        "SELECT id, resource_id, seq, stem, analysis FROM questions "
        "WHERE analysis IS NOT NULL AND length(analysis) >= 24 "
        "AND stem IS NOT NULL AND length(stem) >= 16"
    ):
        tot += 1
        an, seq = r["analysis"], r["seq"] or 0
        head = an.lstrip()
        # 分步编号（(1)(2)(3) 或 （1）（2））几乎篇都有，不能当题号
        nsub = len(SUBQ.findall(an[:400]))
        for pat in A_HEAD:
            m = pat.match(head)
            if not m:
                continue
            n = int(m.group(1))
            if not seq or n == seq or n > 60:
                break
            if nsub >= 2:
                break
            if REF_OTHER.search(an[:60]):
                break
            A.append({"id": r["id"], "rid": r["resource_id"], "seq": seq, "head_no": n,
                      "stem": (r["stem"] or "")[:70], "an": an[:120], "nsub": nsub})
            break
        sn = nums(r["stem"])
        meaningful = [x for x in sn if x >= 3 or x != int(x)]
        if len(meaningful) >= 2:
            if not (set(meaningful) & nums(an)):
                B.append({"id": r["id"], "rid": r["resource_id"], "seq": seq,
                          "stem_n": sorted(meaningful)[:6],
                          "stem": (r["stem"] or "")[:70], "an": an[:120]})
    json.dump({"A": A, "B": B}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("有解析可判 %d" % tot)
    print("A 题号对不上 %d 题 / %d 卷" % (len(A), len({x['rid'] for x in A})))
    print("B 数值全不沾 %d 题 / %d 卷" % (len(B), len({x['rid'] for x in B})))
    print("A∪B %d 题 / %d 卷" % (len(A) + len(B), len({x['rid'] for x in A} | {x['rid'] for x in B})))
    print("\n【A 抽样 10】")
    for x in A[:10]:
        print(" #%s 卷%s seq=%s 头题号=%s\n   题干:%s\n   解析:%s"
              % (x["id"], x["rid"], x["seq"], x["head_no"], x["stem"], x["an"].replace("\n", " ")))
    print("\n【B 抽样 10】")
    for x in B[:10]:
        print(" #%s 卷%s seq=%s 数值=%s\n   题干:%s\n   解析:%s"
              % (x["id"], x["rid"], x["seq"], x["stem_n"], x["stem"], x["an"].replace("\n", " ")))


main()
