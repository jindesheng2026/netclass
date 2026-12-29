# -*- coding: utf-8 -*-
r"""scan_noans.py —— 标记「源文件本就无答案」的卷（考试版 + 空白答题纸）

规则：
  A = parse_status='noanswer' 的卷（有题无答案）
  B = parse_status='failed' 且 question_count<=2，且其题目去掉题号后无实质内容（空白答题纸）
  配对键 = (所在目录, 去掉「考试版/答题纸/答案」等后缀的卷名)
  配对成功 -> A 标 src_noans=1
只标记，不改题、不出池。默认 dry-run。
"""
import sqlite3, re, os, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\源文件无答案_20261205.csv'
APPLY = '--apply' in sys.argv

# 后缀标签
TAG = r'(?:考试版|原卷版|学生版|教师版|含答案|无答案|解析版|答案解析|答题纸|答题卡|答案|试卷|练习)'
BRK = r'[（(【\[]' + TAG + r'[)）】\]]'


def norm(name):
    s = os.path.splitext(name or '')[0]
    s = re.sub(BRK, '', s)
    s = re.sub(r'[\s\-—_（）()【】\[\]·,，.。]', '', s)
    return s


def is_blank_sheet(rid):
    """答题纸是否只有题号、没有实质内容"""
    rows = list(sqlite3.connect(DB).execute(
        'select stem from questions where resource_id=?', (rid,)))
    if not rows:
        return False
    for (stem,) in rows:
        s = re.sub(r'[\d\s\.、．()（）【】]', '', stem or '')
        if len(s) > 3:
            return False
    return True


def main():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row

    # noanswer 卷
    noans = {}
    for r in c.execute("select id,name,path,subject,grade,question_count from resources where parse_status='noanswer'"):
        k = (os.path.dirname(r['path'] or ''), norm(r['name']))
        noans.setdefault(k, []).append(r)

    # 空白答题纸
    blanks = []
    for r in c.execute("select id,name,path,question_count from resources where parse_status='failed' and coalesce(question_count,0)<=2"):
        if is_blank_sheet(r['id']):
            blanks.append(r)
    print('空白答题纸卷：%d' % len(blanks))

    hit, seen = [], set()
    for b in blanks:
        k = (os.path.dirname(b['path'] or ''), norm(b['name']))
        for a in noans.get(k, []):
            if a['id'] in seen:
                continue
            seen.add(a['id'])
            hit.append((a['id'], (a['name'] or '')[:56], b['id'], a['subject'], a['grade'], a['question_count']))

    print('配对成功（源文件无答案）：%d 卷' % len(hit))
    for h in hit[:10]:
        print('  考试版#%d %s  <- 答题纸#%d' % (h[0], h[1], h[2]))

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['考试版卷id', '卷名', '答题纸卷id', '科目', '年级', '题数'])
        w.writerows(hit)
    print('清单 ->', OUT)

    if not APPLY:
        print('\ndry-run，未改动。加 --apply 标记。')
        c.close()
        return

    cols = {r[1] for r in c.execute('pragma table_info(resources)')}
    if 'src_noans' not in cols:
        c.execute('alter table resources add column src_noans integer default 0')
        print('已加字段 resources.src_noans')
    for qid, *_ in hit:
        c.execute('update resources set src_noans=1 where id=?', (qid,))
    c.commit()
    print('已标记 %d 卷' % len(hit))
    c.close()


if __name__ == '__main__':
    main()
