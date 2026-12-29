# -*- coding: utf-8 -*-
"""七科（英语/语文/生物/历史/地理/道法/科学）文本体检——只统计，不改库
判据沿用 D173，去掉只对数学/物理成立的「运算符缺项」「根式无根号」
"""
import sqlite3, json, re, sys, csv, random, collections
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
BLEED = ("【思路","【分析","【解答","考点：","分析：","解答：","故选","思路点拨","点睛","解：","答案：")
SOL = re.compile(r'(故选|答案[：:]|解析[：:]|【分析】|【解答】)')
SUBJ = ["英语","语文","生物","历史","地理","道法","科学"]
hits = []; stat = {}
for subj in SUBJ:
    n = 0; c = collections.Counter()
    for r in con.execute("""select q.id,q.qtype,q.stem,q.options,q.answer from questions q join resources r
                            on q.resource_id=r.id where r.subject=?""", (subj,)):
        n += 1
        stem = r["stem"] or ""
        try: opts = [str(x) for x in json.loads(r["options"])] if r["options"] else []
        except Exception: opts = []
        optstr = " ".join(opts); fl = []
        if r["qtype"] == "choice":
            low = 3 if subj == "英语" else 4        # 英语听力常见三选一
            if 0 < len(opts) < low: fl.append("选项不足")
            elif len(opts) > 5: fl.append("选项多余")
            if any(b in optstr for b in BLEED) or any(len(o) > 100 for o in opts): fl.append("选项粘连解析")
            if len(opts) >= low and len(set(x.strip() for x in opts)) < len(opts): fl.append("选项重复")
        if SOL.search(stem): fl.append("题干混解析")
        if fl:
            for x in set(fl): c[x] += 1
            hits.append((subj, "|".join(sorted(set(fl))), int(r["id"]), r["qtype"], len(opts)))
    stat[subj] = (n, c)
print("%-4s %7s %7s  %s" % ("科目", "总题", "命中", "按判据"))
for subj in SUBJ:
    n, c = stat[subj]
    h = sum(1 for x in hits if x[0] == subj)
    print("%-4s %7d %7d  %s" % (subj, n, h, dict(c.most_common())))
print("合计命中", len(hits))
p = r"E:\jin\netclass\data\backup\_seven_hits_20261206.csv"
with open(p, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["subject", "flags", "qid", "qtype", "opts"])
    w.writerows(hits)
print("清单 ->", p)
random.seed(7)
for subj in SUBJ:
    for flag in ("选项不足", "选项粘连解析", "题干混解析", "选项多余", "选项重复"):
        ids = [x[2] for x in hits if x[0] == subj and flag in x[1]]
        if not ids: continue
        print("== %s %s %d 例" % (subj, flag, len(ids)))
        for qid in random.sample(ids, min(2, len(ids))):
            r = con.execute("select stem,options from questions where id=?", (qid,)).fetchone()
            print("   #%s %s" % (qid, (r["stem"] or "")[:60].replace("\n", " / ")))
            try:
                for o in (json.loads(r["options"]) or [])[:4]: print("      -", str(o)[:56].replace("\n", " "))
            except Exception: pass
