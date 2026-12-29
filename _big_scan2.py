# -*- coding: utf-8 -*-
"""实测：21805 候选里到底有多少题真渲染出 280px"""
import sys, csv, random
sys.path.insert(0, r'E:\jin\netclass')
import app, db

MARK = 'min(18em,280px)'
CSV = r'E:\jin\netclass\data\export\图片太大_661档_候选_20261214.csv'

with open(CSV, encoding='utf-8-sig') as f:
    ids = [int(r['题号']) for r in csv.DictReader(f)]
print('候选', len(ids))
random.seed(7)
sample = random.sample(ids, min(400, len(ids)))

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        real, cnt_img = 0, 0
        hits = []
        for qid in sample:
            r = c.execute('select resource_id,stem from questions where id=?', (qid,)).fetchone()
            if not r:
                continue
            html = str(app.render_q(r[1] or '', r[0], opt=False))
            k = html.count(MARK)
            if k:
                real += 1
                cnt_img += k
                hits.append((qid, k))
        print('抽样 %d 题，真出 280px 的 %d 题（%.0f%%），涉及图 %d 张' % (len(sample), real, 100.0 * real / len(sample), cnt_img))
        print('外推全库约 %d 题' % int(round(len(ids) * real / float(len(sample)))))
        print('\n样例:')
        for qid, k in hits[:16]:
            print('   #%d  %d 张 280px' % (qid, k))
