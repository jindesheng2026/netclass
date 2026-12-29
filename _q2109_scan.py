# -*- coding: utf-8 -*-
"""三族扫描：A stem 尾混卷名 / B answer 是题干 / C analysis 尾带版权声明"""
import sys, re, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

OUT = r'E:\jin\netclass\data\export\题干尾部卷名与答案题干同族_20261214.csv'

# A: stem 尾部（最后 90 字）出现「…学年…试卷」「…学年…（…版）」这类卷名
A_PAT = re.compile(u'(20\\d{2}\\s*[-—–~至]?\\s*20\\d{2}\\s*学年|20\\d{2}\\s*学年度)[^\\n]{0,60}?(试卷|试题|数学|练习)')
# C: analysis 尾部版权声明
C_PAT = re.compile(u'(声明[:：]\\s*试题解析著作权|著作权属|未经书面同意|邮箱[:：]\\s*\\w+@|学号[:：]\\s*\\d{6,}|发布日期[:：]\\s*20\\d{2}/)')

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute("""select id,resource_id,seq,stem,answer,analysis from questions where pickable=1""").fetchall()
    print('池内', len(rows))

    A, B, C = [], [], []
    for qid, rid, seq, stem, ans, anl in rows:
        stem = stem or ''
        ans = ans or ''
        anl = anl or ''
        # A
        tail = stem[-100:] if len(stem) > 100 else stem
        m = A_PAT.search(tail)
        if m and (u'试卷' in tail or u'试题' in tail):
            A.append((qid, rid, seq, tail.replace('\n', ' ⏎ ')))
        # B: answer 长度 >= stem 长度 0.8 倍，且 answer 含题干特征块
        if ans and len(ans) >= 0.8 * max(len(stem), 1) and len(ans) >= 60:
            feat = any(k in ans for k in (u'【初步感知】', u'【类比探究】', u'【拓展应用】', u'求证：', u'（1）如图', u'（1）如右图', u'【分析】', u'【阅读材料】', u'【问题提出】', u'【探究】'))
            if feat:
                B.append((qid, rid, seq, len(stem), len(ans), ans.replace('\n', ' ⏎ ')[:90]))
        # C
        mc = C_PAT.search(anl)
        if mc:
            C.append((qid, rid, seq, anl[mc.start(): mc.start() + 90].replace('\n', ' ⏎ ')))

    print('\nA stem 尾混卷名:', len(A))
    for x in A[:10]:
        print('  #%s seq%s ...%s' % (x[0], x[2], x[3][-70:]))
    print('\nB answer 是题干:', len(B))
    for x in B[:10]:
        print('  #%s seq%s stem%d ans%d %r' % (x[0], x[2], x[3], x[4], x[5]))
    print('\nC analysis 带版权声明:', len(C))
    for x in C[:10]:
        print('  #%s seq%s %r' % (x[0], x[2], x[3]))

    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['类别', '题号', '卷ID', '题序', '实例'])
        for x in A:
            w.writerow(['A::题干尾部混卷名', x[0], x[1], x[2], x[3][-80:]])
        for x in B:
            w.writerow(['B::答案存了整段题干', x[0], x[1], x[2], 'stem%d字/ans%d字 | %s' % (x[3], x[4], x[5])])
        for x in C:
            w.writerow(['C::解析尾部带版权声明', x[0], x[1], x[2], x[3]])
    print('\n清单 →', OUT)
