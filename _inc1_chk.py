# -*- coding: utf-8 -*-
"""检查族A 65 条的 analysis 是否含「本题解析」（含则不能整段搬）"""
import sys, re
sys.path.insert(0, r'E:\jin\netclass')
import db

MARK = (u'【详解】', u'【分析】', u'故答案为', u'【答案】', u'答：', u'∴', u'故选')

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute("""select id,seq,analysis from questions
                        where pickable=1 and length(stem)<=120
                          and (stem like '%材料%' or stem like '%阅读下列%' or stem like '%再解答%')
                          and stem not like '%(1)%' and stem not like '%（1）%' and stem not like '%①%'
                          and (analysis like '%请你解下列问题%' or analysis like '%解决下列问题%'
                               or analysis like '%解答下列问题%')""").fetchall()
    clean, dirty = 0, 0
    for qid, seq, an in rows:
        an = an or ''
        # 关键句之后的走势才算小问；关键句之前是材料示范
        m = re.search(u'(请你解下列问题|请解决下列问题|解决下列问题|解答下列问题)', an)
        after = an[m.end():] if m else ''
        has = [k for k in MARK if k in after]
        if has:
            dirty += 1
            if dirty <= 10:
                print('  含解析标记 #%s %s → %s' % (qid, has, after.replace('\n', ' ⏎ ')[:110]))
        else:
            clean += 1
    print('\n关键句后无解析标记（可整段搬）:', clean, '| 有标记（需人工核）:', dirty)
