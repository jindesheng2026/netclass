# -*- coding: utf-8 -*-
import sqlite3, os, re, csv, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row

# 类型A：方程组下标拍平散落（含下标且题干/解析换行、出现孤立下标数字行）
# 类型B：方程右侧括号前丢分数系数（＝后直接跟左括号，括号前无数字/分数/字母系数）
rowA=[]; rowB=[]
n=0
for r in c.execute("SELECT id,resource_id,seq,qtype,stem,answer,analysis,has_answer,pickable,is_final FROM questions"):
    n+=1
    s=r['stem'] or ''; a=r['analysis'] or ''; ans=r['answer'] or ''
    blob=s+"\n"+a
    # A: 含下标 ₁/₂ 且存在跨行散落（行内只剩数字 1/2/下标）
    if ('₁' in blob or '₂' in blob):
        lines=[ln.strip() for ln in blob.split("\n") if ln.strip()]
        loose=[ln for ln in lines if re.fullmatch(r'[12１２]+', ln) or re.fullmatch(r'[₁₂]+', ln)]
        if loose and ('方程组' in s or '换元' in a or '整体代换' in a):
            rowA.append((r['id'],r['resource_id'],r['seq'],r['qtype'],r['has_answer'],r['pickable'],r['is_final'],' / '.join(loose)[:20],s[:70].replace("\n"," ")))
    # B: 方程/等式 ＝( 直接接括号，括号前不是数字、/、字母系数
    for m in re.finditer(r'＝\s*\(([^)]*)\)', s):
        pre=s[max(0,m.start()-3):m.start()]
        pre=pre.replace(' ','')
        if pre[-1:] not in '0123456789/abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ':
            rowB.append((r['id'],r['resource_id'],r['seq'],r['qtype'],r['has_answer'],r['pickable'],r['is_final'],pre[-3:],s[:70].replace("\n"," ")))
            break
print("total",n)
print("A 方程组下标拍平",len(rowA))
print("B 括号前丢系数",len(rowB))

with open(r"data\export\_r87_scan_A_raw.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","rid","seq","qtype","ha","pk","fin","loose","stem"])
    w.writerows(rowA)
with open(r"data\export\_r87_scan_B_raw.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","rid","seq","qtype","ha","pk","fin","pre","stem"])
    w.writerows(rowB)
c.close()
