# -*- coding: utf-8 -*-
"""v2 严格判据：只挖「问句末尾的答案位」，输出 dry 清单不动库。"""
import sqlite3, re, json

DB = r'E:\jin\netclass\data\app.db'
HITS = r'E:\jin\netclass\data\_o17_hits.json'
UNIT = r'(?:°|度|cm|mm|km|m|元|人|个|天|小时|分钟|千克|克|吨|米|平方厘米|平方分米|平方米|立方厘米|立方分米|立方米|倍|%|％|排|支|本|页|块|张|件|名|岁|棵|只|条|辆|瓶|盒|包|袋|次|种|分|秒)'
BAD_WORD = re.compile(r'解方程|解：|名师详解|思路分析|故答案|答：|分析：')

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
        pat = re.compile(r'([，,．。]|则|那么|求)([^，,。．]{0,26}?)＝(\s*)' + re.escape(num) + r'(\s*)(' + UNIT + r'?)(\s*)([．。\.]?)\s*$')
        mm = pat.search(ln)
        if not mm:
            new_lines.append(ln)
            continue
        if BAD_WORD.search(ln):
            rej.append((qid, 'bad word', ln.strip()[:120]))
            new_lines.append(ln)
            continue
        pre8 = ln[max(0, mm.start() - 8):mm.start()]
        pre12 = ln[max(0, mm.start() - 12):mm.start()]
        if re.search(r'其中|设\s*$|设[xyzknm]', pre8):
            rej.append((qid, 'assignment (其中/设)', ln.strip()[:120]))
            new_lines.append(ln)
            continue
        if num in ('0', '0.0') and re.search(r'[xyz²³]', pre12):
            rej.append((qid, 'equation =0', ln.strip()[:120]))
            new_lines.append(ln)
            continue
        repl = mm.group(1) + mm.group(2) + '＝\u3000' + mm.group(5) + mm.group(7)
        new_ln = ln[:mm.start()] + repl
        new_lines.append(new_ln)
        done = True
        hitline = (ln.strip(), new_ln.strip())
    if done:
        ok.append((qid, '\n'.join(new_lines), hitline))
    else:
        rej.append((qid, 'no strict match', h[4]))

print('ACCEPT', len(ok), 'REJECT', len(rej))
print('==== REJECTED ====')
for r in rej:
    print('  ', r[0], r[1], '|', r[2])
print('==== ACCEPTED ====')
for qid, ns, hl in ok:
    print('-' * 40)
    print(qid)
    print('  OLD', hl[0][:160])
    print('  NEW', hl[1][:160])
json.dump([{'qid': q[0], 'new': q[1]} for q in ok], open(r'E:\jin\netclass\data\_o21_ok.json', 'w', encoding='utf-8'), ensure_ascii=False)
