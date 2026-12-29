# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=list(csv.reader(open(os.path.join(ROOT,"data","export","d519d_answer_tag.csv"),encoding="utf-8-sig")))
data=rows[1:]
# 回滚条件：新答案无数字、无数学符号/变量、无单位角度，纯中文短语
NUM=re.compile(r"[0-9]"); MATH=re.compile(r"[=<>≤≥±°∠△⊙∵∴⊥×÷√πxyzabmnkfgh]")
UNIT=re.compile(r"[cmkgm²度%]")
roll=[]
for qid,rid,qt,old,new in data:
    n=new
    if not NUM.search(n) and not MATH.search(n) and not UNIT.search(n):
        roll.append((qid,rid,qt,old,new))
print("疑似纯知识点空壳(待回滚):",len(roll))
for qid,rid,qt,old,new in roll[:40]:
    qid=int(qid)
    print("\n#%d [%s]"%(qid,qt))
    print("  旧:",repr(old[:50]))
    print("  新:",repr(new[:40]))
con.close()
