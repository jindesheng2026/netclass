# -*- coding: utf-8 -*-
r"""health_scan4.py —— 收紧「解析题号不符」，并按卷聚合看集中度"""
import sqlite3, json, re, csv, os, time, collections

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\题目体检_20261205.csv'

RE_SOLVE = re.compile(r'^\s*(解|求证|证明|答)\s*[:：]')
# 只看解析最开头的题号，且允许【分析】【详解】【解答】前缀
RE_HEAD_NUM = re.compile(r'^\s*(?:【[^】]{2,4}】)?\s*(\d{1,2})\s*[．.、]')
RE_LETTER = re.compile(r'^[A-H]$')

t0 = time.time()
c = sqlite3.connect(DB)
res = {rid: (s or '', g or '', n or '') for rid, s, g, n in
       c.execute("select id, subject, grade, name from resources")}

rows_out = []
tag_cnt = collections.Counter()
per_res = collections.defaultdict(collections.Counter)
total = 0
# 口径：只扫「实际可能出卷」的题（闸已挡掉的卷不再计入，否则永远是假阳性）
BLOCKED = {rid for (rid,) in c.execute(
    "select rid from pool_block where coalesce(active,1)=1")}
cur = c.execute("select id, resource_id, seq, qtype, stem, options, answer, analysis "
                "from questions where pickable=1")
while True:
    batch = cur.fetchmany(20000)
    if not batch:
        break
    for qid, rid, seq, qt, stem, opts, ans, ana in batch:
        if rid in BLOCKED:
            continue
        total += 1
        stem = stem or ''; ana = ana or ''; ans = (ans or '').strip()
        tags = []
        try:
            olist = [str(x) for x in json.loads(opts or '[]')]
        except Exception:
            olist = []
        ne = [x for x in olist if x.strip()]

        if qt in ('choice', 'multi') and ne and RE_LETTER.match(ans):
            if ord(ans) - 65 >= len(ne):
                tags.append('答案超出选项数')
        if not ans and len(ana) > 20:
            tags.append('答案空但解析有')
        if RE_SOLVE.match(stem):
            tags.append('题干是解答开头')
        if qt in ('choice', 'multi') and len(ne) >= 2:
            s = [re.sub(r'\s+', ' ', x).strip() for x in ne]   # 折叠空格，不删除（Maybe≠May be）
            if len(set(s)) < len(s):
                tags.append('选项重复')
        if qt in ('choice', 'multi') and not (2 <= len(ne) <= 5):
            if not ('【IMG:' in stem and not ne):   # 图形选项题：图在题干，合法
                tags.append('选项数异常')
        m = RE_HEAD_NUM.match(ana)
        if m and seq and int(m.group(1)) != int(seq):
            tags.append('解析题号不符')
        if len(re.sub(r'\s+', '', stem)) < 6:
            tags.append('题干过短')

        if tags:
            subj, grade, name = res.get(rid, ('', '', ''))
            rows_out.append((qid, rid, seq, subj, ';'.join(tags), ans[:10],
                             stem[:90].replace('\n', ' ')))
            for t in tags:
                tag_cnt[t] += 1
                per_res[t][rid] += 1

print('扫描 %d 题，命中 %d（%.1f%%），%.0fs'
      % (total, len(rows_out), 100.0 * len(rows_out) / max(total, 1), time.time() - t0))
print('\n按检查项（题数 / 涉及卷数）：')
for t, n in tag_cnt.most_common():
    print('  %-14s %7d 题 / %5d 卷' % (t, n, len(per_res[t])))

print('\n=== 集中度：各判据 top 5 卷 ===')
for t in tag_cnt:
    top = per_res[t].most_common(5)
    print('  %s:' % t)
    for rid, n in top:
        subj, grade, name = res.get(rid, ('', '', ''))
        print('     卷%-7d %2d 题  %-4s %-5s %s' % (rid, n, subj, grade, name[:38]))

rows_out.sort(key=lambda r: -len(r[4].split(';')))
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '学科', '命中项', '答案', '题干头'])
    w.writerows(rows_out)
print('\n清单:', OUT, len(rows_out), '行')

# 仅「答案空但解析有」的卷数分布
c2 = collections.Counter(per_res['答案空但解析有'])
print('\n「答案空但解析有」卷数 %d，单卷题数 top 5: %s'
      % (len(c2), [(r, n) for r, n in c2.most_common(5)]))
c.close()
