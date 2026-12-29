# -*- coding: utf-8 -*-
import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("select id, resource_id, stem from questions where pickable=1 and (stem like '%公众号%' or stem like '%微信%' or stem like '%深学汇%')").fetchall()
print("候选 %d 题" % len(rows))
# 结构判据：末尾 320 字里同时出现「学年/学期/考试」类卷头 与 「整理/关注/加微信/获取」
P_HEAD = re.compile(r'(20\d\d|学年|学期|模拟|统考|质检|调研|期中|期末|中考|月考|联考)')
P_TAIL = re.compile(r'(整理|关注|加微信|微信[:：]|公众号|获取|更多|资料|侵权|删除)')
hits = []
for qid, rid, s in rows:
    tail = s[-320:]
    if P_HEAD.search(tail) and P_TAIL.search(tail):
        hits.append((qid, rid, tail.replace('\n', ' ')))
print("结构判据命中 %d 题" % len(hits))
for qid, rid, t in hits[:20]:
    print("\n#%s 卷%s" % (qid, rid))
    print("   ", t[-190:])
c.close()
