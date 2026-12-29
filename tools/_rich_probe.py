# -*- coding: utf-8 -*-
u"""验证 rich 通道能否还原角标：同一页普通/rich 两种提取对比"""
import os, sys, sqlite3, re, time
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit

c = sqlite3.connect(r'data/app.db', timeout=60)
c.row_factory = sqlite3.Row
rids = [int(x) for x in sys.argv[1:]]
if not rids:
    rids = [r[0] for r in c.execute(
        "SELECT DISTINCT resource_id FROM questions WHERE stem LIKE '%1 1 1%' AND pickable=1 LIMIT 3")]
LOOSE = re.compile(u'(?:[A-Z][\\s　]){1,}[A-Z]')

for rid in rids:
    r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    media = os.path.join(ROOT, 'data', 'media', str(rid))
    os.makedirs(media, exist_ok=True)
    print(u'\n===== rid=%s %s' % (rid, (r['name'] or '')[:50]))
    for tag, rich in (('plain', False), ('rich', True)):
        t0 = time.time()
        try:
            lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid, subsup=False, rich=rich)
        except Exception as e:
            print(u'  %s 失败 %s' % (tag, e)); continue
        frag = sum(1 for l in lines if re.fullmatch(u'[\\s　]*((?:[0-9][\\s　]*){1,4})', l))
        loose = sum(1 for l in lines if LOOSE.search(l))
        print(u'  %-6s 行 %5d  纯数字行 %3d  断字母行 %3d  %.1fs' % (tag, len(lines), frag, loose, time.time() - t0))
        for l in lines[:0]:
            pass
        # 打印前 6 个含断字母的行，看 rich 是否已还原
        shown = 0
        for l in lines:
            if LOOSE.search(l) and shown < 4:
                print(u'    [%s] %s' % (tag, l[:80]))
                shown += 1
