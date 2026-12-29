# -*- coding: utf-8 -*-
"""题干尾行残留栏目名/答案标题（「能力提升练」「拓展培优练」「页」「XX答案」）清理。
用法: python _stem_tail_title.py [--apply]
"""
import argparse, collections, csv, os, re, sqlite3, sys

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\题干尾行栏目名清理台账_20261212.csv'
WORDS = set(u'''能力提升练 体验中招 拓展培优练 巩固练习 基础巩固 课时作业 课后作业 同步练习
能力提升 拓展提升 培优练习 中考链接 素养提升 核心素养 参考答案 解析 答案 页 复习巩固
综合提升 拓展延伸 直击中考 链接中考 真题演练 随堂练习 课后练习 当堂检测'''.split())


def flat(s):
    return re.sub(u'[\\s\\u3000]', '', s or '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    todo = []
    stat = collections.Counter()
    for r in c.execute("SELECT id,resource_id,stem FROM questions WHERE pickable=1"):
        s = (r['stem'] or '').rstrip()
        if len(flat(s)) < 40:
            continue
        lines = s.split('\n')
        last = lines[-1].strip()
        fl = flat(last)
        if not fl or len(fl) > 16:
            continue
        hit = fl in WORDS or (fl.endswith(u'答案') and len(fl) <= 16)
        if not hit:
            continue
        head = '\n'.join(lines[:-1]).rstrip()
        if len(flat(head)) < 12:
            continue
        todo.append((r['id'], r['resource_id'], s, head, last))
        stat[fl] += 1
    print('可清理 %d 条' % len(todo), stat.most_common(10))
    for t in todo[:6]:
        print('  q%d 删尾行=%r | 截后尾 ...%r' % (t[0], t[4], t[3][-60:]))
    if a.apply and todo:
        c.execute("CREATE TABLE IF NOT EXISTS _stem_tail_bak(id INTEGER PRIMARY KEY,stem TEXT,at TEXT)")
        c.executemany("INSERT OR REPLACE INTO _stem_tail_bak VALUES(?,?,datetime('now'))",
                      [[t[0], t[2]] for t in todo])
        for qid, rid, old, head, last in todo:
            c.execute("UPDATE questions SET stem=? WHERE id=?", (head, qid))
        c.commit()
        with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['题ID', '卷ID', '删除的尾行', '清理后题干尾部'])
            for t in todo:
                w.writerow([t[0], t[1], t[4], t[3][-120:]])
        print('已清理 %d 条 -> %s' % (len(todo), OUT))


main()
