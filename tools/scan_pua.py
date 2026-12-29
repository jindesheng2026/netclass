"""扫 PDF 卷的公式字体映射（私有区字符）比例，定位"根号/分数被吞"的卷。

判据：PDF 文本层里 0xE000–0xF8FF 私有区字符占比。数学公式多用 Symbol 字体，
映射失败后这些字符落到私有区，对应根号、分数线、上下标 —— 抽出来后只剩数字，
选项与解析都不可信（如 √5 变 5、1/2 变 "2 ( 1 )"）。

用法：python tools/scan_pua.py [--limit N] [--run]
默认只读；--run 时把结果写入 resources.parse_msg（不改题、不改 pickable）。
输出：data/export/PDF公式层扫描_20261205.csv
"""
import os
import re
import sys
import csv
import sqlite3
import warnings

warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa

import fitz

DB = config.DB_PATH
OUT = os.path.join(config.DATA_DIR, 'export', 'PDF公式层扫描_20261205.csv')
PUA = re.compile(r'[\ue000-\uf8ff]')
MAXPAGE = 12


def broken_ratio(cur, rid):
    """卷内选择题题干括号不配对/尾随数字的比例，作为"结构是否被打断"的旁证。"""
    rows = cur.execute("SELECT stem FROM questions WHERE resource_id=? AND qtype='choice'", (rid,)).fetchall()
    if not rows:
        return 0, 0
    n = 0
    for (s,) in rows:
        s = s or ''
        a = s.count('（') + s.count('(')
        b = s.count('）') + s.count(')')
        if a != b or re.search(r'[）)]\s*\d\s*$', s.strip()):
            n += 1
    return n, len(rows)


def main():
    conn = sqlite3.connect(DB, timeout=180)
    conn.text_factory = str
    cur = conn.cursor()
    rows = cur.execute("""SELECT id,name,path,stage,grade,subject,coalesce(question_count,0)
                          FROM resources
                          WHERE lower(ext)='.pdf' AND stage IN ('初中','小学')
                          ORDER BY id""").fetchall()
    if '--limit' in sys.argv:
        rows = rows[:int(sys.argv[sys.argv.index('--limit') + 1])]
    print('待扫描 PDF 卷', len(rows), flush=True)
    out = []
    for i, (rid, name, path, stage, grade, subject, qc) in enumerate(rows, 1):
        ratio = None
        nchar = 0
        try:
            d = fitz.open(path)
            t = ''.join(pg.get_text() for pg in d[:MAXPAGE])
            d.close()
            nchar = len(t)
            ratio = len(PUA.findall(t)) / nchar if nchar else 0.0
        except Exception:
            ratio = None
        bn, bt = broken_ratio(cur, rid)
        br = (bn / bt) if bt else 0
        out.append([rid, name, stage, grade, subject, qc,
                    '' if ratio is None else round(ratio * 100, 3), nchar,
                    bn, bt, round(br * 100, 1)])
        if i % 500 == 0:
            print('  %d/%d' % (i, len(rows)), flush=True)
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['卷id', '卷名', '学段', '年级', '学科', '题数', 'PUA占比%', '字符数',
                    '断裂题数', '选择题数', '断裂率%'])
        w.writerows(out)
    # 汇总
    ok = [x for x in out if x[6] != '']
    hi = [x for x in ok if x[6] and x[6] > 1.0]
    bad = [x for x in hi if x[9] >= 30 and x[10] >= 30]
    print('扫描完成 %d 卷，有文字 %d，PUA>1%% 的 %d 卷，其中题干断裂率高 %d 卷' % (len(out), len(ok), len(hi), len(bad)))
    print('->', OUT)


if __name__ == '__main__':
    main()
