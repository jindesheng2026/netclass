# -*- coding: utf-8 -*-
"""七上数学：与库内同名卷逐题差异对比（题干/答案/选项/仅新解析有/仅库里有）"""
import csv, sqlite3, sys, json, re, collections

DB = r"E:\jin\netclass\data\app.db"
F = sys.argv[1] if len(sys.argv) > 1 else r"data\export\D7A_七上数学_20261209_144530.csv"

def norm(s):
    s = re.sub(r"【IMG:[^】]*】|【FIG:[^】]*】", "", s or "")
    return re.sub(r"[\s\u3000]", "", s)

def hz(s):
    return re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]", "", s or "")

from difflib import SequenceMatcher

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

rows = list(csv.DictReader(open(F, encoding="utf-8-sig")))
papers = [r for r in rows if r["kind"] == "paper"]

# 名称 → 库资源
names = [r["name"] for r in papers]
res = {}
for n in names:
    cur = con.execute("SELECT id,name,path,question_count FROM resources WHERE name=? AND subject='数学' ORDER BY id DESC", (n,))
    for x in cur.fetchall():
        res.setdefault(n, []).append(dict(x))

summary = []
detail = []
for r in papers:
    n = r["name"]
    lst = res.get(n, [])
    if not lst:
        r["diff"] = ""
        r["banknote"] = "库内无同名卷，无对比基准"
        continue
    rid = lst[0]["id"]
    qbank = con.execute("SELECT id,_num,seq,stem,answer,opts FROM questions WHERE resource_id=? ORDER BY seq,id", (rid,)).fetchall()
    if not qbank:
        r["diff"] = ""
        r["banknote"] = f"库内同名 rid={rid} 但无题目，无对比基准"
        continue
    # 库内按题号索引
    bank = collections.OrderedDict()
    for q in qbank:
        k = (q["_num"] or "").strip()
        bank.setdefault(k, []).append(dict(q))
    summary.append((n, rid, len(qbank)))
    r["banknote"] = f"对比基准 rid={rid} 库题 {len(qbank)}"

print("可对比卷数", len(summary))
for s in summary[:10]:
    print("  ", s)
con.close()
