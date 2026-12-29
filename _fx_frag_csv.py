# -*- coding: utf-8 -*-
"""生成最终处置清单：标出「出池」与「误伤回补」"""
import sqlite3, sys, re, json, csv
sys.stdout.reconfigure(encoding='utf-8')
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
CJK = re.compile(u'[\u4e00-\u9fff]')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
recs = c.execute('SELECT qid,rid,payload FROM _fx_frag_bak_20261212').fetchall()

def body_of(s):
    ls = [l for l in (s or u'').split(u'\n') if l.strip()]
    return u'\n'.join(ls[:-1]) if len(ls) > 1 else u''

rows = []
for r in recs:
    q = json.loads(r['payload'])
    b = IMG.sub(u'', body_of(q.get('stem')))
    plain = re.sub(u'\\s', u'', b)
    cj = len(CJK.findall(plain))
    marks = bool(re.search(u'（\\s*1\\s*）|\\(1\\)|A\\s*[．.]|（\\s*）|（\\s*　\\s*）|[？?]|求证|求值|下列|选择|判断', b))
    back = (cj >= 12 and marks) or cj >= 30
    rows.append([r['qid'], r['rid'], u'回补（题面完整，公式结构乱）' if back else u'出池（题干缺公式、无法作答）',
                 re.sub('\n', '|', q.get('stem'))[:200]])
p = r'data\export\公式碎片处置_20261212.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow([u'题ID', u'卷ID', u'处置', u'题干'])
    w.writerows(rows)
print('清单', p, '行数', len(rows))
out = sum(1 for x in rows if x[2].startswith('出池'))
back = len(rows) - out
print('出池 %d，回补 %d' % (out, back))
print('全库在池', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
print('数学在池', c.execute("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
 WHERE q.pickable=1 AND r.subject='数学'""").fetchone()[0])
