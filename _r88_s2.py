# -*- coding: utf-8 -*-
import csv, sqlite3, os, re
os.chdir(r"E:\jin\netclass")
rows=[r for r in csv.DictReader(open(r"data\export\_r88_scan_tail.csv",encoding="utf-8-sig")) if r['inpool']=='1']
print("在池",len(rows))
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
# 收紧：标题在 stem 或 analysis 最后一行，且末行很短（<=12 字）或标题后直接跟「数字．」序号
tight=[]
for r in rows:
    qid=int(r['id']); q=c.execute("SELECT stem,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    for fld,txt in (("stem",q['stem']),("analysis",q['analysis'])):
        if not txt: continue
        last=[ln.strip() for ln in txt.split("\n") if ln.strip()][-1]
        if any(t in last for t in ["巩固训练","巩固练习","巩固提高","强化训练","课后训练","拓展训练","跟踪训练","能力提升","变式训练"]):
            # 末行只剩标题 或 标题后接序号残文
            if re.fullmatch(r'[^\d．。]{2,8}[\s\d．.]*', last) and len(last)<=14:
                tight.append((qid,r['rid'],r['seq'],r['qtype'],fld,last[:20]))
            break
print("收紧",len(tight))
for x in tight[:30]: print(x)
c.close()
