# -*- coding: utf-8 -*-
u"""题号后置型脏卷：整卷重建试点（仅数学卷，parse_v2 为初中数学专用）"""
import sqlite3, sys, json, re, time
sys.stdout.reconfigure(encoding='utf-8')
import db, parse_v2
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
CJK = re.compile(u'[\u4e00-\u9fff]')

def numtail(qs):
    """卷内还剩多少题吞了下一题题号"""
    n = 0
    for q in qs:
        lines = (q['stem'] or u'').split(u'\n')
        for l in lines[1:]:
            m = re.match(u'^\\s*(\\d{1,3})\\s*[．.、]\\s*(\\S.*)', l)
            if m and not m.group(2)[:1].isdigit() and len(m.group(2).strip()) > 2:
                n += 1; break
    return n

vols = [int(x) for x in (sys.argv[1:] or ['737035', '42261', '42727'])]
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
c.execute('CREATE TABLE IF NOT EXISTS _numtail_rb_bak(qid INT, rid INT, payload TEXT, at TEXT)')
now = time.strftime('%Y-%m-%d %H:%M')
for rid in vols:
    rows = c.execute('SELECT * FROM questions WHERE resource_id=?', (rid,)).fetchall()
    name = c.execute('SELECT name,subject FROM resources WHERE id=?', (rid,)).fetchone()
    print('=' * 70)
    print('卷 %s %s 学科=%s 现有 %d 题' % (rid, (name['name'] if name else '')[:40],
                                        name['subject'] if name else '?', len(rows)))
    if name and name['subject'] != u'数学':
        print('  非数学卷，parse_v2 不适用，跳过'); continue
    for r in rows:
        c.execute('INSERT OR REPLACE INTO _numtail_rb_bak VALUES(?,?,?,?)',
                  (r['id'], rid, json.dumps(dict(r), ensure_ascii=False), now))
    c.commit()
    before = [dict(r) for r in rows]
    print('  重建前：题 %d，有答案 %d，题号后置 %d' %
          (len(before), sum(1 for x in before if x['has_answer']), numtail(before)))
    res = parse_v2.parse_paper(rid)
    print('  重建结果：', {k: v for k, v in res.items() if k in ('ok', 'status', 'count', 'answers', 'dropped', 'fig_fixed', 'seconds', 'msg')})
    rows2 = c.execute('SELECT stem,answer,has_answer FROM questions WHERE resource_id=? AND pickable=1 ORDER BY seq', (rid,)).fetchall()
    after = [dict(r) for r in rows2]
    print('  重建后：在池 %d，有答案 %d，题号后置 %d' %
          (len(after), sum(1 for x in after if x['has_answer']), numtail(after)))
    for i, x in enumerate(after[:6], 1):
        print('    %d. %r ans=%r' % (i, re.sub(u'\n', u'|', x['stem'] or '')[:70], (x['answer'] or '')[:12]))
print()
print('全库在池', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
