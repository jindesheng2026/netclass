# -*- coding: utf-8 -*-
import sqlite3, os, re, csv, collections
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row

IMG = re.compile(r"【IMG:[^】]*】")
PUNCT = re.compile(r"[\s（）()【】\[\]，,、；;：:．.。·\-—_/＝=+＋×÷°%＃#\"'？?！!～~|]")
LBL = re.compile(r"[（(]\s*[0-9]+\s*[)）]|[①②③④⑤⑥⑦⑧⑨⑩]")
# 非答案残文词（整题答案就是这些词之一）
RELIC = {"页", "故选", "答案", "解析", "参考答案", "答案解析", "略", "无", "略解", "见解析", "见答案", "none", "null", "—", "-", "……", "。"}

def eff(a):
    if not a: return ""
    s = IMG.sub("", a); s = LBL.sub("", s); s = PUNCT.sub("", s)
    return s.strip()

rows = con.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,pickable
                      FROM questions WHERE pickable=1""").fetchall()
buckets = collections.Counter(); samples = []
for r in rows:
    qt = r["qtype"] or ""
    if qt in ("choice", "multi", "judge"):
        continue
    ae = eff(r["answer"])
    if not ae:
        continue
    hit = None
    if ae.lower() in {x.lower() for x in RELIC}:
        hit = "纯残文词"
    elif re.fullmatch(r"[0-9０-９]{1,3}\s*页", ae):
        hit = "页码残片"
    elif re.fullmatch(r"[0-9０-９]{1,3}\s*分", ae):
        hit = "分值残片"
    if not hit:
        continue
    buckets[hit] += 1
    if len(samples) < 60:
        samples.append((r["id"], r["resource_id"], r["qtype"],
                        (r["stem"] or "").replace("\n", " ")[:70],
                        (r["answer"] or "").replace("\n", " ")[:24],
                        (r["analysis"] or "").replace("\n", " ")[:30]))

print("在池非选判题答案残文：")
for k, n in buckets.most_common():
    print("  %-12s %d" % (k, n))
out = os.path.join(ROOT, "data", "export", "d518_ans_relic.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow([u"题ID", u"卷ID", u"题型", u"题干", u"答案", u"解析"])
    for x in samples:
        w.writerow(x)
print("台账:", out)
for x in samples[:25]:
    print("  #%d rid=%s %s | 答:%s | 析:%s" % (x[0], x[1], x[2], x[4], x[5]))
con.close()
