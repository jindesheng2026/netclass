# -*- coding: utf-8 -*-
"""把「表格拍平」的连续行加上竖线，交给 _tableize 渲染成真表格。
只查题干(stem)，只改被扫描确认的那一段，其余字符一律不动。
"""
import sys, os, re, csv
sys.path.insert(0, r'E:\jin\netclass')
import db, app

HINT = re.compile(u'下表|统计表|如下表|表中|表格')
TOK = re.compile(r'[^\s]+')
NUMISH = re.compile(r'^[-+﹣－]?\d+(\.\d+)?%?$|^[A-Za-z]{1,2}$|^[（(]?[A-Za-z0-9]{1,3}[)）]$')
CJKLAB = re.compile(u'^[\\u4e00-\\u9fff（(][\\u4e00-\\u9fff\\w（）()/·]{1,}')

LIST = r'E:\jin\netclass\data\export\表格拍平_候选_20261214.csv'
APPLY = '--apply' in sys.argv


def find_block(stem):
    """返回 (i, j, n) 或 None"""
    lines = [l.strip() for l in stem.split('\n') if l.strip()]
    if '|' in stem or not HINT.search(stem):
        return None
    best = None
    for i in range(len(lines) - 1):
        toks0 = TOK.findall(lines[i])
        n = len(TOK.findall(lines[i + 1]))
        if not (3 <= n <= 8):
            continue
        if len(toks0) not in (n, n - 1):
            continue
        if not CJKLAB.match(toks0[0] if toks0 else ''):
            continue
        j = i + 1
        while j < len(lines) and len(TOK.findall(lines[j])) == n:
            j += 1
        run = j - i
        if run < 2:
            continue
        ok = True
        for k in range(i + 1, j):
            if not CJKLAB.match(TOK.findall(lines[k])[0]):
                ok = False
                break
        if not ok:
            continue
        good = total = 0
        for k in range(i + 1, j):
            for t in TOK.findall(lines[k])[1:]:
                total += 1
                if NUMISH.match(t):
                    good += 1
        if total and good / float(total) >= 0.90:
            if not best or run > best[0]:
                best = (run, n, i, j)
    return best


def convert(stem):
    b = find_block(stem)
    if not b:
        return None
    run, n, i, j = b
    raw = stem.split('\n')
    # 只处理非空行，索引映射
    idx = [k for k, l in enumerate(raw) if l.strip()]
    out = list(raw)
    for m in range(i, j):
        line = raw[idx[m]]
        toks = TOK.findall(line)
        if len(toks) == n - 1:
            toks = [''] + toks
        out[idx[m]] = '| ' + ' | '.join(toks) + ' |'
    return '\n'.join(out), b


rows = []
with open(LIST, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        rows.append(int(r['题号']))

print('清单题数', len(rows))

ok = []
skip = []
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid in rows:
            r = c.execute('select id,resource_id,stem from questions where id=?', (qid,)).fetchone()
            if not r:
                skip.append((qid, '不存在'))
                continue
            res = convert(r[2])
            if not res:
                skip.append((qid, 'find_block 未命中'))
                continue
            new, b = res
            # 用 render_q 复验：必须渲染出 table
            h = app.render_q(new, r[1], opt=False)
            if '<table class="q-table">' not in h:
                skip.append((qid, '渲染未出表'))
                continue
            ok.append((qid, r[2], new, b))

print('可转 %d 题，跳过 %d 题' % (len(ok), len(skip)))
for qid, why in skip[:20]:
    print('  跳过 #%d %s' % (qid, why))

if ok:
    prev = r'E:\jin\netclass\data\export\表格拍平_转换预览_20261214.csv'
    with open(prev, 'w', newline='', encoding='utf-8-sig') as f:
        wr = csv.writer(f)
        wr.writerow(['题号', '行数', '列数', '转换后题干'])
        for qid, old, new, b in ok:
            wr.writerow([qid, b[0], b[1], new[:260]])
    print('预览已写', prev)
    print()
    print('--- 抽样 3 条前后对比 ---')
    for qid, old, new, b in ok[:3]:
        print('#' + str(qid))
        print('  前:', old.replace('\n', ' ⏎ ')[:200])
        print('  后:', new.replace('\n', ' ⏎ ')[:200])

if APPLY and ok:
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        c.execute('create table if not exists _qchart_bak as select * from questions where 0')
        for qid, old, new, b in ok:
            c.execute('insert into _qchart_bak select * from questions '
                      'where id=? and id not in (select id from _qchart_bak)', (qid,))
        c.commit()
        print('备份 _qchart_bak 行数 =', c.execute('select count(*) from _qchart_bak').fetchone()[0])
        for qid, old, new, b in ok:
            c.execute('update questions set stem=? where id=?', (new, qid))
        c.commit()
        print('已提交', len(ok), '题')
