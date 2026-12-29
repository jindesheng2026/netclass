"""题型误判修复：选择题的 A/B/C/D 选项被并进了题干、qtype 却记成 fill/solve。

起因：1785919 题干尾部黏着「A.1个 B.2个 C.3个 D.4个」，options 为空，题型是填空——
学生看到的是填空框 + 一串选项文字，等于没法选。

判据（全部满足）：
- qtype 不是 choice，options 为空
- 题干尾部能匹配 A．… B．… C．… D．… 四项（D 项到结尾）
- 四项非空、互不相同、每项 ≤60 字
处理：剥离选项段 → 写 options、qtype='choice'，prompt 保留原设问。

用法：python tools/fix_qtype_opt.py [--run]
明细：data/export/题型误判修复_明细_20261205.csv
"""
import os
import re
import sys
import csv
import json
import sqlite3

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa

DB = config.DB_PATH
OUT = os.path.join(config.DATA_DIR, 'export', '题型误判修复_明细_20261205.csv')
PAT = re.compile(r'A\s*[．.、]\s*(.+?)\s*B\s*[．.、]\s*(.+?)\s*C\s*[．.、]\s*(.+?)\s*D\s*[．.、]\s*(.+?)\s*$', re.S)


def main():
    run = '--run' in sys.argv
    conn = sqlite3.connect(DB, timeout=180)
    conn.text_factory = str
    cur = conn.cursor()
    rows = cur.execute("""SELECT q.id,q.qtype,q.stem,q.answer FROM questions q
                          WHERE q.pickable=1 AND q.qtype<>'choice'
                            AND COALESCE(q.options,'') IN ('','[]')
                            AND q.stem LIKE '%A%' AND q.stem LIKE '%D%'""").fetchall()
    changes = []
    for qid, qtype, stem, ans in rows:
        s = stem or ''
        m = PAT.search(s)
        if not m:
            continue
        parts = [re.sub(r'\s+', ' ', x).strip() for x in m.groups()]
        if any(not x or len(x) > 60 for x in parts):
            continue
        if len(set(parts)) < 4:
            continue
        head = s[:m.start()].rstrip(' 　\n')
        if len(head) < 8 or not re.search(r'[（）()_]|\?|？', head):
            continue
        changes.append((qid, qtype, head, json.dumps(parts, ensure_ascii=False), ans or ''))
    print('待修复 %d 题（原题型 %s）' % (len(changes),
          dict(__import__('collections').Counter(c[1] for c in changes))))
    for c in changes[:5]:
        print('  #%s %s -> choice %s' % (c[0], c[1], c[3][:70]))
    if not run:
        print('干跑结束，加 --run 写库')
        return
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['题id', '原题型', '新题干', '新选项', '答案'])
        w.writerows(changes)
    for qid, qtype, head, opts, ans in changes:
        cur.execute("UPDATE questions SET qtype='choice', stem=?, options=? WHERE id=?", (head, opts, qid))
    conn.commit()
    print('已写库 -> %s' % OUT)


if __name__ == '__main__':
    main()
