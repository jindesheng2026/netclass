# -*- coding: utf-8 -*-
import sys, os, sqlite3, collections
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
import qa
con = sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
res = qa.close_gate(con, ledger=None, apply_=False)
stale=res["stale"]
c=collections.Counter(x[2] for x in stale)
print("stale", len(stale))
for k,v in c.most_common(): print("  %-20s %d" % (k,v))
con.close()
