# -*- coding: utf-8 -*-
"""验证 R06 入库复核：命中会不会只标记不出池，正常图题会不会误伤"""
import os, sys, sqlite3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.stdout.reconfigure(encoding='utf-8')
import issue_gate as IG

c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row

def snap(rid):
    pk = {r['id']: r['pickable'] for r in c.execute('SELECT id,pickable FROM questions WHERE resource_id=?', (rid,))}
    fl = {(r['qid'], r['flag']) for r in c.execute('SELECT qid,flag FROM quality_flags WHERE rid=?', (rid,))}
    return pk, fl

for rid in (728824, 740186, 19678, 19555):
    pk0, fl0 = snap(rid)
    nb, nf = IG.apply(c, rid, source='test')
    pk1, fl1 = snap(rid)
    new = sorted(fl1 - fl0)
    print('卷 %d：闸门报 出池 %d / 补选项 %d；新标记 %d 条；pickable 变化 %s' % (
        rid, nb, nf, len(new),
        [k for k in pk0 if pk0[k] != pk1.get(k)] or '无'))
    for qid, flag in new[:8]:
        d = c.execute('SELECT sev,detail FROM quality_flags WHERE qid=? AND flag=?', (qid, flag)).fetchone()
        print('   #%d %s sev=%s %s' % (qid, flag, d['sev'], (d['detail'] or '')[:72]))
    # 回滚
    for k in pk0:
        if pk0[k] != pk1.get(k):
            c.execute('UPDATE questions SET pickable=? WHERE id=?', (pk0[k], k))
    c.execute("DELETE FROM quality_flags WHERE rid=? AND source='test'", (rid,))
    c.commit()
print('测试写入已回滚')
