# -*- coding: utf-8 -*-
"""重置本次 Q7 目录下已解析的卷，好让修正后的解析器重跑"""
import sqlite3, os, sys
ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
PAT = r'D:\资料库\01 教学资源\初中\七年级\数学%'
RUN = '--run' in sys.argv
c = sqlite3.connect(DB)
n_r = c.execute("select count(*) from resources where path like ? and parse_status<>'pending'", (PAT,)).fetchone()[0]
n_q = c.execute("select count(*) from questions where resource_id in (select id from resources where path like ?)", (PAT,)).fetchone()[0]
print('已解析卷 %d / 题 %d' % (n_r, n_q))
if not RUN:
    print('dry，未改动'); sys.exit(0)
c.execute("delete from questions where resource_id in (select id from resources where path like ?)", (PAT,))
c.execute("delete from question_fp where qid not in (select id from questions)")
c.execute("update resources set parse_status='pending', question_count=0, answer_count=0, quality=0, parse_msg=NULL where path like ?", (PAT,))
c.commit()
print('已重置 %d 卷 -> pending，全库题 %d' % (n_r, c.execute('select count(*) from questions').fetchone()[0]))
