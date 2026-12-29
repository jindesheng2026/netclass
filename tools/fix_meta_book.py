# -*- coding: utf-8 -*-
"""补数学卷的版本（edition）与册（book_term）——默认干跑。

依据：
  1) 版本：卷名优先、路径其次，匹配教材版本词表（含五四制变体）。
  2) 册：卷名/路径里的“上册/下册/第一学期/第二学期”直接定；
     否则用章号（“第N章”或“X.Y”里的 X）去 textbook_toc.json 的版本册目录里查，
     只有唯一落册时才写；北师大版这类每册章号重置（都 1–6）的，章号无法定册，直接放弃。

只写“唯一确定”的，冲突/歧义进清单，不改已有非空值。

用法：
    python tools\fix_meta_book.py            # 干跑
    python tools\fix_meta_book.py --run      # 写库
    python tools\fix_meta_book.py --sample 30
"""
import io
import json
import os
import re
import sqlite3
import sys
import csv
import collections

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(BASE, 'data', 'app.db')
TOC = os.path.join(BASE, 'data', 'textbook_toc.json')
OUT = os.path.join(BASE, 'data', 'export')

# 版本词表：正则 -> 写入的 edition 值
EDITIONS = [
    # 必须带“版/出版社/（简称）”，避免把“北京师范大学南山附属学校”这类校名当成教材版本
    ('人教版（五四制）', r'人教.{0,4}五四制|五四制.{0,4}人教'),
    ('鲁教版（五四制）', r'鲁教版?.{0,4}五四制|五四制.{0,4}鲁教'),
    ('沪教版（五四制）', r'沪教版?.{0,4}五四制'),
    ('北师大版', r'北师大版|北京师范大学出版社|[（(]\s*北师大\s*[）)]'),
    ('华师大版', r'华师大版|华东师范大学出版社|[（(]\s*华师\s*[）)]'),
    ('人教版', r'人教(?:A|B)?版|人民教育出版社|[（(]\s*人教\s*[）)]'),
    ('苏科版', r'苏科版|江苏科学技术出版社|[（(]\s*苏科\s*[）)]'),
    ('苏教版', r'苏教版|江苏教育出版社|苏教数学|[（(]\s*苏教\s*[）)]'),
    ('冀教版', r'冀教版|河北教育出版社|[（(]\s*冀教\s*[）)]'),
    ('北京版', r'北京版|北京课改版|北京教育出版社'),
    ('青岛版', r'青岛版|[（(]\s*青岛\s*[）)]'),
    ('沪科版', r'沪科版|上海科学技术出版社|[（(]\s*沪科\s*[）)]'),
    ('湘教版', r'湘教版|湖南教育出版社|[（(]\s*湘教\s*[）)]'),
    ('浙教版', r'浙教版|浙江教育出版社|[（(]\s*浙教\s*[）)]'),
    ('鲁教版', r'鲁教版|山东教育出版社'),
]
# 册词：卷名/路径里的显式信号（必须先于章号采信）
TERM_UP = r'上册|第一学期|上学期|(?:七|八|九|7|8|9)\s*年级?(?:数学)?\s*上|(?:七|八|九|7|8|9)上(?:\s|$|册|期|数学)'
TERM_DN = r'下册|第二学期|下学期|(?:七|八|九|7|8|9)\s*年级?(?:数学)?\s*下|(?:七|八|九|7|8|9)下(?:\s|$|册|期|数学)'
TERM_RE = [('上', TERM_UP), ('下', TERM_DN)]
CH_RE = re.compile(r'第\s*([0-9]{1,2})\s*章')
SEC_RE = re.compile(r'(?<![\d.])([0-9]{1,2})[.．]([0-9]{1,2})(?![\d.])')
VOLKEY = {'七年级': '7', '八年级': '8', '九年级': '9'}


def load_toc():
    d = json.load(io.open(TOC, encoding='utf-8'))
    toc = {}
    for k, v in d.items():
        parts = k.split('|')
        if len(parts) != 3:
            continue
        ed, subj, vol = parts
        toc[(ed, subj, vol)] = {int(x['ch']) for x in v if str(x.get('ch', '')).isdigit()}
    return toc


def pick_edition(text):
    for name, pat in EDITIONS:
        if re.search(pat, text):
            return name
    return ''


def main():
    run = '--run' in sys.argv
    sample = 0
    if '--sample' in sys.argv:
        try:
            sample = int(sys.argv[sys.argv.index('--sample') + 1])
        except Exception:
            sample = 20
    toc = load_toc()
    c = sqlite3.connect(DB, timeout=180)
    c.text_factory = str
    cur = c.cursor()
    rows = cur.execute("""SELECT id,name,path,grade,edition,book_term,question_count
                          FROM resources WHERE subject='数学' AND coalesce(question_count,0)>0""").fetchall()
    print('数学有题卷', len(rows))

    ed_plan, term_plan, amb, noed = [], [], [], []
    for rid, name, path, grade, ed, term, qn in rows:
        nm = name or ''
        pt = path or ''
        text = nm + ' ' + pt
        old_ed = (ed or '').strip()
        old_term = (term or '').strip()
        # --- 版本
        new_ed = ''
        if old_ed in ('', '未标注版本', '通用', '通用版'):
            cand = pick_edition(nm) or pick_edition(pt)
            if cand:
                new_ed = cand
            elif old_ed == '':
                noed.append((rid, nm, qn, '无版本词'))
        use_ed = new_ed or (old_ed if old_ed not in ('', '未标注版本', '通用', '通用版') else '')
        # --- 册
        new_term = ''
        src = ''
        if not old_term:
            t = ''
            # “全册/上下册/两册”这类跨册卷不能定册
            if re.search(r'全册|上下册|两册|全一册', text):
                pass
            else:
              for v, pat in TERM_RE:
                if re.search(pat, nm) or re.search(pat, pt):
                    t = v
                    break
            if t:
                new_term, src = t, '名称'
            elif use_ed and (grade or '').strip() in VOLKEY:
                g = VOLKEY[grade.strip()]
                chs = set()
                m = CH_RE.search(text)
                if m:
                    chs.add(int(m.group(1)))
                else:
                    for mm in SEC_RE.finditer(text):
                        chs.add(int(mm.group(1)))
                if chs:
                    up = toc.get((use_ed, '数学', g + 's'), set())
                    dn = toc.get((use_ed, '数学', g + 'x'), set())
                    in_up = chs & up
                    in_dn = chs & dn
                    if in_up and not in_dn:
                        new_term, src = '上', '章号'
                    elif in_dn and not in_up:
                        new_term, src = '下', '章号'
                    elif in_up and in_dn:
                        amb.append((rid, nm, use_ed, grade, '|'.join(map(str, sorted(chs))), qn, '章号跨上下册'))
        if new_ed:
            ed_plan.append((rid, nm, old_ed, new_ed, qn))
        if new_term:
            term_plan.append((rid, nm, use_ed or old_ed, grade, new_term, qn, src))

    print('=== 可补版本 %d 卷（题 %d）' % (len(ed_plan), sum(x[4] or 0 for x in ed_plan)))
    print('=== 可补册   %d 卷（题 %d）' % (len(term_plan), sum(x[5] or 0 for x in term_plan)))
    both = {x[0] for x in ed_plan} & {x[0] for x in term_plan}
    print('    两者都可补 %d 卷（题 %d）' % (len(both), sum(x[4] or 0 for x in ed_plan if x[0] in both)))
    print('=== 章号歧义 %d 卷；无版本词 %d 卷' % (len(amb), len(noed)))
    print('=== 版本补全分布', collections.Counter(x[3] for x in ed_plan).most_common(10))
    print('=== 册依据', collections.Counter(x[6] for x in term_plan).most_common())

    os.makedirs(OUT, exist_ok=True)
    p1 = os.path.join(OUT, '元数据补版本册_版本_20261205.csv')
    with io.open(p1, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['卷id', '卷名', '原版本', '新版本', '题数'])
        w.writerows(ed_plan)
    p2 = os.path.join(OUT, '元数据补版本册_册_20261205.csv')
    with io.open(p2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['卷id', '卷名', '版本', '年级', '新册', '题数', '依据'])
        w.writerows(term_plan)
    p3 = os.path.join(OUT, '元数据补版本册_歧义_20261205.csv')
    with io.open(p3, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['卷id', '卷名', '版本', '年级', '章号', '题数', '原因'])
        w.writerows(amb)
    print('清单:', p1, p2, p3)

    if sample:
        print('=== 版本抽样')
        step = max(1, len(ed_plan) // max(1, sample // 2)) if ed_plan else 1
        for x in ed_plan[::step][:max(1, sample // 2)]:
            print('  %s | %s | %s→%s' % (x[0], (x[1] or '')[:42], x[2] or '空', x[3]))
        print('=== 册抽样')
        step = max(1, len(term_plan) // max(1, sample // 2)) if term_plan else 1
        for x in term_plan[::step][:max(1, sample // 2)]:
            print('  %s | %s | %s %s→%s [%s]' % (x[0], (x[1] or '')[:42], x[2] or '空', x[3] or '?', x[4], x[6]))

    if run:
        n1 = n2 = 0
        for x in ed_plan:
            cur.execute("UPDATE resources SET edition=? WHERE id=? AND coalesce(edition,'') IN ('','未标注版本','通用','通用版')",
                        (x[3], x[0]))
            n1 += cur.rowcount
        for x in term_plan:
            cur.execute("UPDATE resources SET book_term=? WHERE id=? AND coalesce(book_term,'')=''", (x[4], x[0]))
            n2 += cur.rowcount
        c.commit()
        print('写库：版本 %d 卷、册 %d 卷' % (n1, n2))
        print('剩余空版本', cur.execute("select count(*) from resources where subject='数学' and question_count>0 and coalesce(edition,'') in ('','未标注版本')").fetchone()[0])
        print('剩余空册', cur.execute("select count(*) from resources where subject='数学' and question_count>0 and coalesce(book_term,'')=''").fetchone()[0])


if __name__ == '__main__':
    main()
