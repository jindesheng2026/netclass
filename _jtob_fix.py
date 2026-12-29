# -*- coding: utf-8 -*-
"""22 条：选项被解析整段覆盖（选项已丢失）→ 出池"""
import sys, json, re, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_qjtob_bak'
MARK = re.compile(u'(【解答】|【详解】|【分析】|【点评】)')

def main():
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        if APPLY:
            c.execute('create table if not exists %s as select * from questions where 0' % BAK)
        rows = c.execute("select id,resource_id,options,qtype from questions where pickable=1 "
                         "and (options like '%【解答】%' or options like '%【详解】%' or options like '%【分析】%')").fetchall()
        todo = []
        for qid, rid, ops_j, qt in rows:
            try:
                ops = json.loads(ops_j or '[]')
            except Exception:
                continue
            for i, o in enumerate(ops):
                if MARK.search(o) and not o[:MARK.search(o).start()].strip().replace(u'【IMG:', '').strip('】'):
                    todo.append((qid, rid, len(ops), i, o[:120]))
                    break
        print('待出池 %d' % len(todo))
        for t in todo[:6]:
            print(' #%d 选项数=%d 位置=%d  %s' % (t[0], t[2], t[3], t[4].replace('\n', ' ⏎ ')[:90]))
        if not APPLY:
            print('[dry] 未写库')
            return
        for t in todo:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (t[0],))
        for t in todo:
            c.execute("update questions set pickable=0, opts_bad=1, cond_reason=? where id=?",
                      (u'选项被解析整段覆盖，选项已丢失', t[0]))
        c.commit()
        print('[apply] 出池 %d，备份 %s' % (len(todo), BAK))
        fn = r'E:\jin\netclass\data\export\选项被解析覆盖_出池_20261214.csv'
        with open(fn, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow([u'题号', u'卷ID', u'剩余选项数', u'被覆盖位置', u'覆盖内容(前120字)'])
            for t in todo:
                w.writerow([t[0], t[1], t[2], 'ABCDEFG'[t[3]], t[4][:120]])
        print('台账 → %s' % fn)
        print('池内', c.execute('select count(*) from questions where pickable=1').fetchone()[0])

if __name__ == '__main__':
    main()
