"""扫描 PDF 卷的公式层是否可提取（PUA 私有区 + U+FFFD 替换符双指标，多进程）。

为什么要两条指标：不同 PDF 生成器把公式字符映射到不同地方——
Symbol 字体失败落到私有区（0xE000–0xF8FF），另一批直接写 U+FFFD(�)。
卷 737721 的 PUA 是 0.00%，FFFD 很高；卷 737820 相反。只扫一条必然漏。

用法：python tools/scan_formula.py [--workers 8] [--limit N]
输出：data/export/PDF公式层扫描_20261205.csv
"""
import os
import re
import sys
import csv
import sqlite3
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed

warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa

DB = config.DB_PATH
OUT = os.path.join(config.DATA_DIR, 'export', 'PDF公式层扫描_20261205.csv')
PUA = re.compile(r'[\ue000-\uf8ff]')
FFFD = '\ufffd'
MAXPAGE = 12


def scan_one(item):
    rid, path = item
    try:
        import fitz
        d = fitz.open(path)
        t = ''.join(pg.get_text() for pg in d[:MAXPAGE])
        d.close()
    except Exception as e:
        return rid, None, None, 0, str(e)[:60]
    n = len(t)
    if not n:
        return rid, 0.0, 0.0, 0, 'no-text'
    return rid, len(PUA.findall(t)) / n * 100, t.count(FFFD) / n * 100, n, ''


def main():
    workers = 8
    if '--workers' in sys.argv:
        workers = int(sys.argv[sys.argv.index('--workers') + 1])
    conn = sqlite3.connect(DB, timeout=180)
    conn.text_factory = str
    cur = conn.cursor()
    rows = cur.execute("""SELECT id,path,name,stage,grade,subject,coalesce(question_count,0)
                          FROM resources WHERE lower(ext)='.pdf' AND stage IN ('初中','小学')
                          ORDER BY id""").fetchall()
    if '--limit' in sys.argv:
        rows = rows[:int(sys.argv[sys.argv.index('--limit') + 1])]
    meta = {r[0]: r for r in rows}
    print('待扫描 PDF 卷', len(rows), '进程', workers, flush=True)
    res = {}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(scan_one, (r[0], r[1])): r[0] for r in rows}
        done = 0
        for f in as_completed(futs):
            rid, pua, fffd, n, err = f.result()
            res[rid] = (pua, fffd, n, err)
            done += 1
            if done % 1000 == 0:
                print('  %d/%d' % (done, len(rows)), flush=True)
    out = []
    for rid, name, stage, grade, subject, qc in [(r[0], r[2], r[3], r[4], r[5], r[6]) for r in rows]:
        pua, fffd, n, err = res.get(rid, (None, None, 0, 'miss'))
        out.append([rid, name, stage, grade, subject, qc,
                    '' if pua is None else round(pua, 3),
                    '' if fffd is None else round(fffd, 3), n, err])
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['卷id', '卷名', '学段', '年级', '学科', '题数', 'PUA占比%', 'FFFD占比%', '字符数', '备注'])
        w.writerows(out)
    bad_pua = [x for x in out if x[6] != '' and x[6] > 1]
    bad_fffd = [x for x in out if x[7] != '' and x[7] > 0.5]
    both = set(x[0] for x in bad_pua) | set(x[0] for x in bad_fffd)
    print('完成 %d 卷：PUA>1%% %d 卷，FFFD>0.5%% %d 卷，并集 %d 卷' % (len(out), len(bad_pua), len(bad_fffd), len(both)))
    print('->', OUT)


if __name__ == '__main__':
    main()
