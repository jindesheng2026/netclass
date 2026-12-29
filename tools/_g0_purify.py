# -*- coding: utf-8 -*-
"""把 3 道被写坏的题重新还原成纯文字（用修好的 clean_old），images 置空"""
import sys, os
APP = r"E:\jin\netclass"
sys.path.insert(0, APP)
sys.path.insert(0, os.path.join(APP, "tools"))
import importlib, _fix_g0_v2 as m
importlib.reload(m)
import sqlite3

QIDS = [1176808, 1176811, 1178482]
con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
for qid in QIDS:
    r = con.execute("select stem from questions where id=?", (qid,)).fetchone()
    if not r:
        print("无 #%s" % qid); continue
    new = m.clean_old(r[0])
    print("#%s -> %d 字 | 残留【%d 】%d" % (qid, len(new), new.count('【'), new.count('】')))
    print("   ", new[:150].replace('\n', ' '))
    con.execute("update questions set stem=?, images='[]', cond_bad=1 where id=?", (new, qid))
con.commit()
con.close()
print("完成")
