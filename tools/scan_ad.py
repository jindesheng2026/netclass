# -*- coding: utf-8 -*-
r"""scan_ad.py —— 全库扫广告/页眉混入
输出: data\export\广告混入_20261205.csv
"""
import os, re, csv, sqlite3, time

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\广告混入_20261205.csv'

# 品牌/联系方式类
KW = ['曹老师', '扫码关注', '扫码', '微信公众号', '公众号', '微信号', '加微信',
      '淘宝', '店铺', '微店', 'QQ群', '群号', '客服', '咨询电话', '联系电话',
      '版权所有', '侵权', '免费下载', '独家', '提分快', '教思考']
# 域名
URL = re.compile(r'(www\.|http|\.com|\.cn|\.net)', re.I)

def main():
    c = sqlite3.connect(DB, timeout=300)
    c.text_factory = str
    cur = c.cursor()
    cur.execute("""select q.id, q.resource_id, q.seq, q.pickable, q.stem, r.name
                   from questions q join resources r on r.id=q.resource_id""")
    hits = []
    n = 0
    t0 = time.time()
    while True:
        rows = cur.fetchmany(20000)
        if not rows:
            break
        for qid, rid, seq, pk, stem, rname in rows:
            n += 1
            if not stem:
                continue
            tags = []
            for k in KW:
                if k in stem:
                    tags.append(k)
            if URL.search(stem):
                tags.append('URL')
            # 本卷名（去扩展名）出现在题干里 = 页眉混入
            base = re.sub(r'\.(pdf|docx?|PDF)$', '', rname or '')
            base = re.sub(r'^【[^】]*】', '', base).strip()
            if len(base) >= 8 and base in stem:
                tags.append('卷名页眉')
            if tags:
                hits.append((qid, rid, seq, pk, '|'.join(dict.fromkeys(tags)), (stem or '')[:120].replace('\n', ' '), rname))
        if n % 200000 < 20000:
            print('  已扫 %d 题，命中 %d，%.0fs' % (n, len(hits), time.time() - t0), flush=True)
    print('总题 %d，命中 %d 题（%.2f%%），用时 %.0fs' % (n, len(hits), 100.0 * len(hits) / max(1, n), time.time() - t0))
    # 按特征统计
    from collections import Counter
    cnt = Counter()
    for h in hits:
        for t in h[4].split('|'):
            cnt[t] += 1
    print('\n特征分布:')
    for k, v in cnt.most_common():
        print('  %-12s %6d 题' % (k, v))
    print('\n池内命中:', sum(1 for h in hits if h[3] == 1))
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['题id', '卷id', 'seq', 'pickable', '特征', '题干片段', '卷名'])
        w.writerows(hits)
    print('清单:', OUT)
    c.close()

if __name__ == '__main__':
    main()
