# -*- coding: utf-8 -*-
"""§157.4b 纯 ## 答案（数字被吞）→ 置空 + has_answer=0
python _code3_hash2.py / --apply
"""
import sys, re, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_qhash2_bak'

def main():
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        rows = c.execute("select id,resource_id,seq,qtype,answer from questions "
                         "where pickable=1 and answer like '#%'").fetchall()
        # 全是 # 或 # 后只剩单位/字，无数字
        hasnum = re.compile(u'[0-9]')
        targets = [(r[0], r[1], r[2], r[3], r[4]) for r in rows
                   if not hasnum.search((r[4] or '').lstrip('#').strip())]
        print('纯 ## 无数字:', len(targets))
        import collections
        cc = collections.Counter((t[4] or '').strip() for t in targets)
        for k, v in cc.most_common(12):
            print('   %r × %d' % (k[:16], v))

        with open(r'E:\jin\netclass\data\export\答案只剩井号_置空_20261214.csv', 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['题号', '卷ID', '题序', 'qtype', '原answer', '处置'])
            for t in targets:
                w.writerow([t[0], t[1], t[2], t[3], t[4], '置空+has_answer=0'])
        print('清单已出')

        if not APPLY:
            print('[dry] 未写库')
            return
        c.execute('create table if not exists %s as select * from questions where 0' % BAK)
        for t in targets:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (t[0],))
        for t in targets:
            c.execute("update questions set answer='', has_answer=0 where id=?", (t[0],))
        c.commit()
        print('[apply] 置空 %d 题，备份 %s' % (len(targets), BAK))

if __name__ == '__main__':
    main()
