# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=list(csv.reader(open(os.path.join(ROOT,"data","export","d519d_answer_tag.csv"),encoding="utf-8-sig")))
data=rows[1:]
NUM=re.compile(r"[0-9]"); MATH=re.compile(r"[=<>≤≥±°∠△⊙∵∴⊥×÷√π]")
# 原答案整体是知识点标签：含【知识点】且剥标签后无数字/数学符号，主体为知识点描述
roll=[]
for qid,rid,qt,old,new in data:
    has_tag="【知识点】" in old or "【难度】" in old
    if not has_tag: continue
    if not NUM.search(old) and not MATH.search(old):
        # 无数字无符号：纯概念答案 或 纯知识点标签
        # 纯知识点标签：新值是残词（以"的/断/式子"开头）或旧值整行标签
        if re.search(r"【知识点】",old) and not re.search(r"[。！？；：]",old):
            roll.append((int(qid),rid,qt,old,new))
print("整体知识点标签(回滚):",len(roll))
for qid,rid,qt,old,new in roll:
    print("  #%d [%s] 旧:[%s] 新:[%s]"%(qid,qt,old[:34],new[:24]))
con.close()
