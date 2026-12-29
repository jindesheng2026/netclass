# -*- coding: utf-8 -*-
"""七科体检合计（五判据 + 乱码 + 残留网址），输出统一清单"""
import sqlite3, json, re, sys, csv, collections
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
BLEED = ("【思路","【分析","【解答","考点：","分析：","解答：","故选","思路点拨","点睛","解：","答案：")
SOL = re.compile(r'(故选|答案[：:]|解析[：:]|【分析】|【解答】)')
URL = re.compile(r'https?://|www\.[a-z0-9\-]+\.|\.com/|\.cn/|jyresource|speiyou', re.I)
SUBJ = ["英语","语文","生物","历史","地理","道法","科学"]
def bad_chars(t):
    return sum(1 for ch in t if 0x00A0 <= ord(ch) <= 0x024F or 0xE000 <= ord(ch) <= 0xF8FF or ord(ch) == 0xFFFD)
hits = []; per = collections.Counter(); per_sub = collections.Counter()
for subj in SUBJ:
    for r in con.execute("""select q.id,q.qtype,q.stem,q.options from questions q join resources r
                            on q.resource_id=r.id where r.subject=?""", (subj,)):
        stem = r["stem"] or ""
        try: opts = [str(x) for x in json.loads(r["options"])] if r["options"] else []
        except Exception: opts = []
        os_ = " ".join(opts); fl = set()
        if r["qtype"] == "choice":
            low = 3 if subj == "英语" else 4
            if 0 < len(opts) < low: fl.add("选项不足")
            elif len(opts) > 5: fl.add("选项多余")
            if any(b in os_ for b in BLEED) or any(len(o) > 100 for o in opts): fl.add("选项粘连")
            if len(opts) >= low and len(set(x.strip() for x in opts)) < len(opts): fl.add("选项重复")
        if SOL.search(stem): fl.add("题干混解析")
        if URL.search(stem + " " + os_): fl.add("残留网址")
        if bad_chars(stem) >= 3: fl.add("乱码")
        if fl:
            for x in fl: per[x] += 1; per_sub[subj] += 1
            hits.append((subj, "|".join(sorted(fl)), int(r["id"])))
print("判据分布:", dict(per.most_common()))
print("分科:", dict(per_sub.most_common()))
print("合计命中", len(hits))
p = r"E:\jin\netclass\data\backup\_seven_hits_final_20261206.csv"
with open(p, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["subject","flags","qid"]); w.writerows(hits)
print("清单 ->", p)
