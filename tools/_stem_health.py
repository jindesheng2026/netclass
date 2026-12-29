# -*- coding: utf-8 -*-
import sqlite3, re, os, json, collections, csv
DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
c = sqlite3.connect(DB)
rows = c.execute("""select q.id, q.resource_id, q.seq, q.qtype, q.stem, q.options, q.answer, q.analysis,
                           q.images, q.has_answer, r.subject, r.name, r.ext
                    from questions q join resources r on q.resource_id=r.id
                    where q.pickable=1 and r.subject in ('数学','物理','化学')""").fetchall()
print("扫描数理化池内题", len(rows), flush=True)
SRC = re.compile(r"^(?:（[^）]{4,60}）|\([^)]{4,60}\))")
real = lambda t: sum(1 for ch in t if ch.isalnum())
ANS_IN = re.compile(r"(故选\s*[:：]|答案\s*[:：]\s*[A-D]|^答\s*[:：])")
HEADER = re.compile(r"(第\s*\d+\s*页|共\s*\d+\s*页|微信公众号|扫码关注|班级[:：]|姓名[:：]|学号[:：])")
BADCH = re.compile(r"[\ufffd\ue000-\uf8ff]")
DUP = re.compile(r"([，。、；：）】])\1{2,}")
LAZY = re.compile(r"(图\s*略|答案\s*略|见答案|略$)")
issues = collections.defaultdict(list)
imgmiss = 0
for qid, rid, seq, qt, st, op, an, al, im, ha, subj, name, ext in rows:
    s = st or ""
    o = op or ""
    body = s
    plain = re.sub(r"【IMG:[^】]*】", "", body)
    plain = re.sub(r"[\s\.．，,、；;：:（）()\-—_]+", "", plain)
    hasimg = "【IMG:" in body
    if real(plain) < 8 and not hasimg:
        issues["题干空壳"].append((qid, rid, seq, subj, s[:60]))
    if ANS_IN.search(s) and len(s) > 20:
        issues["题干含答案"].append((qid, rid, seq, subj, s[:70]))
    if HEADER.search(s):
        issues["页眉页脚残留"].append((qid, rid, seq, subj, HEADER.search(s).group(0)))
    if BADCH.search(s + o + (al or "")):
        issues["乱码字符"].append((qid, rid, seq, subj, (s + o)[:50]))
    if DUP.search(s):
        issues["标点重复"].append((qid, rid, seq, subj, DUP.search(s).group(0) + " @ " + s[max(0,DUP.search(s).start()-10):DUP.search(s).start()+6]))
    if LAZY.search(s):
        issues["图略/答案略"].append((qid, rid, seq, subj, s[-50:]))
    try:
        ims = json.loads(im) if im else []
    except Exception:
        ims = []
    for fn in ims:
        p = os.path.join(MEDIA, str(rid), fn)
        if not os.path.exists(p):
            issues["配图文件缺失"].append((qid, rid, seq, subj, fn)); imgmiss += 1; break
    try:
        ops = json.loads(o) if o else []
    except Exception:
        ops = []
    if qt in ("choice", "multi") and 0 < len(ops) < 3:
        issues["选项不足三项"].append((qid, rid, seq, subj, "%d项" % len(ops)))
    if ha == 0 and an and an.strip():
        issues["答案存在但标记无答案"].append((qid, rid, seq, subj, an[:30]))
print("\n== 命中汇总 ==", flush=True)
tot = 0
for k, v in sorted(issues.items(), key=lambda x: -len(x[1])):
    vol = len(set(x[1] for x in v)); tot += len(v)
    print("  %-14s 题%-7s 卷%s" % (k, len(v), vol), flush=True)
print("  合计", tot, flush=True)
p = r"E:\jin\netclass\data\export\数理化体检_20261205.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["问题类型","题id","卷id","seq","学科","证据"])
    for k, v in issues.items():
        for x in v: w.writerow([k] + list(x))
print("->", p, flush=True)
