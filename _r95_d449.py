# -*- coding: utf-8 -*-
import csv, sqlite3, os, re
from collections import Counter, defaultdict
OUT=r"E:\jin\netclass\data\export"; DB=r"E:\jin\netclass\data\app.db"
p=os.path.join(OUT,"_p07_回源台账_20261216.csv")
rows=list(csv.DictReader(open(p,encoding="utf-8-sig")))
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()

def ans_kind(a):
    a=(a or "").strip()
    if not a: return "空"
    if "IMG" in a: return "答案图"
    if re.search(r"[Äíìîï]|[^\u4e00-\u9fa5A-Za-z0-9（）()．。、，；：\s\-+/=＝°√²³ⁿxXyYaAbBmn0-9]",a): return "疑似残文"
    return "文本"

by=defaultdict(list)
for r in rows: by[r["档位"]].append(r)
for tier,rs in by.items():
    print("="*95)
    print(f"{tier}  共 {len(rs)}")
    labels=Counter(r["问题标签"] for r in rs)
    print("  问题标签:",dict(labels))
    kinds=Counter(); scattered=0; stem_short=0; opts_bad=0; noans=0; miss=0
    for r in rs:
        q=cur.execute("SELECT stem,options,answer,has_answer,opts_bad FROM questions WHERE id=?",(r["id"],)).fetchone()
        if not q: miss+=1; continue
        kinds[ans_kind(q["answer"])]+=1
        if not q["has_answer"]: noans+=1
        if q["opts_bad"]: opts_bad+=1
        if (r["符号散落提示"] or "").strip(): scattered+=1
        if len((q["stem"] or "").strip())<10: stem_short+=1
    print("  答案形态:",dict(kinds),"| 无答案:",noans,"| 题干过短:",stem_short,"| 符号散落提示:",scattered,"| 库内缺题:",miss)
con.close()
