# -*- coding: utf-8 -*-
"""把扫描结果里「合格卷」（gate=ok）登记进 resources，并输出解析清单 CSV。

  python tools/import_scan.py ph    --dry     # 预览
  python tools/import_scan.py ph    --run     # 写库并出清单
  python tools/import_scan.py math  --run

合格标准：gate == 'ok'（有题目、有答案、非扫描件、非讲义）
输出：data/待解析_物理.csv / data/待解析_数学.csv（供 tools/parse_batch.py）
"""
import csv, json, os, re, sqlite3, sys, time

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
DB = os.path.join(ROOT, 'data', 'app.db')
SRC = r'E:\BaiduNetdiskDownload\初中整理266'

SUBJ = {'ph': ('物理', '物理'), 'math': ('数学', '数学'),
        '语文': ('语文', 'scan_语文'), '英语': ('英语', 'scan_英语'),
        '历史': ('历史', 'scan_历史'), '道法': ('道法', 'scan_道法'),
        '生物': ('生物', 'scan_生物'), '地理': ('地理', 'scan_地理'),
        '科学': ('科学', 'scan_科学'), '化学': ('化学', 'scan_化学')}
TERM = {'上册': '上', '下册': '下', '上': '上', '下': '下'}
CH = re.compile(r'第\s*(\d{1,2})\s*章')
UN = re.compile(r'第\s*(\d{1,2})\s*单元')
YEAR = re.compile(r'(20\d{2})\s*[-—~]\s*(20\d{2})|(20\d{2})')


def category(path, name):
    j = path + '/' + name
    if re.search(r'中考|学业水平|真题', j):
        return '统考真题'
    if re.search(r'模拟|一模|二模|三模', j):
        return '模拟卷'
    if re.search(r'期末|期中', j):
        return '统考真题'
    if re.search(r'单元|第\d+章', j):
        return '单元测试'
    if re.search(r'专题|专项|培优|压轴', j):
        return '专项训练'
    return '统考真题'


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else 'ph'
    run = '--run' in sys.argv
    subject, tag = SUBJ[which]
    src = os.path.join(ROOT, 'data', '%s.jsonl' % tag if tag.startswith('scan_') else '%s_scan.jsonl' % tag)
    rows = []
    for line in open(src, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get('gate') != 'ok':
            continue
        rel = r.get('rel') or ''
        path = os.path.join(SRC, rel)
        if not os.path.exists(path):
            continue
        rows.append(r)

    # 按相对路径去重（同一目录下重复扫描才丢；不同章的「同步练习.pdf」必须都留）
    seen, uniq = set(), []
    for r in rows:
        rel = r.get('rel') or ''
        if rel in seen:
            continue
        seen.add(rel)
        uniq.append(r)
    rows = uniq

    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    exist = {x[0] for x in db.execute('select path from resources')}
    todo = []
    for r in rows:
        path = os.path.join(SRC, r['rel'])
        if path in exist:
            continue
        nm = r.get('name') or os.path.basename(path)
        m = CH.search(nm) or UN.search(nm)
        chapter = int(m.group(1)) if m else 0
        ym = YEAR.search(os.path.dirname(r['rel']) + '/' + nm)
        todo.append({
            'path': path, 'name': nm, 'ext': os.path.splitext(nm)[1].lower(),
            'size': os.path.getsize(path), 'mtime': os.path.getmtime(path),
            'stage': '初中', 'grade': r.get('grade') or '', 'subject': subject,
            'category': category(os.path.dirname(r['rel']), nm),
            'edition': r.get('ver') or '',
            'book_term': TERM.get(r.get('term') or '', ''),
            'chapter': chapter,
            'year': (ym.group(0).replace('—', '-').replace('~', '-') if ym else ''),
        })

    print('%s 合格卷 %d，库里已有 %d，待登记 %d' % (subject, len(rows), len(rows) - len(todo), len(todo)))
    from collections import Counter
    print('  年级:', dict(Counter(x['grade'] for x in todo)))
    print('  册次:', dict(Counter(x['book_term'] or '(空)' for x in todo)))
    print('  版本:', dict(Counter(x['edition'] or '(空)' for x in todo).most_common(8)))
    if not run:
        print('（dry 模式，未写库）')
        return

    now = time.time()
    db.executemany("""insert into resources
        (path,name,ext,size,mtime,stage,grade,subject,category,edition,year,book_term,chapter,
         is_exam,parse_status,question_count,answer_count)
        values (?,?,?,?,?,?,?,?,?,?,?,?,?,1,'pending',0,0)""",
        [(x['path'], x['name'], x['ext'], x['size'], x['mtime'], x['stage'], x['grade'],
          x['subject'], x['category'], x['edition'], x['year'], x['book_term'], x['chapter'])
         for x in todo])
    db.commit()

    out = os.path.join(ROOT, 'data', '待解析_%s.csv' % subject)
    ids = {r[1]: r[0] for r in db.execute('select id,path from resources')}
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['id', 'name', 'path', 'ext', 'size'])
        n = 0
        for x in todo:
            rid = ids.get(x['path'])
            if rid:
                w.writerow([rid, x['name'], x['path'], x['ext'], x['size']])
                n += 1
    print('已登记 %d 卷，用时 %.1f 秒，清单 -> %s' % (n, time.time() - now, out))


if __name__ == '__main__':
    main()
