# -*- coding: utf-8 -*-
u"""验证：把「参考答案」卷当答案卷解析，配到试卷"""
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser

key_rid = int(sys.argv[1]) if len(sys.argv) > 1 else 20159
paper_rid = int(sys.argv[2]) if len(sys.argv) > 2 else 20160
c = sqlite3.connect(r'data/app.db', timeout=60); c.row_factory = sqlite3.Row

for rid, tag in ((key_rid, u'答案卷'), (paper_rid, u'试卷')):
    r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    media = os.path.join(ROOT, 'data', 'media', str(rid))
    os.makedirs(media, exist_ok=True)
    lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
    print(u'\n%s rid=%s 行%d  %s' % (tag, rid, len(lines), r['name'][:40]))
    if tag == u'答案卷':
        m = parser._series_ans(lines)
        print(u'  答案项 %d，前 12：%s' % (len(m), list(m.items())[:12]))
    else:
        qs = c.execute('SELECT id,seq,answer FROM questions WHERE resource_id=? ORDER BY seq', (rid,)).fetchall()
        print(u'  库题 %d，seq 范围 %s~%s' % (len(qs), qs[0]['seq'], qs[-1]['seq']))

if key_rid and paper_rid:
    rk = c.execute('SELECT path FROM resources WHERE id=?', (key_rid,)).fetchone()['path']
    media = os.path.join(ROOT, 'data', 'media', str(key_rid))
    lines, _ = textkit.extract_text_lines(rk, media, 'p%d' % key_rid)
    amap = parser._series_ans(lines)
    rows = c.execute('SELECT id,seq,answer FROM questions WHERE resource_id=?', (paper_rid,)).fetchall()
    hit = sum(1 for x in rows if (amap.get(x['seq']) or u'').strip())
    print(u'\n配对：答案项 %d / 试卷题 %d -> 按 seq 可配 %d (%.0f%%)' % (
        len(amap), len(rows), hit, hit / max(len(rows), 1) * 100))
    for x in rows[:6]:
        print(u'   seq%s 库内答案=%r 答案卷=%r' % (x['seq'], (x['answer'] or u'')[:20], (amap.get(x['seq']) or u'')[:30]))
