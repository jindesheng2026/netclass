# -*- coding: utf-8 -*-
"""按题库字段归档合格试卷原件到 D 盘（城市 / 教材版本分目录）。

只归档 parse_status in (parsed, noanswer) 的卷——无答案、扫描件、解析失败的不动。
目标：D:\\资料库\\01 教学资源\\初中\\<年级>\\<学科>\\<类别>\\<城市|版本>\\

  python tools/archive_from_db.py                 # 预览
  python tools/archive_from_db.py --run           # 执行
  python tools/archive_from_db.py --run --subj 物理 数学
"""
import os, re, sys, csv, shutil, sqlite3, collections

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')
DST = r'D:\资料库\01 教学资源\初中'
LIST = os.path.join(ROOT, 'data', 'export', '归档清单_DB.csv')

CITY_SUB = ('统考真题', '中考真题', '模拟卷')   # 这类按城市分，其余按教材版本分
GRADE_FIX = {'八年级上册': '八年级', '八年级下册': '八年级', '七年级上册': '七年级',
             '七年级下册': '七年级', '九年级上册': '九年级', '九年级下册': '九年级'}


def grade_of(g, name):
    g = (g or '').strip()
    if g in GRADE_FIX:
        return GRADE_FIX[g]
    if g in ('七年级', '八年级', '九年级'):
        return g
    if re.search(r'七|7', name):
        return '七年级'
    if re.search(r'八|8', name):
        return '八年级'
    if re.search(r'九|9', name):
        return '九年级'
    return '未标注年级'


def main():
    run = '--run' in sys.argv
    subj = ['物理', '数学', '化学']
    if '--subj' in sys.argv:
        subj = sys.argv[sys.argv.index('--subj') + 1:]

    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    q = """select id,path,name,grade,subject,category,edition,city,book_term,question_count,answer_count
           from resources
           where subject in (%s) and parse_status in ('parsed','noanswer')
             and coalesce(dup_of,0)=0""" % ','.join('?' * len(subj))
    rows = db.execute(q, subj).fetchall()

    keep, miss = [], []
    stat = collections.Counter()
    for r in rows:
        if not os.path.exists(r['path']):
            stat['源文件缺失'] += 1
            miss.append((r['name'], '源文件不存在'))
            continue
        g = grade_of(r['grade'], r['name'])
        cat = r['category'] or '其他'
        if cat in CITY_SUB:
            sub = (r['city'] or '').strip() or '未标注城市'
        else:
            sub = (r['edition'] or '').strip() or '通用'
        dest = os.path.join(DST, g, r['subject'], cat, sub)
        keep.append((r['path'], r['name'], g, r['subject'], cat, r['edition'] or '', r['city'] or '',
                     r['question_count'], r['answer_count'], dest))
        stat['%s/%s' % (r['subject'], cat)] += 1

    print('合格卷 %d，可归档 %d，跳过 %d' % (len(rows), len(keep), len(miss)))
    print('\n科目×类别：')
    for k, v in stat.most_common(20):
        print('  %-18s %d' % (k, v))
    print('\n目标目录（前 25，按文件数）：')
    for d, v in collections.Counter(x[9] for x in keep).most_common(25):
        print('  %-70s %d' % (d.replace(DST, 'D:\\资料库\\01 教学资源\\初中'), v))
    print('\n总目标目录数 %d' % len(set(x[9] for x in keep)))

    os.makedirs(os.path.dirname(LIST), exist_ok=True)
    with open(LIST, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['源文件', '文件名', '年级', '学科', '类别', '版本', '城市', '题数', '答案数', '归档目录', '状态'])
        for x in keep:
            w.writerow([x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9], '已归档' if run else '待归档'])
        for n, why in miss:
            w.writerow(['', n, '', '', '', '', '', '', '', '', '放弃:' + why])
    print('清单 → %s' % LIST)

    if not run:
        print('\n（预览模式，未复制。加 --run 执行）')
        return

    ok = err = 0
    for x in keep:
        os.makedirs(x[9], exist_ok=True)
        t = os.path.join(x[9], x[1])
        if os.path.exists(t):
            base, ext = os.path.splitext(x[1])
            t = os.path.join(x[9], base + '_2' + ext)
        try:
            shutil.copy2(x[0], t)
            ok += 1
        except Exception as e:
            err += 1
            if err <= 5:
                print('  复制失败 %s: %s' % (x[1], e))
        if ok % 500 == 0:
            print('  已复制 %d' % ok, flush=True)
    print('归档完成 %d 份，失败 %d' % (ok, err))


if __name__ == '__main__':
    main()
