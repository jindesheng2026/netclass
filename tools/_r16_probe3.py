# -*- coding: utf-8 -*-
u"""R16 改进：取解析里【最后一处】结论（本题结论在末尾，前面可能是上一题混入的）"""
import sqlite3, re, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row

PAT = re.compile(u'(?:故答案为|正确答案(?:是|为)?|答案为|故选)\\s*[：:]?\\s*([^\\s，,。；;：:]{1,20})')
IMG = re.compile(u'【IMG:[^】]+】')
rows = c.execute("SELECT id,resource_id,qtype,answer,analysis FROM questions "
                 "WHERE pickable=1 AND has_answer=0 AND analysis IS NOT NULL AND LENGTH(analysis)>6").fetchall()
stat = collections.Counter()
by_type = collections.defaultdict(list)
for r in rows:
    ana = r['analysis'] or u''
    ms = list(PAT.finditer(ana))
    if not ms:
        stat['无结论'] += 1
        continue
    m = ms[-1]
    v = (m.group(1) or u'').strip().strip(u'．。.')
    tail = ana[m.end():]
    tail = IMG.sub(u'', tail)
    tail = re.sub(u'【点评】?', u'', tail)
    tail = re.sub(u'[\\s，,。．.；;：:]', u'', tail)
    if len(tail) > 80:
        stat['结论后还有大段正文（疑串题）'] += 1
        continue
    if not v or v.startswith(u'【') or v.startswith(u'（') or v.startswith(u'('):
        stat['抽到杂项'] += 1
        continue
    t = r['qtype']
    if t == 'choice':
        if not re.fullmatch(u'[A-D]', v):
            stat['choice 非 A-D'] += 1; continue
    elif t == 'judge':
        if v not in (u'对', u'错', u'正确', u'错误', u'√', u'×'):
            stat['judge 非对错'] += 1; continue
    elif t == 'fill':
        if len(v) > 12 or re.search(u'[（）()【】、，,；;：:]', v):
            stat['fill 不像答案'] += 1; continue
    else:
        stat['其他题型跳过'] += 1
        continue
    stat[u'可回补_' + t] += 1
    by_type[t].append((r, v, len(ms)))

for k, v in sorted(stat.items(), key=lambda x: -x[1]):
    print(u'  %-30s %d' % (k, v))
print()
for t in ('choice', 'judge', 'fill'):
    print(u'--- %s 样本 ---' % t)
    for r, v, n in by_type[t][:8]:
        print(u'  #%s → %r (结论数%d)  尾: %s' % (r['id'], v, n, (r['analysis'] or u'')[-50:].replace(u'\n', u' ')))
