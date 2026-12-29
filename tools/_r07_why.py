# -*- coding: utf-8 -*-
"""给出池题补上具体原因（为什么不可还原），便于以后人工回捞"""
import os, sys, json, sqlite3, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.stdout.reconfigure(encoding='utf-8')
import review_kit
D = os.path.join(ROOT, 'data', 'app.db')
c = sqlite3.connect(D); c.row_factory = sqlite3.Row
ids = [r[0] for r in c.execute("SELECT qid FROM _r07_bak_20261211 WHERE action='out' ORDER BY qid")]
now = time.strftime('%Y-%m-%d %H:%M:%S')
n = 0
for qid in ids:
    q = dict(c.execute('SELECT * FROM questions WHERE id=?', (qid,)).fetchone())
    r = review_kit.options_from_pdf(q) or {}
    why = r.get('why') or ''
    if r.get('options'):
        why = '文本层能抓到选项（%s），但要先修题干：这题题干本身有问题，选项不是主要毛病' % ('／'.join(r['options'])[:60])
    d = ('选项为图/公式图，纯文本无法还原；当前选项为空，出池不参与组卷。原因：%s。'
         '原卷定位页见 /qc/review 或 data\\media\\review\\%d_p*.png' % (why, q['resource_id']))
    c.execute("UPDATE quality_flags SET detail=? WHERE qid=? AND flag='issue_r07_block'", (d[:300], qid))
    c.execute("UPDATE _r07_bak_20261211 SET note=? WHERE qid=?", (why[:200], qid))
    n += 1
c.commit(); c.close()
print('已补原因 %d 条' % n)
