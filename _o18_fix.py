# -*- coding: utf-8 -*-
"""把「答案被填进填空位」的 122 条候选挖空，备份并回写。"""
import sqlite3, re, json, datetime

DB = r'E:\jin\netclass\data\app.db'
HITS = r'E:\jin\netclass\data\_o17_hits.json'
UNIT = r'(?:°|度|cm|mm|km|m|元|人|个|天|小时|分钟|千克|克|吨|米|平方厘米|平方分米|平方米|立方厘米|立方分米|立方米|倍|%|％|排|支|本|页|块|张|件|名|岁|棵|只|条|辆|瓶|盒|包|袋|次|种|分|秒)'

c = sqlite3.connect(DB, timeout=900)
c.execute('PRAGMA busy_timeout=900000')
cur = c.cursor()

cur.execute('''CREATE TABLE IF NOT EXISTS _o18_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)''')

hits = json.load(open(HITS, encoding='utf-8'))
qids = [h[0] for h in hits]
print('hits', len(qids))

changed = []
skipped = []
for qid in qids:
    row = cur.execute('select stem,answer,qtype from questions where id=?', (qid,)).fetchone()
    if not row:
        skipped.append((qid, 'no row'))
        continue
    stem, ans, qt = row
    a = (ans or '').strip()
    a = re.sub(r'^[（(]?\s*(?:答案|答)\s*[：:]\s*', '', a).strip('。．.，,；;')
    m0 = re.match(r'^([0-9]+(?:\.[0-9]+)?)\s*' + UNIT + r'?$', a)
    if not m0:
        skipped.append((qid, 'ans not num: %r' % ans))
        continue
    num = m0.group(1)
    lines = stem.split('\n')
    new_lines = []
    done = False
    for ln in lines:
        if done:
            new_lines.append(ln)
            continue
        pat = re.compile(r'＝(\s*)' + re.escape(num) + r'(\s*)(' + UNIT + r'?)(\s*)([．。\.]?)\s*$')
        mm = pat.search(ln)
        if mm:
            repl = '＝\u3000' + mm.group(3) + mm.group(5)
            new_ln = ln[:mm.start()] + repl
            new_lines.append(new_ln)
            done = True
            changed.append({'qid': qid, 'old_line': ln.strip(), 'new_line': new_ln.strip()})
        else:
            new_lines.append(ln)
    if done:
        new_stem = '\n'.join(new_lines)
        cur.execute('insert into _o18_bak values(?,?,?,?,?)',
                    (qid, 'stem', stem, new_stem, datetime.datetime.now().isoformat(' ', 'seconds')))
        cur.execute('update questions set stem=? where id=?', (new_stem, qid))
    else:
        skipped.append((qid, 'line not matched'))

c.commit()
print('changed', len(changed), 'skipped', len(skipped))
for s in skipped[:20]:
    print('SKIP', s)
with open(r'E:\jin\netclass\data\_o18_changed.json', 'w', encoding='utf-8') as f:
    json.dump(changed, f, ensure_ascii=False, indent=1)
for ch in changed[:25]:
    print('-' * 40)
    print(ch['qid'])
    print('  OLD', ch['old_line'])
    print('  NEW', ch['new_line'])
