# -*- coding: utf-8 -*-
"""数学题文本体检：逐题判「PDF/OCR 数学符号丢失」类坏文本（只统计，不改库）"""
import sqlite3, json, re, time, sys, io
sys.stdout.reconfigure(encoding="utf-8")
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row

RE_OP = re.compile(r'([+\-×÷])\s*(=|$|[，。；)）])|(^|[（(，,；;])\s*([+\-×÷=])\s*(?=[=+\-×÷]|$)')
RE_OP2 = re.compile(r'\s[+\-×÷]\s+')
RE_EP = re.compile(r'(\(\s*\)|（\s*）)\s*(\(\s*\)|（\s*）)')
RE_TAILTOK = re.compile(r'\n\s*[a-zA-Z0-9]{1,2}\s*$')

stats = {}
flag_rows = []
t0=time.time()
rows = con.execute("""select q.id,q.qtype,q.stem,q.options,q.analysis
  from questions q join resources r on q.resource_id=r.id
  where r.subject='数学'""")
n=0
for r in rows:
    n+=1
    stem = r["stem"] or ""
    try: opts = json.loads(r["options"]) if r["options"] else []
    except Exception: opts = []
    optstr = " ".join(str(x) for x in opts if isinstance(x,str))
    flags=[]
    if ("根式" in stem or "根号" in stem) and "√" not in stem and "√" not in optstr: flags.append("无根号")
    if RE_OP.search(stem) or RE_OP.search(optstr): flags.append("运算符缺项")
    if RE_EP.search(stem) or RE_EP.search(optstr): flags.append("空括号连排")
    if r["qtype"]=="choice" and len(opts)!=4: flags.append("选项数异常")
    if any(len(str(x))>80 for x in opts): flags.append("选项粘连")
    if RE_TAILTOK.search(stem): flags.append("行尾残字")
    if flags:
        for f in flags: stats[f]=stats.get(f,0)+1
        flag_rows.append((r["id"], "|".join(flags)))
    if n % 100000 == 0:
        print("...", n, "命中", len(flag_rows), "%.0fs"%(time.time()-t0)); sys.stdout.flush()
print("数学题总数:", n, "命中:", len(flag_rows), "%.0fs"%(time.time()-t0))
for k,v in sorted(stats.items(), key=lambda x:-x[1]): print("  %s: %d" % (k,v))
import csv
with open(r"E:\jin\netclass\data\export\数学文本体检_20261206.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["qid","flags"]); w.writerows(flag_rows)
print("CSV ->", r"E:\jin\netclass\data\export\数学文本体检_20261206.csv")
