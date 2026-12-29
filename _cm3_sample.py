# -*- coding: utf-8 -*-
u"""CM3 补题抽样核验：随机取补入库的题，回原卷看题干是否存在"""
import sys, sqlite3, re, random, zipfile, os
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=180); c.row_factory = sqlite3.Row
IMP = re.compile(u'【IMG:[^】]+】')


def plain(t):
    t = IMP.sub(u'', t or u'')
    return re.sub(u'[\\s\\u3000]+', u'', t)


def doc_text(p):
    z = zipfile.ZipFile(p)
    t = z.read('word/document.xml').decode('utf8', 'ignore')
    t = re.sub(r'<[^>]+>', '', t).replace('&amp;', '&')
    return plain(t)


def pdf_text(p, maxp=12):
    import pdfplumber
    out = []
    with pdfplumber.open(p) as pdf:
        for i, pg in enumerate(pdf.pages[:maxp]):
            out.append(pg.extract_text() or '')
    return plain(u''.join(out))


rows = c.execute("""SELECT l.qid,l.rid,q.seq,q.stem,r.path,r.ext FROM q_review_log l
    JOIN questions q ON q.id=l.qid JOIN resources r ON r.id=l.rid
    WHERE l.code='CM3' AND l.action='q_add'""").fetchall()
print(u'补题总数 %d' % len(rows))
random.seed(7)
smp = random.sample(rows, min(20, len(rows)))
ok = miss = skip = 0
for x in smp:
    key = plain(x['stem'])[:14]
    if len(key) < 8:
        skip += 1
        continue
    p = x['path']
    if not os.path.exists(p):
        skip += 1
        print(u'  %s 文件不存在' % x['rid'])
        continue
    try:
        t = doc_text(p) if x['ext'] == '.docx' else (pdf_text(p) if x['ext'] == '.pdf' else u'')
    except Exception as e:
        skip += 1
        print(u'  %s 读取失败 %s' % (x['rid'], e))
        continue
    if not t:
        skip += 1
        continue
    hit = key in t
    if hit:
        ok += 1
    else:
        miss += 1
        print(u'  [未命中] 卷%s seq%s: %s' % (x['rid'], x['seq'], x['stem'][:44]))
print(u'\n抽样 %d：命中 %d，未命中 %d，跳过 %d' % (len(smp), ok, miss, skip))
