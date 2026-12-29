# -*- coding: utf-8 -*-
"""干跑 issue_gate 的 R07 补选项分支：跑完立刻回滚，只验证逻辑。"""
import os, sys, json, sqlite3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import issue_gate

RID = 19098
DBP = os.path.join(ROOT, 'data', 'app.db')
c = sqlite3.connect(DBP, timeout=60)
c.row_factory = sqlite3.Row
before = {r['id']: (r['pickable'], r['options']) for r in
          c.execute('SELECT id,pickable,options FROM questions WHERE resource_id=?', (RID,))}
print('卷 %d 共 %d 题' % (RID, len(before)))

nb, nf = issue_gate.apply(c, RID, source='selftest')
c.commit()
print('apply -> block %d / fixed %d' % (nb, nf))
for r in c.execute('SELECT id,pickable,options FROM questions WHERE resource_id=? ORDER BY id', (RID,)):
    b = before.get(r['id'])
    if (r['pickable'], r['options']) != b:
        print('  变：#%s pickable %s->%s  选项 %s' % (r['id'], b[0], r['pickable'],
            (r['options'] or '')[:90]))
for r in c.execute("SELECT qid,flag,sev FROM quality_flags WHERE rid=? AND source='selftest'", (RID,)):
    print('  flag #%s %s sev%s' % (r['qid'], r['flag'], r['sev']))

# 回滚
sets = {}
for qid, (p, o) in before.items():
    sets.setdefault((p, o), []).append(qid)
for (p, o), ids in sets.items():
    c.execute('UPDATE questions SET pickable=?, options=? WHERE id IN (%s)' % ','.join(map(str, ids)), (p, o))
c.execute("DELETE FROM quality_flags WHERE rid=? AND source='selftest'", (RID,))
c.commit()
print('已回滚')
diff = 0
for r in c.execute('SELECT id,pickable,options FROM questions WHERE resource_id=?', (RID,)):
    if (r['pickable'], r['options']) != before.get(r['id']):
        diff += 1
print('回滚后仍有差异的题：%d' % diff)
