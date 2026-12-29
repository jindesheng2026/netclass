# -*- coding: utf-8 -*-
"""放开 #13577 / #18863：题干已干净、解答完整 -> pickable=1"""
import os, sys, json, sqlite3, datetime
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRY = os.environ.get('APPLY', '0') != '1'
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
IDS = (13577, 18863)
for qid in IDS:
    r = cur.execute("SELECT id, length(stem), length(analysis), pickable, txt_bad FROM questions WHERE id=?", (qid,)).fetchone()
    print(r)
if DRY:
    print('[DRY]')
else:
    bak = os.path.join(BASE, 'data', 'backup', 'D9B_放开_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    snap = [{'id': q, 'pickable': cur.execute("SELECT pickable FROM questions WHERE id=?", (q,)).fetchone()[0]} for q in IDS]
    json.dump(snap, open(bak, 'w', encoding='utf-8'), ensure_ascii=False)
    print('备份', bak)
    cur.execute("UPDATE questions SET pickable=1 WHERE id IN (13577,18863)")
    con.commit()
    print('复核', cur.execute("SELECT id, pickable FROM questions WHERE id IN (13577,18863)").fetchall())
    print('可抽题', cur.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
con.close()
