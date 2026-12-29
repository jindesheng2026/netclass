# -*- coding: utf-8 -*-
u"""复查 A 类出池是否误伤：主体（去掉末行）本身是否已经完整可作答"""
import sqlite3, sys, re, json, argparse
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
a = ap.parse_args()
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
CJK = re.compile(u'[\u4e00-\u9fff]')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
recs = c.execute('SELECT qid,rid,payload FROM _fx_frag_bak_20261212').fetchall()
print('A 类出池', len(recs))

def body_of(stem):
    lines = [l for l in (stem or u'').split(u'\n') if l.strip()]
    return u'\n'.join(lines[:-1]) if len(lines) > 1 else u''

sus = []
for r in recs:
    q = json.loads(r['payload'])
    b = IMG.sub(u'', body_of(q.get('stem')))
    plain = re.sub(u'\\s', u'', b)
    cj = len(CJK.findall(plain))
    marks = bool(re.search(u'（\\s*1\\s*）|\\(1\\)|A\\s*[．.]|（\\s*）|（\\s*　\\s*）|[？?]|求证|求值|下列|选择|判断', b))
    # 主体够长、有中文、有作答线索 → 可能误伤
    if (cj >= 12 and marks) or cj >= 30:
        sus.append((r['qid'], r['rid'], plain[:90], b[:120]))
print('疑似误伤 %d 条' % len(sus))
for x in sus[:25]:
    print('--- q=%s rid=%s 主体=%r' % (x[0], x[1], x[2]))
    print('    原文=%r' % re.sub('\n', '|', x[3])[:110])

if a.apply and sus:
    ids = [x[0] for x in sus]
    for qid in ids:
        c.execute('UPDATE questions SET pickable=1 WHERE id=?', (qid,))
    c.commit()
    print('已回补 %d 题' % len(ids))
    print('全库在池:', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
