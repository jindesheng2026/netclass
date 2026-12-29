# -*- coding: utf-8 -*-
"""清空未确认草稿（paper_drafts）。只删草稿表，不动 exams / questions / answers。
先整表备份到 data/_paper_drafts_bak.json，可回滚。"""
import sqlite3, json, os
os.chdir(r'E:\jin\netclass')
c = sqlite3.connect('data/app.db')
rows = [dict(zip([d[0] for d in c.execute('SELECT * FROM paper_drafts').description], r))
        for r in c.execute('SELECT * FROM paper_drafts')]
json.dump(rows, open('data/_paper_drafts_bak.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('备份 %d 张 → data/_paper_drafts_bak.json' % len(rows))
c.execute('DELETE FROM paper_drafts')
c.commit()
print('剩余草稿:', c.execute('SELECT COUNT(*) FROM paper_drafts').fetchone()[0])
print('exams 未受影响:', c.execute('SELECT COUNT(*) FROM exams').fetchone()[0], '场')
