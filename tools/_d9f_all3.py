# -*- coding: utf-8 -*-
"""第三轮（收敛轮）：统一判据 supfix，纯库内，证据与约束都取整题三字段
python tools/_d9f_all3.py [apply]
"""
import os, sys, json, sqlite3, collections, datetime
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, 'tools'))
import supfix
APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
rows = cur.execute("""SELECT q.id,q.stem,q.options,q.analysis FROM questions q JOIN resources r ON q.resource_id=r.id
 WHERE q.qtype='choice' AND (r.subject LIKE '%数学%' OR r.name LIKE '%数学%')""").fetchall()
stat = collections.Counter(); bak = []; chg = 0
for qid, stem, opts, ana in rows:
    up, down = supfix.sup_ctx(''.join(x or '' for x in (stem, opts, ana)))
    if not up:
        continue
    upd = {}
    for f, val in (('stem', stem), ('options', opts), ('analysis', ana)):
        if not val:
            continue
        nv, hit, skip = supfix.fix_text(val, up, down)
        for k, v in skip.items():
            stat['skip_' + k] += v
        if hit:
            upd[f] = nv; stat[f] += hit
    if upd:
        chg += 1
        if APPLY:
            bak.append({'id': qid, 'stem': stem, 'options': opts, 'analysis': ana})
            cur.execute('UPDATE questions SET %s WHERE id=?' % ', '.join('%s=?' % k for k in upd),
                        list(upd.values()) + [qid])
print('%s 可改题 %d 处%s' % ('APPLY' if APPLY else 'DRY', chg, dict(stat)))
if APPLY:
    con.commit()
    bp = os.path.join(BASE, 'data', 'backup', 'D9F3_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    json.dump(bak, open(bp, 'w', encoding='utf-8'), ensure_ascii=False)
    print('备份', bp)
con.close()
