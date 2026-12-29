# -*- coding: utf-8 -*-
import sqlite3, os, re, csv, collections
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
IMG = re.compile(r"【IMG:[^】]*】")
PUNCT = re.compile(r"[\s（）()【】\[\]，,、；;：:．.。·\-—_/＝=+＋×÷°%＃#\"'？?！!～~|√]")

def fp(ana):
    if not ana: return ""
    s = IMG.sub("", ana); s = PUNCT.sub("", s)
    return s[:50]

rows = con.execute("""SELECT id,resource_id,seq,qtype,stem,answer,analysis,pickable
                      FROM questions WHERE pickable=1 AND analysis IS NOT NULL AND analysis<>''""").fetchall()
groups = collections.defaultdict(list)
for r in rows:
    k = fp(r["analysis"])
    if len(k) >= 20:
        groups[k].append(r)

dups = {k: v for k, v in groups.items() if len(v) > 1}
print("在池题", len(rows), " 解析指纹重复组", len(dups), " 涉及题", sum(len(v) for v in dups.values()))

out = os.path.join(ROOT, "data", "export", "d518_dup_ana.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow([u"指纹组", u"题ID", u"卷ID", u"题型", u"题干", u"答案", u"解析首句"])
    for i, (k, v) in enumerate(sorted(dups.items(), key=lambda kv: -len(kv[1]))):
        for r in v:
            w.writerow([i, r["id"], r["resource_id"], r["qtype"],
                        (r["stem"] or "").replace("\n", " ")[:60],
                        (r["answer"] or "").replace("\n", " ")[:20],
                        (r["analysis"] or "").replace("\n", " ")[:40]])
print("台账:", out)
# 抽样：重复最多的组
for k, v in sorted(dups.items(), key=lambda kv: -len(kv[1]))[:10]:
    print("--- 组 %d 题 ---" % len(v))
    for r in v:
        print("  #%d rid=%s | 干:%s | 答:%s" % (
            r["id"], r["resource_id"], (r["stem"] or "").replace("\n", " ")[:44],
            (r["answer"] or "").replace("\n", " ")[:14]))
con.close()
