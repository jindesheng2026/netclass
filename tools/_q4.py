# -*- coding: utf-8 -*-
import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for qid in (1176815, 1176820, 1176813, 1176826, 1178469, 1178480, 1178483):
    r = c.execute("select id,seq,stem,images,cond_bad from questions where id=?", (qid,)).fetchone()
    s = re.sub(r'[ \t]*【IMG:([^】]+)】[ \t]*', '', r[2] or '').replace('\n',' ')
    print("#%s seq%s cond_bad=%s" % (r[0], r[1], r[4]))
    print("   题干:", s[:150])
    print("   旧图:", r[3])
    print()
