# -*- coding: utf-8 -*-
u"""验证：库里含乱码的卷，现在用 textkit 重抽，还会不会有 FFFD"""
import sqlite3, sys, re
sys.stdout.reconfigure(encoding='utf-8')
import textkit

def cn(s):
    return len(re.findall(u'[\u4e00-\u9fff]', s or ''))

c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
vols = [31754, 27072, 27076, 27104, 17640, 739760]
for rid in vols:
    r = c.execute('SELECT path,name,ext FROM resources WHERE id=?', (rid,)).fetchone()
    if not r:
        print('卷%s 不存在' % rid); continue
    old = c.execute("SELECT stem FROM questions WHERE resource_id=? AND pickable=1", (rid,)).fetchall()
    oldfffd = sum((x['stem'] or '').count(u'\ufffd') for x in old)
    oldcn = sum(cn(x['stem']) for x in old)
    try:
        txt, imgs = textkit.extract_text_lines(r['path'], media_dir=None, prefix='r')
    except Exception as ex:
        print('卷%s 抽取失败: %s' % (rid, str(ex)[:90])); continue
    new = u'\n'.join(txt)
    print('卷%s %s' % (rid, (r['name'] or '')[:34]))
    print('   库内: %d 题 中文%d FFFD%d' % (len(old), oldcn, oldfffd))
    print('   重抽: 行%d 中文%d FFFD%d 字符%d' % (len(txt), cn(new), new.count(u'\ufffd'), len(new)))
    if new.count(u'\ufffd'):
        i = new.index(u'\ufffd')
        print('   乱码处: %r' % new[max(0, i - 40):i + 40])
