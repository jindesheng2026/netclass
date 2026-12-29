# -*- coding: utf-8 -*-
u"""全量补题抽样：从 _cm3_add_bak_20261212 随机抽 20 条，回原卷核对题干"""
import sys, sqlite3, re, random, zipfile, os
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=180); c.row_factory = sqlite3.Row
IMP = re.compile(u'【IMG:[^】]+】')


def plain(t):
    t = IMP.sub(u'', t or u'')
    return re.sub(u'[\\s\\u3000]+', u'', t)


def gettext(p, ext):
    if ext == '.docx':
        t = zipfile.ZipFile(p).read('word/document.xml').decode('utf8', 'ignore')
        return plain(re.sub(r'<[^>]+>', '', t).replace('&amp;', '&'))
    if ext == '.pdf':
        import pdfplumber
        out = []
        with pdfplumber.open(p) as pdf:
            for pg in pdf.pages[:40]:
                out.append(pg.extract_text() or u'')
        return plain(u''.join(out))
    return u''


rows = c.execute("""SELECT b.id,b.resource_id,b.seq,b.stem,r.path,r.ext FROM _cm3_add_bak_20261212 b
    JOIN resources r ON r.id=b.resource_id WHERE b.has_answer=1""").fetchall()
print(u'补题(带答案) %d 条' % len(rows))
random.seed(11)
smp = random.sample(rows, 20)
ok = bad = skip = 0
for x in smp:
    key = plain(x['stem'])[:14]
    if len(key) < 8 or not os.path.exists(x['path']):
        skip += 1; continue
    try:
        t = gettext(x['path'], x['ext'])
    except Exception:
        skip += 1; continue
    if not t:
        skip += 1; continue
    if key in t:
        ok += 1
    else:
        bad += 1
        print(u'  [未命中] 卷%s seq%s: %s' % (x['resource_id'], x['seq'], re.sub(u'\\s+', u' ', x['stem'])[:46]))
print(u'\n抽样 %d：命中 %d，未命中 %d，跳过 %d' % (ok + bad + skip, ok, bad, skip))
