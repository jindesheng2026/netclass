# -*- coding: utf-8 -*-
"""全库扫描：页眉「页」残留 + 公式拍扁（孤行数字/空公式）两类坏相
只读，落 data\_txtbad_scan.json
"""
import os, re, sys, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

# A. 页眉残留：出现「页」单独成行，或行尾紧接「页」
HDR = re.compile(r"(^|\n)\s*页\s*($|\n)")
HDR2 = re.compile(r"\n\s*页\s*\n\s*[^\n]{4,60}(解析版|教师版|答案)")

# B. 空心公式：𝑦 = 后面直接接中文/标点/空白（分式被拍掉）
EMPTYF = re.compile(r"[𝑦y]\s*=\s*(?=[，。；、,;）)]|\s*的|$|\n)")

# C. 分数孤行：整行只有 1~4 个短数字/字母片段
FRACLINE = re.compile(r"^[\s0-9a-zA-Z+\-−]{1,12}$")

stat = collections.Counter()
per_rid = collections.Counter()
hits = []
LIMIT = 40
for r in c.execute("SELECT q.id, q.resource_id, q.seq, r.subject, q.stem, q.answer, q.analysis FROM questions q JOIN resources r ON r.id=q.resource_id"):
    s = r["stem"] or ""; a = r["answer"] or ""
    tags = []
    if HDR.search(s) or HDR.search(a): tags.append("页眉页残")
    if HDR2.search(s) or HDR2.search(a): tags.append("页眉带卷名")
    if EMPTYF.search(s): tags.append("空心公式")
    lines = [x.strip() for x in s.split("\n")]
    fl = [x for x in lines if x and FRACLINE.match(x)]
    if len(fl) >= 2: tags.append("分数孤行")
    if tags:
        for t in tags:
            stat[t] += 1
        per_rid[r["resource_id"]] += 1
        if len(hits) < 100000:
            hits.append({"id": r["id"], "rid": r["resource_id"], "seq": r["seq"], "subj": r["subject"], "tags": tags})
print("坏相计数:", dict(stat))
print("命中题数(去重):", len(hits))
print("涉及卷数:", len(per_rid))
print("TOP 卷:", per_rid.most_common(10))
by = collections.Counter()
for h in hits:
    by[h["subj"]] += 1
print("按学科:", dict(by))
json.dump(hits, open(r"data\_txtbad_scan.json", "w", encoding="utf-8"), ensure_ascii=False)
print("落盘 data\\_txtbad_scan.json", len(hits))
