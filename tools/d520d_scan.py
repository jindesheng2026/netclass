# -*- coding: utf-8 -*-
# D520-D 答案纯文字占位/栏目名扫描
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
PLACE=re.compile(r'^(暂无|略|略解|见解析|见答案|解析|答案|参考答案|见详解|详见解析|省略|从略|见下|略\s*)$')
TITLE=re.compile(r'第[一二三四五六七八九十\d]+[章节]|提升卷|解析版|学生版|分层练习|真题|专题|清单|培优|学而思|Zxxk|学科网|21cnj|期中|期末|单元测试|页$')
hit=[]
for r in rows:
    a=(r["answer"] or "").strip()
    if not a: continue
    if IMG.search(a): continue
    na=qa._nz(a)
    if PLACE.match(na): hit.append((r,"占位词",na))
    elif TITLE.search(na) and len(na)<16: hit.append((r,"栏目/水印",na))
print("命中:",len(hit))
print("类型:",dict(collections.Counter(k for _,k,_ in hit)))
print("题型:",dict(collections.Counter(r["qtype"] for r,_,_ in hit)))
random.seed(21)
for r,k,na in random.sample(hit,min(24,len(hit))):
    print("\n#%d [%s] %s 答案:[%s]"%(r["id"],r["qtype"],k,na[:20]))
    print("  干:",(r["stem"] or "").replace("\n"," ")[:45])
con.close()
