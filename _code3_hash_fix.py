# -*- coding: utf-8 -*-
"""§157.4 答案前导 ## 剥离（只剥前缀，值一个不改）
python _code3_hash_fix.py / --apply
"""
import sys, re, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_qhash_bak'
HASNUM = re.compile(u'[0-9]')

def main():
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        rows = c.execute("select id,answer from questions where pickable=1 and answer like '#%'").fetchall()
        ok, bad = [], []
        for qid, a in rows:
            a = (a or '').strip()
            rest = a.lstrip('#').strip()
            if rest and HASNUM.search(rest):
                ok.append((qid, a, rest))
            else:
                bad.append((qid, a, rest))
        print('A 可剥（剥后含数字）:', len(ok))
        print('B 不可剥（只有 # 或剥后无数字）:', len(bad))
        for qid, a, r in bad[:10]:
            print('   #%s %r -> %r' % (qid, a[:18], r[:18]))
        print('\n剥后样例：')
        for qid, a, r in ok[:12]:
            print('   #%s %r -> %r' % (qid, a[:20], r[:26]))

        with open(r'E:\jin\netclass\data\export\答案井号前缀_剥离_20261214.csv', 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['题号', '原answer', '剥后', '处置'])
            for qid, a, r in ok:
                w.writerow([qid, a, r, '剥前缀'])
            for qid, a, r in bad:
                w.writerow([qid, a, r, '待补（剥后无值）'])
        print('\n清单已出')

        if not APPLY:
            print('[dry] 未写库')
            return
        c.execute('create table if not exists %s as select * from questions where 0' % BAK)
        for qid, a, r in ok:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (qid,))
        n = 0
        for qid, a, r in ok:
            c.execute('update questions set answer=? where id=?', (r, qid))
            n += 1
        c.commit()
        print('[apply] 剥 %d 题，待补 %d 题，备份 %s' % (n, len(bad), BAK))

if __name__ == '__main__':
    main()
