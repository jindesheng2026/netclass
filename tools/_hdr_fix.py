# -*- coding: utf-8 -*-
"""页眉页脚残留清理：dry run / --write
判据（只删这几类，宁少勿错）：
 H1 整行就是「页」/「第 N 页」/「第 N 页 共 M 页」/「共 M 页」
 H2 整行「页」后面那行以（解析版/学生版/教师版）结尾
 H3 整行以（解析版/学生版/教师版）结尾，且短（≤40字）且含 讲/练习/作业/测试/专题/讲义/章/单元
"""
import os, re, sys, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
WRITE = "--write" in sys.argv

H_PAGE = re.compile(r"^(页|第\s*\d+\s*页(\s*共\s*\d+\s*页)?|共\s*\d+\s*页)$")
EDITION = re.compile(r"（(解析版|学生版|教师版|教师用版|答案版)）")
CHAPTER_WORD = re.compile(r"(讲|练习|作业|测试|专题|讲义|章|单元|检测|试卷)")

def clean(text):
    if not text:
        return text
    lines = text.split("\n")
    out = []
    removed = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if H_PAGE.match(s):
            removed.append(s)
            i += 1
            # H2：紧跟的卷名行一并删
            if i < len(lines):
                nxt = lines[i].strip()
                if nxt and len(nxt) <= 70 and EDITION.search(nxt):
                    removed.append(nxt)
                    i += 1
            continue
        if s and len(s) <= 45 and EDITION.search(s) and CHAPTER_WORD.search(s):
            removed.append(s)
            i += 1
            continue
        out.append(ln)
        i += 1
    # 收尾：去掉空行
    res = "\n".join(out)
    res = re.sub(r"\n{3,", "\n\n", res)
    return res.strip(), removed

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
stat = collections.Counter()
rows = []
for r in c.execute("SELECT id, resource_id, seq, stem, answer FROM questions"):
    ch = {}
    for f in ("stem", "answer"):
        v = r[f] or ""
        if not v:
            continue
        new, rem = clean(v)
        if rem:
            ch[f] = (v, new, rem)
            stat[f] += 1
            stat["删行_" + f] += len(rem)
    if ch:
        rows.append({"id": r["id"], "rid": r["resource_id"], "seq": r["seq"], "chg": ch})
print("命中题:", len(rows), "字段计数:", dict(stat))
json.dump(rows, open(r"data\_hdr_fix.json", "w", encoding="utf-8"), ensure_ascii=False)
print("落盘 data\\_hdr_fix.json")

for row in rows[:12]:
    for f, (old, new, rem) in row["chg"].items():
        print("\n--- 题%s(%s) 删 %s" % (row["id"], f, rem))
        print("  旧尾: %r" % old[-60:])
        print("  新尾: %r" % new[-60:])

if WRITE:
    import datetime
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bk = []
    for row in rows:
        for f, (old, new, rem) in row["chg"].items():
            bk.append({"qid": row["id"], "rid": row["rid"], "field": f, "old": old, "new": new, "removed": rem})
    json.dump(bk, open(r"data\backup\页眉清理_%s.json" % ts, "w", encoding="utf-8"), ensure_ascii=False)
    n = 0
    with c:
        for row in rows:
            for f, (old, new, rem) in row["chg"].items():
                c.execute("UPDATE questions SET %s=? WHERE id=?" % f, (new, row["id"]))
                n += 1
    print("写库字段数:", n, "备份 页眉清理_%s.json" % ts)
