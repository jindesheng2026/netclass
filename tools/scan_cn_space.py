# -*- coding: utf-8 -*-
r"""scan_cn_space.py —— 测「中文 空格 中文」这条塌陷判据的命中与误伤"""
import sqlite3, re, random

DB = r'E:\jin\netclass\data\app.db'
PAT = re.compile(r'[\u4e00-\u9fa5] [\u4e00-\u9fa5]')
PAT2 = re.compile(r'[\u4e00-\u9fa5] {1}[\u4e00-\u9fa5]')

def main():
    c = sqlite3.connect(DB, timeout=300); c.text_factory = str
    cur = c.cursor()
    total = cur.execute("select count(*) from questions where pickable=1").fetchone()[0]
    cur.execute("select id, stem from questions where pickable=1")
    hit = []; n = 0
    while True:
        rows = cur.fetchmany(50000)
        if not rows: break
        for qid, s in rows:
            n += 1
            if s and PAT.search(s):
                hit.append((qid, s))
    print('池内 %d 题，命中「中 文」%d 题 (%.2f%%)' % (total, len(hit), 100.0 * len(hit) / max(1, n)))
    random.seed(7)
    for qid, s in random.sample(hit, min(15, len(hit))):
        seg = s
        m = PAT.search(seg)
        i = m.start() if m else 0
        print('  #%s …%s…' % (qid, s[max(0, i - 25):i + 25].replace('\n', ' ')))

if __name__ == '__main__':
    main()
