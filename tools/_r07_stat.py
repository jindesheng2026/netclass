# -*- coding: utf-8 -*-
import sqlite3, os, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(r'E:\jin\netclass\data', 'app.db')); c.row_factory = sqlite3.Row
fix = [r[0] for r in c.execute("SELECT qid FROM _r07_bak_20261211 WHERE action='fix'")]
print('修好的 5 题，quality_flags 全量：')
for r in c.execute("SELECT qid,flag,sev,active,substr(detail,1,40) d FROM quality_flags WHERE qid IN (%s) ORDER BY qid"
                   % ','.join(map(str, fix))):
    print(' #%d %s sev=%s active=%s %s' % (r['qid'], r['flag'], r['sev'], r['active'], r['d']))
q = c.execute('SELECT count(*) FROM questions').fetchone()[0]
p = c.execute('SELECT count(*) FROM questions WHERE pickable=1').fetchone()[0]
print('全库 %d，在池 %d，出池 %d' % (q, p, q - p))
print('issue_r07_block 标记数：', c.execute("SELECT count(*) FROM quality_flags WHERE flag='issue_r07_block' AND active=1").fetchone()[0])
