# -*- coding: utf-8 -*-
"""「深圳中考真题」专卡数据源：只认 D:\\资料库\\01 教学资源\\中考真题\\历年深圳中考试卷 这个目录

做法
1. 找出库里 path 落在该目录下的所有资源记录（含 .pdf/.doc/.docx）；
2. 沿 dup_of 链找到"主卷"（同一份真题在别处被当成副本，主卷才在列表里显示）；
3. 给主卷打 resources.sz_set = 'zhongkao'，页面直接用 sz_set 过滤。

老师在目录里加了新卷 → 先入库，再重跑本脚本即可刷新。
用法：python tools/build_sz_true.py
"""
import csv
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_PATH  # noqa: E402

ROOT = r'D:\资料库\01 教学资源\中考真题\历年深圳中考试卷'
SET_KEY = 'zhongkao'


def top_of(conn, rid, depth=0):
    """沿 dup_of 链找到最终主卷 id"""
    r = conn.execute('SELECT id, dup_of FROM resources WHERE id=?', (rid,)).fetchone()
    if not r:
        return None
    d = r[1]
    if not d or d == rid or depth > 6:
        return rid
    return top_of(conn, d, depth + 1)


def main():
    if not os.path.isdir(ROOT):
        print('目录不存在：' + ROOT)
        return 1
    disk = []
    for dirpath, _dirs, files in os.walk(ROOT):
        for fn in files:
            if os.path.splitext(fn)[1].lower() in ('.pdf', '.doc', '.docx'):
                disk.append(os.path.join(dirpath, fn))

    conn = sqlite3.connect(DB_PATH, timeout=120)
    cols = [r[1] for r in conn.execute('PRAGMA table_info(resources)')]
    if 'sz_set' not in cols:
        conn.execute('ALTER TABLE resources ADD COLUMN sz_set TEXT')
        conn.commit()
        print('已加列 resources.sz_set')

    rows = conn.execute(
        'SELECT id, path, dup_of FROM resources WHERE path LIKE ?', (ROOT + '%',)).fetchall()
    mains, hit_disk = {}, set()
    for rid, path, _d in rows:
        t = top_of(conn, rid)
        if not t:
            continue
        mains.setdefault(t, []).append(rid)
        hit_disk.add(os.path.normcase(path))

    conn.execute("UPDATE resources SET sz_set=NULL WHERE sz_set=?", (SET_KEY,))
    conn.executemany('UPDATE resources SET sz_set=? WHERE id=?',
                     [(SET_KEY, rid) for rid in mains])
    conn.commit()

    ids = list(mains)
    qn = qs = 0
    if ids:
        r = conn.execute('SELECT COUNT(*), SUM(question_count>0), SUM(question_count) '
                         'FROM resources WHERE id IN (%s)' % ','.join(map(str, ids))).fetchone()
        qn, hasq, qs = r[0], r[1] or 0, r[2] or 0
    print('盘上文件 %d 份；库内落在该目录 %d 条；映射到主卷 %d 份（有题 %d，题 %d 道）'
          % (len(disk), len(rows), qn, hasq, qs))

    missing = [p for p in disk if os.path.normcase(p) not in hit_disk]
    if missing:
        print('未入库的文件 %d 份（需先入库才能显示）：' % len(missing))
        for p in missing[:10]:
            print('   ', os.path.relpath(p, ROOT))

    out = os.path.join('data', '深圳中考真题_卷清单.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['主卷ID', '卷名', '学科', '年份', '题数', '有答案数', '解析状态', '主卷路径', '同目录副本ID'])
        for rid, src in sorted(mains.items(), key=lambda kv: kv[0]):
            r = conn.execute('SELECT name,subject,year,question_count,answer_count,parse_status,path '
                             'FROM resources WHERE id=?', (rid,)).fetchone()
            if not r:
                continue
            w.writerow([rid, r[0], r[1], r[2], r[3], r[4], r[5], r[6],
                        ' '.join(map(str, src))])
    print('清单：' + out)
    conn.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
