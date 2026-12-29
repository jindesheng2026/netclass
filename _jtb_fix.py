# -*- coding: utf-8 -*-
"""B 类：解析整段塞进最后一个选项 → 剥离并搬回 analysis"""
import sys, json, re, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_qjtb_bak'
MARK = re.compile(u'(【解答】|【详解】|【分析】|【点评】)')

def main():
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        if APPLY:
            c.execute('create table if not exists %s as select * from questions where 0' % BAK)

        rows = c.execute("select id,resource_id,options,analysis from questions where pickable=1 "
                         "and (options like '%【解答】%' or options like '%【详解】%' or options like '%【分析】%')").fetchall()
        todo = []
        skip = []
        for qid, rid, ops_j, anl in rows:
            try:
                ops = json.loads(ops_j or '[]')
            except Exception:
                skip.append((qid, u'options 非合法JSON'))
                continue
            idx = None
            for i, o in enumerate(ops):
                if MARK.search(o):
                    idx = i
                    break
            if idx is None:
                skip.append((qid, u'无标记'))
                continue
            o = ops[idx]
            m = MARK.search(o)
            head = o[:m.start()].rstrip(' \n\u3000')
            tail = o[m.start():].strip()
            # 安全闸：剥后不能为空（除非该项原本就是图标记）
            if not head and u'【IMG:' not in o:
                skip.append((qid, u'剥后为空'))
                continue
            newops = list(ops)
            newops[idx] = head
            newanl = anl
            if (not (anl or '').strip()):
                newanl = tail
            todo.append((qid, rid, ops_j, json.dumps(newops, ensure_ascii=False), anl, newanl,
                         'ABCDEFG'[idx], head, tail))

        print('候选 %d → 可修 %d / 跳过 %d' % (len(rows), len(todo), len(skip)))
        for s in skip[:10]:
            print('  skip #%d %s' % s)
        print('\n-- 前 12 条 --')
        for t in todo[:12]:
            print('\n #%d 位=%s' % (t[0], t[6]))
            print('  选项头: %s' % t[7].replace('\n', ' ⏎ ')[:110])
            print('  解析头: %s' % t[8].replace('\n', ' ⏎ ')[:110])

        if not APPLY:
            print('\n[dry] 未写库')
            return

        for qid in [t[0] for t in todo]:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (qid,))
        for qid, rid, ops_j, newops, anl, newanl, pos, head, tail in todo:
            c.execute('update questions set options=? where id=?', (newops, qid))
            if newanl != anl:
                c.execute('update questions set analysis=? where id=?', (newanl, qid))
        c.commit()
        print('\n[apply] 修 %d 题，备份 %s' % (len(todo), BAK))

        fn = r'E:\jin\netclass\data\export\选项塞解析_剥离_20261214.csv'
        with open(fn, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow([u'题号', u'卷ID', u'位置', u'剥离后选项', u'搬入解析(前120字)', u'原选项(前200字)'])
            for t in todo:
                w.writerow([t[0], t[1], t[6], t[7], t[8][:120], t[2][:200]])
        print('台账 → %s' % fn)

if __name__ == '__main__':
    main()
