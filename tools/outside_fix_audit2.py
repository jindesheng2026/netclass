# -*- coding: utf-8 -*-
"""只读汇总：遗留各档学科/答案/可修性。不写库。"""
import sqlite3, csv, os, re, collections

ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect(r"file:%s\data\app.db?mode=ro" % ROOT, uri=True)
con.row_factory = sqlite3.Row

def load(fn):
    return list(csv.DictReader(open(os.path.join(EXP, fn), encoding="utf-8-sig")))

bucket = load("outside_bucket_20261217_1439.csv")
tk = load("outside_tightkeep_20261217_1443.csv")

def rows_of(rows, bucket=None, flag=None):
    out = []
    for r in rows:
        if bucket and r["bucket"] != bucket: continue
        if flag and r["flag"] != flag: continue
        out.append(r)
    return out

SUBJ = "left join resources rs on rs.id=q.resource_id"
def qinfo(qid):
    d = con.execute("SELECT q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,rs.subject "
                    "FROM questions q "+SUBJ+" WHERE q.id=?", (qid,)).fetchone()
    return d

def summ(label, rows):
    n=len(rows); ans=0; subj=collections.Counter(); long=0
    for r in rows:
        d=qinfo(r["qid"])
        if not d: continue
        subj[(d["subject"] or "?")[:6]] += 1
        if (d["answer"] or "").strip(): ans += 1
    print(f"\n## {label}  题数 {n}  有答案 {ans}  无答案 {n-ans}")
    print("  学科:", dict(subj.most_common(6)))

summ("FIX img_head", rows_of(bucket,"FIX","img_head"))
summ("FIX analysis_mixed", rows_of(bucket,"FIX","analysis_mixed"))
summ("FIX missing_script", rows_of(bucket,"FIX","missing_script"))
summ("FIX anl_swallow", rows_of(bucket,"FIX","anl_swallow"))
summ("IMG img_ref_absent", rows_of(bucket,"IMG","img_ref_absent"))
summ("WARN stem_long", rows_of(bucket,"WARN","stem_long"))

# analysis_mixed 可清尾初判
TM = re.compile(r"题型\s*[一二三四五六七八九十]+")
am = rows_of(bucket,"FIX","analysis_mixed")
fix_ok=0; fix_no=0; no_mark=0
for r in am:
    d=qinfo(r["qid"]); a=d["analysis"] or ""
    m=TM.search(a)
    if not m: no_mark+=1; continue
    head=a[:m.start()].strip()
    if len(head)>=15: fix_ok+=1
    else: fix_no+=1
print(f"\nanalysis_mixed 清尾初判: 前段可留 {fix_ok} / 前段过短 {fix_no} / 无题型标记 {no_mark}")

# anl_swallow 3 条详情
print("\n## anl_swallow 详情:")
for r in rows_of(bucket,"FIX","anl_swallow"):
    d=qinfo(r["qid"])
    print("--",r["qid"],d["subject"],"ans=",repr((d["answer"] or "")[:15]))
    print("   S:",(d["stem"] or "")[:70].replace("\n"," "))
    print("   N:",(d["analysis"] or "")[:90].replace("\n"," "))

# tightkeep 去向
print("\n## 剔出集 1548 去向:")
print(dict(collections.Counter(r["tight"] for r in tk)))
for t in sorted(set(r["tight"] for r in tk)):
    sub=[r for r in tk if r["tight"]==t]
    ans=sum(1 for r in sub if qinfo(r["qid"]) and (qinfo(r["qid"])["answer"] or "").strip())
    print(f"  {t}: {len(sub)} 有答案 {ans}")
