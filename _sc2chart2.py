# -*- coding: utf-8 -*-
"""全库扫描：表格被拍平成空格分隔的多行（无竖线），题干含「表」提示
判据（v2，允许表头比数据行少一列 —— 表头首格为空）：
  A) 题干不含 '|'
  B) 题干含 「下表|统计表|如下表|表中|表格」
  C) 连续 run>=3 行；后 run-1 行 token 数一致 n(3~8)；首行 token 数 ∈ {n, n-1}
  D) 后 run-1 行从第 2 个 token 起 >=80% 是 数字/小数/1-2字母
"""
import sys, os, re, time, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

LIMIT = None
for a in sys.argv[1:]:
    if a.startswith('--limit='):
        LIMIT = int(a.split('=')[1])

HINT = re.compile(u'下表|统计表|如下表|表中|表格')
TOK = re.compile(r'[^\s]+')
NUMISH = re.compile(r'^[-+﹣－]?\d+(\.\d+)?%?$|^[A-Za-z]{1,2}$|^[（(]?[A-Za-z0-9]{1,3}[)）]$')

OUT = r'E:\jin\netclass\data\export\表格拍平_候选_20261214.csv'
rows = []
n_q = 0
t0 = time.time()

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    cur = c.execute("select id,resource_id,seq,qtype,stem,answer from questions "
                    "where pickable=1 and stem is not null and length(stem)>20")
    while True:
        batch = cur.fetchmany(3000)
        if not batch:
            break
        for qid, rid, seq, qtype, stem, answer in batch:
            n_q += 1
            if '|' in stem or not HINT.search(stem):
                continue
            lines = [l.strip() for l in stem.split('\n') if l.strip()]
            best = None
            for i in range(len(lines)):
                toks0 = TOK.findall(lines[i])
                # 以次行定列数
                if i + 2 >= len(lines):
                    break
                toks1 = TOK.findall(lines[i + 1])
                n = len(toks1)
                if not (3 <= n <= 8):
                    continue
                if len(toks0) not in (n, n - 1):
                    continue
                j = i + 1
                while j < len(lines) and len(TOK.findall(lines[j])) == n:
                    j += 1
                run = j - i
                if run < 3:
                    continue
                good = total = 0
                for k in range(i + 1, j):
                    for t in TOK.findall(lines[k])[1:]:
                        total += 1
                        if NUMISH.match(t):
                            good += 1
                if total and good / float(total) >= 0.80:
                    seg = ' ⏎ '.join(lines[i:j])
                    cand = (run, n, i, j, seg)
                    if not best or cand[0] > best[0]:
                        best = cand
            if best:
                rows.append([qid, rid, seq, qtype, answer or '', best[0], best[1], best[4][:200]])
            if LIMIT and n_q >= LIMIT:
                break
        if LIMIT and n_q >= LIMIT:
            break

print('扫描 %d 题，候选 %d，耗时 %.1fs' % (n_q, len(rows), time.time() - t0))
if rows:
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        wr = csv.writer(f)
        wr.writerow(['题号', '卷ID', '题序', '题型', '答案', '连续行数', '列数', '拍平段'])
        wr.writerows(rows)
    print('已写', OUT)
    if n_q:
        print('外推全库: %.0f 题' % (len(rows) / n_q * 710000))
