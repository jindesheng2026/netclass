# -*- coding: utf-8 -*-
import json,re,sqlite3,os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True); con.row_factory=sqlite3.Row
TAG=re.compile(r"课堂练习|巩固训练|基础过关|专项训练|随堂练习|课后作业|变式训练|例题|页\s*\d+|第\s*\d+\s*题")
CHAP=re.compile(r"\s\d+(?:[.．·]\d+)+\s*《?[一-龥][^【】《》]*》?\s*$")
CHAP_LOOSE=re.compile(r"\s\d+[.．·]\d+\s*《?[一-龥][一-龥【】IMG]*")
for r in con.execute("SELECT id,options FROM quality_flags f JOIN questions q ON q.id=f.qid WHERE f.active=1 AND f.flag='opt_resid'"):
    for o in json.loads(r["options"]):
        print(r["id"],"TAG=",bool(TAG.search(o)),"CHAP=",bool(CHAP.search(o)),"LOOSE=",bool(CHAP_LOOSE.search(o)),repr(o[:70]))
con.close()
