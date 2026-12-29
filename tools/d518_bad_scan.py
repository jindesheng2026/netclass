# -*- coding: utf-8 -*-
import sqlite3, os, re, csv, collections
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row

IMG = re.compile(r"【IMG:[^】]*】")
PUNCT = re.compile(r"[\s（）()【】\[\]，,、；;：:．.。·\-—_/＝=+＋×÷°%＃#\"'？?！!～~|]")
LBL = re.compile(r"[（(]\s*[0-9]+\s*[)）]|[①②③④⑤⑥⑦⑧⑨⑩]")
CMP = re.compile(r"[√×对错是否正误]")

def ans_effective(a):
    if not a: return ""
    s = IMG.sub("", a)
    s = LBL.sub("", s)
    s = PUNCT.sub("", s)
    return s

def ana_effective(ana):
    if not ana: return ""
    s = IMG.sub("", ana)
    s = PUNCT.sub("", s)
    return s

rows = con.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,has_answer,pickable
                      FROM questions WHERE pickable=1""").fetchall()
print("在池", len(rows))

buckets = collections.Counter()
samples = collections.defaultdict(list)
for r in rows:
    qt = r["qtype"] or ""
    ae = ans_effective(r["answer"])
    an = ana_effective(r["analysis"])
    is_choice = qt in ("choice", "multi")
    is_judge = qt == "judge"
    ans_empty = len(ae) == 0
    ana_empty = len(an) == 0
    ana_short = len(an) < 30
    # 答案空壳排除选择/判断
    ans_bad = ans_empty and not is_choice and not is_judge
    if ans_bad: buckets["答案空壳(非选判)"] += 1
    if ana_empty: buckets["解析空壳"] += 1
    if ana_short: buckets["解析短<30"] += 1
    if ans_bad and ana_empty: buckets["双缺:答案+解析空壳"] += 1
    if ans_bad and ana_short: buckets["答案空壳+解析短"] += 1
    # 存样本
    def add(b, row, key):
        if len(samples[b]) < 20:
            samples[b].append((row["id"], row["resource_id"], row["qtype"],
                                (row["stem"] or "").replace("\n", " ")[:70],
                                (row["answer"] or "").replace("\n", " ")[:30],
                                (row["analysis"] or "").replace("\n", " ")[:30]))
    if ans_bad: add("答案空壳", r, "ans")
    if ana_empty: add("解析空壳", r, "ana")
    if ans_bad and ana_empty: add("双缺", r, "both")

print("--- 分桶 ---")
for k, n in buckets.most_common():
    print("  %-22s %d" % (k, n))

out = os.path.join(ROOT, "data", "export", "d518_bad_scan.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow([u"桶", u"题ID", u"卷ID", u"题型", u"题干", u"答案", u"解析"])
    for b, lst in samples.items():
        for x in lst:
            w.writerow([b, x[0], x[1], x[2], x[3], x[4], x[5]])
print("台账:", out)
for b, lst in samples.items():
    print("--- 抽样", b, "---")
    for x in lst[:8]:
        print("  #%d rid=%s %s | 答:%s | 析:%s" % (x[0], x[1], x[2], x[4], x[5]))
con.close()
