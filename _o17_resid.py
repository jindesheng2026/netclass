# -*- coding: utf-8 -*-
"""扫「答案被填进填空位」残留：题干某行以 `＝ <答案> <单位/°> 结尾`，且该行是问句（含 则/求/那么/））。"""
import sqlite3, re, json

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB, timeout=900)
c.execute('PRAGMA busy_timeout=900000')
cur = c.cursor()

QM = re.compile(r'【IMG:[^】]+】')
UNIT = r'(?:°|度|cm|mm|km|m|元|人|个|天|小时|分钟|千克|克|吨|米|平方厘米|平方分米|平方米|立方厘米|立方分米|立方米|倍|%|％|排|支|本|页|块|张|件|名|岁|棵|只|条|辆|瓶|盒|包|袋|次|种|米|分|秒)'
ASK = re.compile(r'[则那求（）()]')


def core(a):
    a = (a or '').strip()
    a = re.sub(r'^[（(]?\s*(?:答案|答)\s*[：:]\s*', '', a)
    a = a.strip('。．.，,；;')
    return a


def cands(ans):
    a = core(ans)
    out = []
    if not a:
        return out
    m = re.match(r'^([0-9]+(?:\.[0-9]+)?)\s*' + UNIT + r'?$', a)
    if m:
        out.append(m.group(1))
    return out


hits = []
n = 0
for qid, rid, qt, stem, ans, opts in cur.execute(
        "select id,resource_id,qtype,stem,answer,options from questions where pickable=1 and has_answer=1 and qtype='fill'"):
    n += 1
    v = cands(ans)
    if not v:
        continue
    num = v[0]
    s = QM.sub(' ', stem or '')
    for line in s.split('\n'):
        ln = line.strip()
        if not ln:
            continue
        if not ASK.search(ln):
            continue
        if re.search(r'＝\s*' + re.escape(num) + r'\s*' + UNIT + r'?\s*(?:．|。|\.)?\s*$', ln):
            hits.append((qid, rid, qt, core(ans), ln[:160]))
            break
        if re.search(r'[（(]\s*' + re.escape(num) + r'\s*[）)]\s*(?:．|。|\.)?\s*$', ln) and len(ln) < 120:
            hits.append((qid, rid, qt, core(ans), ln[:160]))
            break

print('scan fill', n, 'HITS', len(hits))
with open(r'E:\jin\netclass\data\_o17_hits.json', 'w', encoding='utf-8') as f:
    json.dump(hits, f, ensure_ascii=False)
for h in hits[:60]:
    print('-' * 40)
    print(h[0], 'rid', h[1], 'ans=', repr(h[3]))
    print(h[4])
