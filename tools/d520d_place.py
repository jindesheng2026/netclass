# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
PLACE=re.compile(r'^(暂无|略|略解|见解析|见答案|解析|参考答案|见详解|详见解析|省略|从略|见下)$')
DRAW=re.compile(r'画|平移|旋转|对称|连线|连一连|分割|分成|作图|作图痕迹|描|涂|圈一|折叠|展开图|示意图|统计图|坐标系中画出|补全|补画|设计图|网格')
draw=[]; other=[]
for r in rows:
    a=(r["answer"] or "").strip()
    if not a or IMG.search(a): continue
    if not PLACE.match(qa._nz(a)): continue
    stem=r["stem"] or ""
    (draw if DRAW.search(stem) else other).append(r)
print("占位词总数:",len(draw)+len(other)," 作图题(正常):",len(draw)," 非作图缺答案:",len(other))
print("非作图题型:",dict(collections.Counter(r["qtype"] for r in other)))
random.seed(17)
for r in random.sample(other,min(24,len(other))):
    print("\n#%d [%s] 答:[%s]"%(r["id"],r["qtype"],qa._nz(r["answer"])[:10]))
    print("  干:",(r["stem"] or "").replace("\n"," ")[:48])
con.close()
