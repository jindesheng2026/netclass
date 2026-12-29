# -*- coding: utf-8 -*-
"""A: stem 尾部混卷名 → 截断；C: analysis 尾部版权声明 → 截断"""
import sys, re
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK_A = '_qname_bak'
BAK_C = '_qcopy_bak'

A_PAT = re.compile(u'(20\\d{2}\\s*[-—–~至]?\\s*20\\d{2}\\s*学年[度]?)[^\\n]{0,70}?(试卷|试题|测试卷|水平测试|期中|期末|统考|数学|物理|化学|生物|政治|道德与法治|历史|地理|语文|英语)')
C_PAT = re.compile(u'声明[:：]\\s*试题解析著作权')

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')

    # ---------- A ----------
    rows = c.execute("select id,seq,stem from questions where pickable=1 and (stem like '%学年%' or stem like '%学年度%')").fetchall()
    cut_a, empty_a = [], []
    for qid, seq, stem in rows:
        s = stem or ''
        pos = -1
        for m in A_PAT.finditer(s):
            # 只在最后 120 字内算
            if m.start() >= len(s) - 120:
                pos = m.start(); break
        if pos < 0:
            continue
        head = s[:pos].rstrip().rstrip(u'．。；,、\n').rstrip()
        # 卷名前面常紧跟学校/地区名，一并砍掉
        head = re.sub(u'[\\u4e00-\\u9fa5（）()]{2,16}(学校|中学|小学|一中|二中|三中|集团|教育局|教研室|中心)?\\s*$', '', head) \
               if re.search(u'[\\u4e00-\\u9fa5（）()]{2,16}(学校|中学|小学|一中|二中|三中|集团|教育局|教研室)\\s*$', head) else head
        head = head.rstrip().rstrip(u'．。；,、\n').rstrip()
        if len(head) < 4:
            empty_a.append((qid, seq, s))
        else:
            cut_a.append((qid, seq, s, head, s[pos:pos + 70].replace('\n', ' ')))
    print('A 候选 %d | 截断 %d | 截后过短 %d' % (len(rows), len(cut_a), len(empty_a)))
    for x in cut_a[:10]:
        print('  #%s seq%s  砍掉→ %r' % (x[0], x[1], x[4]))
        print('        留下 head(%d字) → %r' % (len(x[3]), x[3][-160:]))
    for x in empty_a[:5]:
        print('  [跳过-过短] #%s %r' % (x[0], x[2][-60:]))

    # ---------- C ----------
    rows_c = c.execute("select id,seq,analysis from questions where pickable=1 and analysis like '%声明%试题解析著作权%'").fetchall()
    cut_c = []
    for qid, seq, anl in rows_c:
        anl = anl or ''
        pos = anl.find(u'声明')
        # 声明必须出现在文档最后 1/3（防误砍中间）
        if pos < 0 or pos < len(anl) * 0.6:
            continue
        head = anl[:pos].rstrip().rstrip(u'）)．。；\n').rstrip()
        if len(head) < 20:
            continue
        cut_c.append((qid, seq, anl, head))

    print('\nC 候选 %d | 可截断 %d' % (len(rows_c), len(cut_c)))
    for x in cut_c[:8]:
        print('  #%s seq%s  砍掉→ %r' % (x[0], x[1], x[2][x[2].find(u'声明'):][:60]))

    if APPLY:
        c.execute('create table if not exists %s as select * from questions where 0' % BAK_A)
        c.execute('create table if not exists %s as select * from questions where 0' % BAK_C)
        for x in cut_a:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK_A, BAK_A), (x[0],))
            c.execute('update questions set stem=? where id=?', (x[3], x[0]))
        for x in cut_c:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK_C, BAK_C), (x[0],))
            c.execute('update questions set analysis=? where id=?', (x[3], x[0]))
        c.commit()
        print('\n[apply] A 截断 %d（备份 %s）/ C 截断 %d（备份 %s）' % (len(cut_a), BAK_A, len(cut_c), BAK_C))
    else:
        print('\n[dry]')
