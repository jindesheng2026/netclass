# -*- coding: utf-8 -*-
"""v5：等长净化图标记后定位「＝答案」，dry 输出清单（不写库）。"""
import sqlite3, re, json

DB = r'E:\jin\netclass\data\app.db'
HITS = r'E:\jin\netclass\data\_o17_hits.json'
UNIT = r'(?:°|度|cm|mm|km|m|元|人|个|天|小时|分钟|千克|克|吨|米|平方厘米|平方分米|平方米|立方厘米|立方分米|立方米|倍|%|％|排|支|本|页|块|张|件|名|岁|棵|只|条|辆|瓶|盒|包|袋|次|种|分|秒)'
BAD_WORD = re.compile(r'解方程|名师详解|思路分析|故答案|答：|分析：|^解：')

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
    new_lines, done, hitline = [], False, None
    for ln in lines:
        if done:
            new_lines.append(ln)
            continue
        pad = re.sub(r'【IMG:[^】]+】', lambda m: ' ' * len(m.group(0)), ln)
        # 找行尾「＝ <答案>」的等号与数字结束位置
        m_end = re.search(r'＝(\s*)' + re.escape(num) + r'(\s*)(' + UNIT + r'?)(\s*)([．。\.]?)\s*$', pad)
        if not m_end:
            new_lines.append(ln)
            continue
        eq = m_end.start()
        num_end = eq + 1 + len(m_end.group(1)) + len(num)
        mid_start = max(0, pad.rfind('，', 0, eq), pad.rfind(',', 0, eq), pad.rfind('。', 0, eq), pad.rfind('．', 0, eq))
        for kw in ('则', '那么', '求'):
            k = pad.rfind(kw, 0, eq)
            if k > mid_start:
                mid_start = k
        if mid_start == 0 and not re.match(r'^\s*(则|那么|求)', pad):
            pass
        prefix_ok = pad[:eq][mid_start:mid_start + 2].strip() in ('', '则', '那么', '求', '，', ',', '。', '．')
        narrow = prefix_ok and (eq - mid_start) <= 30
        wide = bool(re.search(r'[+−\-×÷√|]', pad[:eq])) and eq > 0
        if not (narrow or wide):
            new_lines.append(ln)
            continue
        if BAD_WORD.search(pad) or re.search(r'解方程', pad):
            rej.append((qid, 'bad word', pad.strip()[-90:]))
            new_lines.append(ln)
            continue
        tailseg = pad[mid_start:eq]
        if re.search(r'其中|^设|设[xyzknm]|已知', tailseg):
            rej.append((qid, 'assignment', pad.strip()[-90:]))
            new_lines.append(ln)
            continue
        if num in ('0', '0.0') and not re.search(r'则|那么', pad[max(0, eq - 40):eq]):
            rej.append((qid, 'equation zero', pad.strip()[-90:]))
            new_lines.append(ln)
            continue
        rest = ln[num_end:].replace('\u3000', ' ').lstrip(' \t')
        new_ln = ln[:eq] + '＝\u3000' + rest
        new_lines.append(new_ln)
        done = True
        hitline = (ln.strip(), new_ln.strip())
    if done:
        ok.append((qid, '\n'.join(new_lines), hitline))
    else:
        rej.append((qid, 'no match', h[4]))

print('ACCEPT', len(ok), 'REJECT', len(rej))
print('==== REJECTED ====')
for r in rej:
    print('  ', r[0], r[1], '|', r[2][:95])
print('==== ACCEPTED ====')
for qid, ns, hl in ok:
    print(qid, '||', hl[0][-64:], '=>', hl[1][-64:])
json.dump([{'qid': q[0], 'old': q[2][0], 'new_stem': q[1]} for q in ok],
          open(r'E:\jin\netclass\data\_o25_ok.json', 'w', encoding='utf-8'), ensure_ascii=False)
