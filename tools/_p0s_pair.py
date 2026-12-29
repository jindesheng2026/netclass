# -*- coding: utf-8 -*-
u"""对比 试卷卷 与 答案卷 的章节标题序列，看能否按同名配对"""
import os, sys, sqlite3, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit

SEC = re.compile(u'^\\s*(第[一二三四五六七八九十]+部分|第[一二三四五六七八九十]+章|第[一二三四五六七八九十]+讲|第[一二三四五六七八九十]+节|'
                 u'往届真题[·\u3000]*中考导向|备考训练[·\u3000]*夯实提分|模拟[·\u3000]*冲刺|专题[一二三四五六七八九十]+)')


def heads(rid, conn):
    r = conn.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    media = os.path.join(ROOT, 'data', 'media', str(rid))
    os.makedirs(media, exist_ok=True)
    lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
    out = [(i, re.sub(u'\\s+', u'', l)) for i, l in enumerate(lines) if SEC.match(l)]
    return lines, out


conn = sqlite3.connect(r'data/app.db', timeout=90); conn.row_factory = sqlite3.Row
a = int(sys.argv[1]); b = int(sys.argv[2])
la, ha = heads(a, conn)
lb, hb = heads(b, conn)
print(u'试卷 %d：%d 行，标题 %d 个' % (a, len(la), len(ha)))
for i, k in ha[:40]:
    print(u'   [%5d] %s' % (i, k[:44]))
print(u'\n答案卷 %d：%d 行，标题 %d 个' % (b, len(lb), len(hb)))
for i, k in hb[:40]:
    print(u'   [%5d] %s' % (i, k[:44]))
ka = set(k for _, k in ha); kb = set(k for _, k in hb)
print(u'\n同名标题 %d 个' % len(ka & kb))
