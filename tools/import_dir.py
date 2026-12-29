# -*- coding: utf-8 -*-
"""把一个目录下的试卷文件登记进 resources（不解析）

用法:
  python tools/import_dir.py "D:\资料库\04 待归类\新增初中数学试卷" --stage 初中 --subject 数学 --dry
  python tools/import_dir.py "D:\资料库\04 待归类\新增初中数学试卷" --stage 初中 --subject 数学 --run
跳过：答题卡、知识梳理/讲义、教辅整书（必刷题/一遍过/五三/教材全解）。
输出清单 data/新导入_<目录名>.csv 供 tools/parse_with_timeout.py 使用。
"""
import os, sys, re, csv, sqlite3, time

ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')

SKIP_PAT = re.compile(r'答题卡|知识梳理|知识清单|知识点|讲义|学案|教案|复习提纲|思维导图'
                      r'|必刷题|一遍过|五三|教材全解|整书')
YEAR_PAT = re.compile(r'(20\d{2})\s*[-—~]\s*(20\d{2})|(20\d{2})')


def classify(path):
    """返回 (类别, 是否入库)；不入库的给原因"""
    n = os.path.basename(path)
    if re.search(r'答题卡', n):
        return '答题卡', False
    if SKIP_PAT.search(n) or SKIP_PAT.search(os.path.dirname(path)):
        return '讲义/教辅整书', False
    return '试卷', True


def guess_category(path, name):
    j = path + '/' + name
    if re.search(r'中考|学业水平', j):
        return '统考真题'
    if re.search(r'模拟', j):
        return '模拟卷'
    if re.search(r'期末|期中', j):
        return '统考真题'
    if re.search(r'单元|测试', j):
        return '单元测试'
    if re.search(r'专题|专项', j):
        return '专项训练'
    return '统考真题'


def main():
    root = sys.argv[1]
    arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    stage = arg('--stage', '初中')
    subject = arg('--subject', '数学')
    run = '--run' in sys.argv

    import catalog
    db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
    exist = {r[0] for r in db.execute("select path from resources")}

    rows, skipped = [], []
    for r, dirs, fs in os.walk(root):
        for f in fs:
            if not f.lower().endswith(('.doc', '.docx', '.pdf')):
                continue
            p = os.path.join(r, f)
            kind, keep = classify(p)
            if not keep:
                skipped.append((kind, p)); continue
            if p in exist:
                skipped.append(('库里已有', p)); continue
            parts = os.path.relpath(r, root).split(os.sep)
            st, grade, subj = stage, '', subject
            try:
                inf = catalog.infer(parts, f)     # 返回 (stage, grade, subject, category, edition, unit, year)
                grade = inf[1] or ''
                if not subj:
                    subj = inf[2] or ''
            except Exception as e:
                print('  元数据推断跳过:', e)
            if not grade:
                if re.search(r'中考|模拟|一轮|二轮', os.path.relpath(p, root)):
                    grade = '九年级'
            # 目录名里的「七上/九下」比 infer 更准
            m = re.match(r'([七八九])([上下])', parts[0] if parts else '')
            if m:
                grade = {'七': '七年级', '八': '八年级', '九': '九年级'}[m.group(1)] + \
                        {'上': '上册', '下': '下册'}[m.group(2)]
            ym = YEAR_PAT.search(os.path.relpath(p, root))
            year = (ym.group(0).replace('—', '-').replace('~', '-') if ym else '')
            rows.append({'path': p, 'name': f, 'ext': os.path.splitext(f)[1].lower(),
                         'size': os.path.getsize(p), 'mtime': os.path.getmtime(p),
                         'stage': st, 'grade': grade, 'subject': subj,
                         'category': guess_category(r, f), 'year': year})

    from collections import Counter
    print('扫描目录: %s' % root)
    print('入库候选 %d 个：%s' % (len(rows), dict(Counter(r['ext'] for r in rows))))
    print('跳过 %d 个：%s' % (len(skipped), dict(Counter(k for k, _ in skipped))))
    print('年级分布:', dict(Counter(r['grade'] or '(空)' for r in rows)))
    if not run:
        print('（dry 模式，未写库）')
        return

    now = time.time()
    db.executemany("""insert into resources
        (path,name,ext,size,mtime,stage,grade,subject,category,year,is_exam,parse_status,question_count,answer_count)
        values (?,?,?,?,?,?,?,?,?,?,1,'pending',0,0)""",
        [(r['path'], r['name'], r['ext'], r['size'], r['mtime'], r['stage'], r['grade'],
          r['subject'], r['category'], r['year']) for r in rows])
    db.commit()
    out = os.path.join(ROOT, 'data', '新导入_%s.csv' % os.path.basename(root.rstrip('\\/')))
    ids = {r[0]: r[1] for r in db.execute("select id,path from resources where path like ?",
                                          (root.rstrip('\\/') + '%',))}
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh); w.writerow(['id', 'name', 'path', 'ext', 'size'])
        for r in rows:
            if r['path'] in ids:
                w.writerow([ids[r['path']], r['name'], r['path'], r['ext'], r['size']])
    print('已登记 %d 卷，用时 %.1f 秒，清单 -> %s' % (len(rows), time.time() - now, out))


if __name__ == '__main__':
    main()
