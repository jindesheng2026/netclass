# -*- coding: utf-8 -*-
"""深圳中考真题一键刷新：先入库新文件，再打 sz_set='zhongkao'

用法：
    python tools/refresh_sz.py
把新卷子拷进 D:\\资料库\\01 教学资源\\中考真题\\历年深圳中考试卷\\<年份>年中考真题\\ 后跑一次即可。
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ROOT_DIR = r'D:\资料库\01 教学资源\中考真题\历年深圳中考试卷'

sys.path.insert(0, ROOT)


def count_files():
    n = 0
    if not os.path.isdir(ROOT_DIR):
        return -1
    for _dp, _ds, fs in os.walk(ROOT_DIR):
        n += sum(1 for f in fs if os.path.splitext(f)[1].lower() in ('.pdf', '.doc', '.docx'))
    return n


def main():
    print('目录：' + ROOT_DIR)
    before = count_files()
    print('盘上文档数：%d' % before)

    # 1) 索引新文件（题库资料库入库）
    print('\n[1/2] 重建资料库索引 ...')
    import catalog
    st = catalog.build_catalog()
    print('      完成：%s 个文件，用时 %ss' % (st.get('files'), st.get('seconds')))

    # 2) 打「深圳中考真题」标
    print('\n[2/2] 打标 sz_set=zhongkao ...')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'build_sz_true.py')], cwd=ROOT)
    if r.returncode != 0:
        print('打标失败，退出码 %d' % r.returncode)
        return r.returncode

    # 3) 按年汇总
    import sqlite3
    from collections import Counter
    db = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
    rows = db.execute("SELECT year FROM resources WHERE sz_set='zhongkao'").fetchall()
    cnt = Counter((x[0] or '(空)') for x in rows)
    print('\n当前各年卷数：')
    for y in sorted(cnt):
        print('   %-8s %d' % (y, cnt[y]))
    print('   合计     %d' % len(rows))
    return 0


if __name__ == '__main__':
    sys.exit(main())
