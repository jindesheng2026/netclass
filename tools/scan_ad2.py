# -*- coding: utf-8 -*-
r"""scan_ad2.py —— 精确判据扫广告（去掉关键词误伤）
输出: data\export\广告混入_精确_20261205.csv
"""
import os, re, csv, sqlite3, time

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\广告混入_精确_20261205.csv'

PATS = [
    ('网址', re.compile(r'https?://|www\.\w|\bzxxk\b|zhikang|k\.Com\]|\.com/|\.cn/', re.I)),
    ('加微信', re.compile(r'(加|关注|添加).{0,6}微信.{0,3}\d{5,}|微信.{0,3}[:：]\s*[A-Za-z0-9_\-]{4,}')),
    ('公众号引流', re.compile(r'(关注|搜索|添加).{0,8}公众号|公众号\s*【[^】]{2,12}】|版权归.{0,10}公众号')),
    ('网店引流', re.compile(r'(淘宝店|微店|商铺)[）)：:]|微店\s*[:：]|淘宝店\s*[:：]')),
    ('维权声明', re.compile(r'维权声明|反盗版|版权所有.{0,6}侵权|侵权必究')),
    ('组卷水印', re.compile(r'[a-zA-Z]\.[cC]om|组卷网|菁优网|学科网|21世纪教育网')),
]

def main():
    c = sqlite3.connect(DB, timeout=300); c.text_factory = str
    cur = c.cursor()
    cur.execute("""select q.id, q.resource_id, q.seq, q.pickable, q.stem, r.name
                   from questions q join resources r on r.id=q.resource_id""")
    hits, n = [], 0
    t0 = time.time()
    while True:
        rows = cur.fetchmany(20000)
        if not rows:
            break
        for qid, rid, seq, pk, stem, rname in rows:
            n += 1
            if not stem:
                continue
            tags = [t for t, p in PATS if p.search(stem)]
            # 卷名页眉：题干末 60 字里出现本卷名
            base = re.sub(r'\.(pdf|docx?)$', '', rname or '', flags=re.I)
            base = re.sub(r'^【[^】]*】', '', base).strip()
            if len(base) >= 10 and base in stem[-60:]:
                tags.append('卷名页眉')
            if tags:
                hits.append((qid, rid, seq, pk, '|'.join(tags),
                             (stem or '')[:90].replace('\n', ' '),
                             (stem or '')[-70:].replace('\n', ' '), rname))
    from collections import Counter
    cnt = Counter()
    for h in hits:
        for t in h[4].split('|'):
            cnt[t] += 1
    print('总题 %d，命中 %d（%.2f%%），池内 %d，用时 %.0fs' %
          (n, len(hits), 100.0 * len(hits) / max(1, n), sum(1 for h in hits if h[3] == 1), time.time() - t0))
    print('\n特征分布:')
    for k, v in cnt.most_common():
        print('  %-10s %6d 题' % (k, v))
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['题id', '卷id', 'seq', 'pickable', '特征', '题干头', '题干尾', '卷名'])
        w.writerows(hits)
    print('\n清单:', OUT)
    c.close()

if __name__ == '__main__':
    main()
