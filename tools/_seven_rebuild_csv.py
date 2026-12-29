# -*- coding: utf-8 -*-
"""从备份重建七科命中清单（供留档核对）"""
import sqlite3, json, re, gzip, csv, sys, glob
sys.stdout.reconfigure(encoding="utf-8")
bk = sorted(glob.glob(r"E:\jin\netclass\data\backup\_seven_del_*.jsonl.gz"))[-1]
BLEED = ("【思路","【分析","【解答","考点：","分析：","解答：","故选","思路点拨","点睛","解：","答案：")
SOL = re.compile(r'(故选|答案[：:]|解析[：:]|【分析】|【解答】)')
URL = re.compile(r'https?://|www\.[a-z0-9\-]+\.|\.com/|\.cn/|jyresource|speiyou', re.I)
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
subj = dict(con.execute("select id,subject from resources"))
def bc(t): return sum(1 for ch in t if 0x00A0 <= ord(ch) <= 0x024F or 0xE000 <= ord(ch) <= 0xF8FF or ord(ch) == 0xFFFD)
out = []
for line in gzip.open(bk, "rt", encoding="utf-8"):
    r = json.loads(line); s = r.get("subject") or subj.get(r.get("resource_id")) or ""
    stem = r.get("stem") or ""
    try: opts = [str(x) for x in json.loads(r["options"])] if r.get("options") else []
    except Exception: opts = []
    os_ = " ".join(opts); fl = set()
    if r.get("qtype") == "choice":
        low = 3 if s == "英语" else 4
        if 0 < len(opts) < low: fl.add("选项不足")
        elif len(opts) > 5: fl.add("选项多余")
        if any(b in os_ for b in BLEED) or any(len(o) > 100 for o in opts): fl.add("选项粘连")
        if len(opts) >= low and len(set(x.strip() for x in opts)) < len(opts): fl.add("选项重复")
    if SOL.search(stem): fl.add("题干混解析")
    if URL.search(stem + " " + os_): fl.add("残留网址")
    if bc(stem) >= 3: fl.add("乱码")
    out.append([s, "|".join(sorted(fl)), r["id"]])
p = r"E:\jin\netclass\data\export\七科体检命中_已删_20261206.csv"
with open(p, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["subject","flags","qid"]); w.writerows(out)
print("重建 %d 行 -> %s" % (len(out), p))
