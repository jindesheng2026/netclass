# -*- coding: utf-8 -*-
"""行内页眉残留：删掉「页 20xx-20xx 学年…（学生版/解析版）」片段（整行则删行，行内则留一个空格）
用法：python _hdr2_fix.py [--write]
"""
import os, re, sys, json, datetime, sqlite3
os.chdir(r"E:\jin\netclass")
WRITE = "--write" in sys.argv
RE = re.compile(r'页\s*20\d\d\s*[-–—~至]\s*20\d\d\s*学年[^\n]{0,45}?(?:学生版|解析版|教师版)[）)]?')
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row


def rep_factory(v):
    def rep(m):
        s, e = m.start(), m.end()
        ls = v.rfind('\n', 0, s) + 1
        le = v.find('\n', e)
        le = len(v) if le < 0 else le
        left, right = v[ls:s], v[e:le]
        if not left.strip() and not right.strip():
            return '' if ls == 0 else '\n'
        if not right.strip() or not left.strip():
            return ''
        return ' '
    return rep


rows = []
for q in c.execute("SELECT id, resource_id, stem, answer, analysis FROM questions"):
    for fld in ("stem", "answer", "analysis"):
        v = q[fld]
        if not v or not RE.search(v):
            continue
        nv = RE.sub(rep_factory(v), v)
        nv = re.sub(r'[ \t]+\n', '\n', nv)
        nv = re.sub(r'\n{3,}', '\n\n', nv)
        nv = re.sub(r'[ \t]{2,}', ' ', nv)
        nv = nv.strip()
        if fld == "stem":
            nv = re.sub(r'\n{2,}', '\n', nv)      # 题干不留空行
        if nv != v:
            rows.append({"qid": q["id"], "rid": q["resource_id"], "field": fld, "old": v, "new": nv})

print("待改", len(rows), "字段，题", len({r['qid'] for r in rows}))
for r in rows[:12]:
    i = RE.search(r["old"]).start()
    print("---q%d %s\n  旧: …%s…\n  新: …%s…" % (r["qid"], r["field"],
          r["old"][max(0, i - 40):i + 70].replace("\n", "⏎"),
          r["new"][max(0, i - 40):i + 60].replace("\n", "⏎")))
if WRITE and rows:
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    p = r"data\backup\行内页眉_%s.json" % ts
    json.dump(rows, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    with c:
        for r in rows:
            c.execute("UPDATE questions SET %s=? WHERE id=?" % r["field"], (r["new"], r["qid"]))
    bad = sum(1 for r in rows if c.execute("SELECT %s FROM questions WHERE id=?" % r["field"], (r["qid"],)).fetchone()[0] != r["new"])
    print("写库", len(rows), "备份", p, "复核不一致", bad)
    left = 0
    for q in c.execute("SELECT stem, answer, analysis FROM questions"):
        for fld in ("stem", "answer", "analysis"):
            if q[fld] and RE.search(q[fld]):
                left += 1
    print("重扫残留", left)
