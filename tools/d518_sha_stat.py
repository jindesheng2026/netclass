# -*- coding: utf-8 -*-
import sys, os, sqlite3, collections, re
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
import qa
con = sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
res = qa.close_gate(con, ledger=None, apply_=False)
drop = res["drop"]
sev_c = collections.Counter(); type_c = collections.Counter()
for x in drop:
    sev_c[x[3]] += 1
    det = str(x[4])
    if u"空壳占位" in det: type_c[u"空壳占位"] += 1
    elif u"符号塌陷残片" in det: type_c[u"符号塌陷残片"] += 1
    elif u"括号未闭" in det: type_c[u"括号未闭"] += 1
    elif u"坐标残片" in det: type_c[u"坐标残片"] += 1
    elif u"比例式碎片" in det: type_c[u"比例式碎片"] += 1
    elif u"截断后题干" in det: type_c[u"截后题干过短"] += 1
    elif u"板块标题" in det: type_c[u"板块标题"] += 1
    else: type_c[u"其他"] += 1
print("sev 分布:", dict(sev_c))
print("类型分布:")
for k,v in type_c.most_common(): print("  %-12s %d" % (k,v))
con.close()
