# -*- coding: utf-8 -*-
r"""health_scan3.py —— 体检第三版：去掉题号断裂判据，逐项抽验"""
import sqlite3, json, re, csv, os, time, collections

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\题目体检_20261205.csv'

RE_SOLVE = re.compile(r'^\s*(解|求证|证明|答)\s*[:：]')
RE_NUM = re.compile(r'(?<!\d)(\d{1,2})\s*[．.]')
RE_LETTER = re.compile(r'^[A-H]$')

t0 = time.time()
c = sqlite3.connect(DB)
res = {rid: (s or '', g or '', n or '') for rid, s, g, n in
       c.execute("select id, subject, grade, name from resources")}

hit_cnt = collections.Counter()
rows_out = []
samples = collections.defaultdict(list)
total = 0
cur = c.execute("select id, resource_id, seq, qtype, stem, options, answer, analysis "
                "from questions where pickable=1")
while True:
    batch = cur.fetchmany(20000)
    if not batch:
        break
    for qid, rid, seq, qt, stem, opts, ans, ana in batch:
        total += 1
        stem = stem or ''; ana = ana or ''; ans = (ans or '').strip()
        tags = []
        try:
            olist = [str(x) for x in json.loads(opts or '[]')]
        except Exception:
            olist = []
        nonempty = [x for x in olist if x.strip()]

        if qt in ('choice', 'multi') and nonempty and RE_LETTER.match(ans):
            if ord(ans) - 65 >= len(nonempty):
                tags.append('答案超出选项数')
        if not ans and len(ana) > 20:
            tags.append('答案空但解析有')
        if RE_SOLVE.match(stem):
            tags.append('题干是解答开头')
        if qt in ('choice', 'multi') and len(nonempty) >= 2:
            s = [re.sub(r'\s+', '', x) for x in nonempty]
            if len(set(s)) < len(s):
                tags.append('选项重复')
        if qt in ('choice', 'multi') and not (2 <= len(nonempty) <= 5):
            tags.append('选项数异常')
        m = RE_NUM.search(ana[:40])
        if m and seq and int(m.group(1)) != int(seq):
            tags.append('解析题号不符')
        if len(re.sub(r'\s+', '', stem)) < 6:
            tags.append('题干过短')

        if tags:
            hit_cnt[len(tags)] += 1
            subj, grade, name = res.get(rid, ('', '', ''))
            rows_out.append((qid, rid, seq, subj, grade, ';'.join(tags), ans[:10],
                             stem[:90].replace('\n', ' ')))
            for t in tags:
                if len(samples[t]) < 8:
                    samples[t].append((qid, rid, seq, subj, ans[:8],
                                       stem[:70].replace('\n', ' '), ana[:80].replace('\n', ' ')))
    if total % 200000 == 0:
        print('  ...%d' % total)

print('扫描 %d 题，命中 %d（%.1f%%），%.0fs'
      % (total, len(rows_out), 100.0 * len(rows_out) / max(total, 1), time.time() - t0))
print('\n按命中项数：')
for k in sorted(hit_cnt):
    print('  %d 项: %6d' % (k, hit_cnt[k]))
tag_cnt = collections.Counter()
for r in rows_out:
    for t in r[5].split(';'):
        tag_cnt[t] += 1
print('\n按检查项：')
for t, n in tag_cnt.most_common():
    print('  %-16s %7d' % (t, n))

rows_out.sort(key=lambda r: -len(r[5].split(';')))
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '学科', '命中项', '答案', '题干头'])
    w.writerows([(r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]) for r in rows_out])
print('\n清单:', OUT, len(rows_out), '行')

for t in ('解析题号不符', '选项数异常', '题干是解答开头'):
    print('\n=== 抽验：%s ===' % t)
    for s in samples[t][:5]:
        print('  #%-8d 卷%-7d seq%-2d %s ans=%-8s | %s' % (s[0], s[1], s[2], s[3], s[4], s[5]))
        print('      解析头: %s' % s[6])
c.close()
