# -*- coding: utf-8 -*-
"""answer 尾部黏「…解答题（共X小题…）」章节标题 → 截断"""
import sys, re
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_qans2_bak'
PAT = re.compile(u'[一二三四五六七八九十]?\\s*[．.、]?\\s*(?:解答题|计算题|填空题|选择题|判断题)\\s*(?:[（(：:]|$).{0,40}?(?:小题|满分|共)')
# 起点：找第一个「解答题/计算题/填空题/选择题/判断题」且其前是分隔标点或行首
START = re.compile(u'(?:^|\\n|[。．；;])\\s*([一二三四五六七八九十]\\s*[．.、]\\s*)?(解答题|计算题|填空题|选择题|判断题)\\s*[（(：:]\\s*[^\\n]{0,40}(?:小题|满分|共)|(?:^|\\n)\\s*([一二三四五六七八九十]\\s*[．.、]\\s*)?(解答题|计算题|填空题|选择题|判断题)\\s*[（(：:]')

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute("""select id,resource_id,seq,answer,has_answer from questions where pickable=1
                        and (answer like '%解答题（%' or answer like '%解答题(％%' or answer like '%解答题（共%'
                             or answer like '%解答题：%' or answer like '%解答题(%'
                             or answer like '%三．解答题%' or answer like '%三、解答题%')
                        and (answer like '%小题%' or answer like '%满分%')""").fetchall()
    print('候选', len(rows))
    cut_list, empty_list = [], []
    for qid, rid, seq, an, ha in rows:
        an = an or ''
        m = None
        for cand in START.finditer(an):
            s = cand.start()
            # 若是行首且前面正好是真答案，从该位置截
            m = cand
            break
        if m is None:
            continue
        head = an[:m.start()].rstrip()
        if len(head) < 3 or head in (u'．', u'。', u'；'):
            empty_list.append((qid, rid, seq, an, ha))
        else:
            cut_list.append((qid, rid, seq, an, head, an[m.start():].strip()))
    print('可截断', len(cut_list), '| 截后为空须清空', len(empty_list))
    for x in cut_list[:6]:
        print('\n#%s' % x[0])
        print('  旧:', x[3].replace('\n', ' ⏎ ')[:110])
        print('  新:', x[4].replace('\n', ' ⏎ ')[:110])
    for x in empty_list[:4]:
        print('\n[清空] #%s %r' % (x[0], x[3][:60]))

    if APPLY:
        c.execute('create table if not exists %s as select * from questions where 0' % BAK)
        for x in cut_list:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (x[0],))
            c.execute('update questions set answer=? where id=?', (x[4], x[0]))
        for x in empty_list:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (x[0],))
            c.execute('update questions set answer=?, has_answer=0 where id=?', ('', x[0]))
        c.commit()
        print('\n[apply] 截断 %d、清空 %d，备份 %s' % (len(cut_list), len(empty_list), BAK))
    else:
        print('\n[dry]')
