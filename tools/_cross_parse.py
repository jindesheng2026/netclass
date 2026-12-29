# -*- coding: utf-8 -*-
"""解析串题普查（只读）：解析讲的是隔壁题

两类口径：
 A 题号硬证：解析开头带题号标记（`3．`、`第3题`、`【答案】3.`），题号 ≠ 本行 seq
 B 数值证：题干里 ≥2 个有意义的数值，解析里一个都没出现（交集空）

输出 data\\_cross_parse.json + 统计 + 抽样
"""
import os, re, json, sys, sqlite3, collections
os.chdir(r"E:\jin\netclass")

DB = r"data/app.db"
OUT = r"data\_cross_parse.json"

NUM = re.compile(r"\d+(?:\.\d+)?")
YEAR = re.compile(r"^(?:19|20)\d{2}$")
# 解析开头的题号标记：3． / 3、 / 第3题 / 【答案】3. / （3）
A_HEAD = [
    re.compile(r"^\s*[（(]?\s*(\d{1,2})\s*[)）]?\s*[．.、:：)）]\s*"),
    re.compile(r"^\s*第\s*(\d{1,2})\s*题"),
    re.compile(r"^\s*【(?:答案|解析|详解)】\s*(\d{1,2})\s*[．.、]"),
]
# 解析里的「见第X题」「参考第X题」是正常指代，不算串题
REF_OTHER = re.compile(r"(?:见|参考|同|如)\s*第\s*\d{1,2}\s*题")


def nums(txt):
    """取有意义数值：排除年份、排除重复"""
    s = set()
    for m in NUM.findall(txt or ""):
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
    seen_rid = collections.defaultdict(set)
    q = ("SELECT id, resource_id, seq, qtype, stem, analysis, txt_bad FROM questions "
         "WHERE analysis IS NOT NULL AND length(analysis) >= 24 "
         "AND stem IS NOT NULL AND length(stem) >= 16")
    for r in c.execute(q):
        tot += 1
        an = r["analysis"]
        seq = r["seq"] or 0
        # 解析开头若是「【答案】…」跳过去再找题号
        head = re.sub(r"^\s*【(?:答案|解析|详解)】", "", an).strip()
        for pat in A_HEAD[:2]:
            m = pat.match(head)
            if m:
                n = int(m.group(1))
                if seq and n != seq and 0 < n <= 40 and not REF_OTHER.search(an[:40]):
                    A.append({"id": r["id"], "rid": r["resource_id"], "seq": seq, "head_no": n,
                              "stem": (r["stem"] or "")[:70], "an": an[:110]})
                    seen_rid[r["resource_id"]].add("A")
                break
        # B 类数值证
        sn = nums(r["stem"])
        meaningful = [x for x in sn if x >= 3 or x != int(x)]
        if len(meaningful) >= 2:
            an_n = nums(an)
            if not (set(meaningful) & an_n):
                B.append({"id": r["id"], "rid": r["resource_id"], "seq": seq,
                          "stem_n": sorted(meaningful)[:6],
                          "stem": (r["stem"] or "")[:70], "an": an[:110]})
                seen_rid[r["resource_id"]].add("B")
    json.dump({"A": A, "B": B}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("有解析可判的题 %d" % tot)
    print("A 题号对不上 %d 题 / %d 卷" % (len(A), len({x['rid'] for x in A})))
    print("B 数值全不沾 %d 题 / %d 卷" % (len(B), len({x['rid'] for x in B})))
    print("A∪B 共 %d 题 / %d 卷" % (len(A) + len(B), len(seen_rid)))
    print("\n【A 抽样 8】")
    for x in A[:8]:
        print(" #%s 卷%s seq=%s 解析头题号=%s\n   题干:%s\n   解析:%s"
              % (x["id"], x["rid"], x["seq"], x["head_no"], x["stem"], x["an"].replace("\n", " ")))
    print("\n【B 抽样 8】")
    for x in B[:8]:
        print(" #%s 卷%s seq=%s 题干数值=%s\n   题干:%s\n   解析:%s"
              % (x["id"], x["rid"], x["seq"], x["stem_n"], x["stem"], x["an"].replace("\n", " ")))


main()
