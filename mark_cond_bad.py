"""标记「缺已知条件」的题：题干里公式/字母/数值丢了，或者「如图」却没有图

两类：
  A. 文字缺条件：抽取时公式变空白，题干读不通（例「如图， 中， ，D为 的中点」）
  B. 图缺：题里说「如图」，但既没有内嵌图片标记、图片字段也是空的

标记后一律排除出自动组卷/专项训练/在线考试（app.JUNK_WHERE）。

用法：
  python mark_cond_bad.py dry          只看命中量和样例
  python mark_cond_bad.py run          写库 + 导出 CSV
  python mark_cond_bad.py list         只导出 CSV
"""
import csv
import os
import re
import sys

import db

STRONG = [
    (r'在\s{1,4}中[，。,．]', '“在 中”缺图形名'),
    (r'如图[，,]\s{1,4}中[，。,．]', '“如图， 中”缺图形名'),
    (r'连接\s{1,4}[，。]', '“连接”后缺对象'),
    (r'(?:且|若|又)\s{1,4}[，。]', '条件从句缺内容'),
    (r'为\s{1,4}的\s*(?:中点|交点|垂足)', '“为 的中点”缺字母'),
    (r'(?:点|边|线段|直线|角)\s{1,4}(?:为|在|上|是)\s', '字母被吃掉'),
]
COMPILED = [(re.compile(p), why) for p, why in STRONG]
SURE = ('“在 中”缺图形名', '“如图， 中”缺图形名')
SCIENCE = ('数学', '物理', '化学')

# 「如图」但没有图：JUNK_WHERE 里已经在拦，这里只是把它们列进同一份清单
NO_IMG_SQL = ("SELECT q.id FROM questions q JOIN resources r ON r.id=q.resource_id "
              "WHERE q.stem LIKE '%如图%' AND q.stem NOT LIKE '%【IMG:%' "
              "AND (q.images IS NULL OR q.images='' OR q.images='[]') "
              "AND r.subject IN ('数学','物理','化学')")


def why_bad(stem, subject=''):
    s = stem or ''
    if len(s) < 12:
        return ''
    # 只处理理科：语文/英语/生物的“横线填空”属于正常题型，不能算缺条件
    if subject not in SCIENCE:
        return ''
    hits = []
    for pat, why in COMPILED:
        if pat.search(s):
            hits.append(why)
    hits = list(dict.fromkeys(hits))
    if not hits:
        return ''
    if any(h in SURE for h in hits):
        return '；'.join(hits)
    if '如图' in s or '△' in s or '函数' in s or '运动' in s:
        if len(hits) >= 2:
            return '；'.join(hits)
    return ''


def ensure_col():
    cols = [c['name'] for c in db.qall('PRAGMA table_info(questions)')]
    if 'cond_bad' not in cols:
        db.execute('ALTER TABLE questions ADD COLUMN cond_bad INTEGER DEFAULT 0')
        print('已加字段 cond_bad')
    if 'cond_reason' not in cols:
        db.execute('ALTER TABLE questions ADD COLUMN cond_reason TEXT')
        print('已加字段 cond_reason')


def main(mode='dry', limit=0):
    ensure_col()
    if mode == 'list':
        write_csv()
        return
    rows = db.qall("SELECT q.id,q.seq,q.qtype,q.stem,r.subject,r.name "
                   "FROM questions q JOIN resources r ON r.id=q.resource_id "
                   "WHERE r.subject IN ('数学','物理','化学') AND q.qtype IN ('solve','fill','choice','multi')")
    if limit:
        rows = rows[:limit]
    bad = []
    for r in rows:
        why = why_bad(r['stem'], r['subject'])
        if why:
            bad.append((r, why))
    print('文字缺条件 %d 题（理科检查 %d 题）' % (len(bad), len(rows)))
    for r, why in bad[:10]:
        print('  [%s] %s | %s' % (why[:16], (r['stem'] or '')[:50].replace('\n', ' '), (r['name'] or '')[:22]))
    noimg = db.qall(NO_IMG_SQL)
    print('如图但缺图 %d 题' % len(noimg))
    if mode == 'dry':
        return

    # 只清掉本脚本自己判的那两类，别的脚本打的标记（如「综合题被压成选择题」）不许冲掉
    db.execute("UPDATE questions SET cond_bad=0, cond_reason=NULL "
               "WHERE COALESCE(cond_bad,0)=1 AND (cond_reason IS NULL "
               "OR cond_reason LIKE '%缺图形名%' OR cond_reason LIKE '%缺对象%' "
               "OR cond_reason LIKE '%条件从句%' OR cond_reason LIKE '%缺字母%' "
               "OR cond_reason LIKE '%字母被吃掉%' OR cond_reason LIKE '%如图但缺图%')")
    for why in set(w for _, w in bad):
        ids = [r['id'] for r, w in bad if w == why]
        for i in range(0, len(ids), 400):
            chunk = ids[i:i + 400]
            db.execute('UPDATE questions SET cond_bad=1, cond_reason=? WHERE id IN (%s)'
                       % ','.join('?' * len(chunk)), tuple([why] + chunk))
    ids = [r['id'] for r in noimg]
    for i in range(0, len(ids), 400):
        chunk = ids[i:i + 400]
        db.execute("UPDATE questions SET cond_bad=1, cond_reason='如图但缺图（图片没抽出来）' "
                   "WHERE id IN (%s)" % ','.join('?' * len(chunk)), tuple(chunk))
    total = db.q1('SELECT COUNT(*) c FROM questions WHERE COALESCE(cond_bad,0)=1')['c']
    print('已标记 %d 题（文字缺条件 %d + 缺图 %d）' % (total, len(bad), len(noimg)))
    write_csv()


def write_csv():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', '缺已知条件清单.csv')
    rows = db.qall("SELECT q.id,q.resource_id,q.seq,q.qtype,q.cond_reason,q.stem,q.answer,r.name,r.path "
                   "FROM questions q LEFT JOIN resources r ON q.resource_id=r.id "
                   "WHERE COALESCE(q.cond_bad,0)=1 ORDER BY r.name,q.seq")
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['题目ID', '资源ID', '题号', '题型', '缺什么', '题干', '答案', '文件', '路径'])
        for r in rows:
            w.writerow([r['id'], r['resource_id'], r['seq'], r['qtype'], r['cond_reason'] or '',
                        (r['stem'] or '').replace('\n', ' '), (r['answer'] or '').replace('\n', ' '),
                        r['name'], r['path']])
    print('清单已导出：%s（%d 行）' % (out, len(rows)))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'dry',
         int(sys.argv[2]) if len(sys.argv) > 2 else 0)
