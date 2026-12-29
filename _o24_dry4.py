# -*- coding: utf-8 -*-
"""v4：处理行尾图标记 + 补「纯算式末尾＝答案」口径；dry 输出清单。"""
import sqlite3, re, json

DB = r'E:\jin\netclass\data\app.db'
HITS = r'E:\jin\netclass\data\_o17_hits.json'
UNIT = r'(?:°|度|cm|mm|km|m|元|人|个|天|小时|分钟|千克|克|吨|米|平方厘米|平方分米|平方米|立方厘米|立方分米|立方米|倍|%|％|排|支|本|页|块|张|件|名|岁|棵|只|条|辆|瓶|盒|包|袋|次|种|分|秒)'
BAD_WORD = re.compile(r'解方程|解：|名师详解|思路分析|故答案|答：|分析：')
IMGTAIL = re.compile(r'((?:【IMG:[^】]+】\s*)+)$')

c = sqlite3.connect(DB, timeout=900)
c.execute('PRAGMA busy_timeout=900000')
cur = c.cursor()
hits = json.load(open(HITS, encoding='utf-8'))


def core(a):
    a = (a or '').strip()
    a = re.sub(r'^[（(]?\s*(?:答案|答)\s*[：:]\s*', '', a)
    return a.strip('。．.，,；;')


ok, rej = [], []
for h in hits:
    qid = h[0]
    stem, ans = cur.execute('select stem,answer from questions where id=?', (qid,)).fetchone()
    a = core(ans)
    m0 = re.match(r'^([0-9]+(?:\.[0-9]+)?)\s*' + UNIT + r'?$', a)
    if not m0:
        rej.append((qid, 'ans not num', h[4]))
        continue
    num = m0.group(1)
    lines = stem.split('\n')
    new_lines = []
    done = False
    hitline = None
    for ln in lines:
        if done:
            new_lines.append(ln)
            continue
        mt = IMGTAIL.search(ln)
        tail = mt.group(1) if mt else ''
        body = ln[:mt.start()] if mt else ln
        m_body = body.rstrip()
        pat = re.compile(r'([，,．。]|则|那么|求)([^，,。．]{0,26}?)＝(\s*)' + re.escape(num) + r'(\s*)(' + UNIT + r'?)(\s*)([．。\.]?)\s*$')
        mm = pat.search(body)
        wide = False
        if not mm:
            # 口径 B：行尾「＝ 答案」，且行内含算式符号
            mb = re.search(r'＝(\s*)' + re.escape(num) + r'(\s*)(' + UNIT + r'?)(\s*)([．。\.]?)\s*$', m_body)
            if mb and re.search(r'[+−\-×÷√|]', m_body[:mb.start()]):
                mm = mb
                wide = True
        if not mm:
            new_lines.append(ln)
            continue
        if BAD_WORD.search(body):
            rej.append((qid, 'bad word', body.strip()[-100:]))
            new_lines.append(ln)
            continue
        if wide:
            mid = body[:mm.start()]
            if re.search(r'其中|^设|设[xyzknm]|已知|解', mid[-14:]):
                rej.append((qid, 'wide assignment', body.strip()[-100:]))
                new_lines.append(ln)
                continue
            new_ln = body[:mm.start()] + '＝\u3000' + mm.group(3) + mm.group(5) + tail
        else:
            mid = mm.group(2)
            if re.search(r'其中|^设|设[xyzknm]|已知', mid):
                rej.append((qid, 'assignment mid=%r' % mid.strip(), body.strip()[-100:]))
                new_lines.append(ln)
                continue
            if num in ('0', '0.0') and re.search(r'[xyz²³]', mid):
                rej.append((qid, 'equation zero mid=%r' % mid.strip(), body.strip()[-100:]))
                new_lines.append(ln)
                continue
            repl = mm.group(1) + mm.group(2) + '＝\u3000' + mm.group(5) + mm.group(7)
            new_ln = body[:mm.start()] + repl + tail
        new_lines.append(new_ln)
        done = True
        hitline = (body.strip(), new_ln.strip())
    if done:
        ok.append((qid, '\n'.join(new_lines), hitline))
    else:
        rej.append((qid, 'no match', h[4]))

print('ACCEPT', len(ok), 'REJECT', len(rej))
print('==== REJECTED ====')
for r in rej:
    print('  ', r[0], r[1], '|', r[2][:100])
print('==== ACCEPTED ====')
for qid, ns, hl in ok:
    print(qid, '||', hl[0][-70:], '=>', hl[1][-70:])
json.dump([{'qid': q[0], 'old': q[2][0], 'new_stem': q[1]} for q in ok],
          open(r'E:\jin\netclass\data\_o24_ok.json', 'w', encoding='utf-8'), ensure_ascii=False)
