# -*- coding: utf-8 -*-
r"""health_scan.py —— 全库题目体检（只读，不动库）

输出：data\export\题目体检_20261205.csv + 控制台汇总
判据均可在文本层判定，不依赖看图。
"""
import sqlite3, json, re, csv, os, sys, collections, time

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\题目体检_20261205.csv'
LOG = r'E:\jin\netclass\data\export\题目体检_进度.txt'

RE_SOLVE = re.compile(r'^\s*(解|证明|答)\s*[:：]')
RE_NUM = re.compile(r'(?<!\d)(\d{1,2})\s*[．.]')
RE_LETTER = re.compile(r'^[A-H]$')

t0 = time.time()
c = sqlite3.connect(DB)

# 资源信息（小表，一次载入）
res = {}
for rid, subj, grade, name in c.execute("select id, subject, grade, name from resources"):
    res[rid] = (subj or '', grade or '', name or '')

# 卷级题号断裂
broken = {}
for rid, n, span in c.execute(
        "select resource_id, count(*), max(seq)-min(seq)+1 from questions "
        "where pickable=1 group by resource_id"):
    if n != span:
        broken[rid] = (n, span)
print('题号断裂卷:', len(broken))

hit_cnt = collections.Counter()
rows_out = []
total = 0
cur = c.execute("select id, resource_id, seq, qtype, stem, options, answer, analysis, images "
                "from questions where pickable=1")

while True:
    batch = cur.fetchmany(20000)
    if not batch:
        break
    for qid, rid, seq, qt, stem, opts, ans, ana, imgs in batch:
        total += 1
        stem = stem or ''
        ana = ana or ''
        ans = (ans or '').strip()
        tags = []

        try:
            olist = json.loads(opts or '[]')
        except Exception:
            olist = []
        olist = [str(x) for x in olist]
        nonempty = [x for x in olist if x.strip()]

        # 1 答案不在选项范围内（单字母答案）
        if qt in ('choice', 'multi') and nonempty and RE_LETTER.match(ans):
            idx = ord(ans) - 65
            if idx >= len(nonempty):
                tags.append('答案超出选项数')

        # 2 答案空白但解析有内容
        if not ans and len(ana) > 20:
            tags.append('答案空但解析有')

        # 3 题干以解/证明/答开头
        if RE_SOLVE.match(stem):
            tags.append('题干是解答开头')

        # 4 选择题选项重复
        if qt in ('choice', 'multi') and len(nonempty) >= 2:
            s = [re.sub(r'\s+', '', x) for x in nonempty]
            if len(set(s)) < len(s):
                tags.append('选项重复')

        # 5 选择题选项数异常
        if qt in ('choice', 'multi') and not (2 <= len(nonempty) <= 5):
            tags.append('选项数异常')

        # 6 解析开头引用了别的题号
        head = ana[:40]
        m = RE_NUM.search(head)
        if m and seq and int(m.group(1)) != int(seq):
            tags.append('解析题号不符')

        # 7 题干过短
        if len(re.sub(r'\s+', '', stem)) < 6:
            tags.append('题干过短')

        # 8 卷内题号断裂
        if rid in broken:
            tags.append('卷内题号断裂')

        if tags:
            hit_cnt[len(tags)] += 1
            subj, grade, name = res.get(rid, ('', '', ''))
            rows_out.append((qid, rid, seq, subj, grade, ';'.join(tags), ans[:10],
                             stem[:90].replace('\n', ' ')))
    if total % 100000 == 0:
        with open(LOG, 'w', encoding='utf-8') as f:
            f.write('%d 题，命中 %d，%.0fs' % (total, len(rows_out), time.time() - t0))

print('扫描 %d 题，命中 %d 题（%.1f%%），耗时 %.0fs'
      % (total, len(rows_out), 100.0 * len(rows_out) / max(total, 1), time.time() - t0))
print('\n按命中项数分布：')
for k in sorted(hit_cnt):
    print('  命中 %d 项: %6d 题' % (k, hit_cnt[k]))

tag_cnt = collections.Counter()
for r in rows_out:
    for t in r[5].split(';'):
        tag_cnt[t] += 1
print('\n按检查项：')
for t, n in tag_cnt.most_common():
    print('  %-16s %7d' % (t, n))

rows_out.sort(key=lambda r: -len(r[5].split(';')))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '学科', '年级', '命中项', '答案', '题干头'])
    w.writerows(rows_out)
print('\n清单:', OUT, len(rows_out), '行')
c.close()
