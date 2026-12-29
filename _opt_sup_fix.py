# -*- coding: utf-8 -*-
u"""修「选项编号后接上标数字」误伤：（A）4个 （B）³个 → （B）3个。

成因：doc/docx 里选项值的小字号数字被上下标判据当成上标（vertAlign 残留 /
字号比误判）。选项编号后面不可能出现上标，这条形态可以无条件还原。

用法：python _opt_sup_fix.py [--apply]
"""
import argparse
import re
import sqlite3
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
DB = r"E:\jin\netclass\data\app.db"
BACK = {ord('⁰'): '0', ord('¹'): '1', ord('²'): '2', ord('³'): '3', ord('⁴'): '4',
        ord('⁵'): '5', ord('⁶'): '6', ord('⁷'): '7', ord('⁸'): '8', ord('⁹'): '9',
        ord('₀'): '0', ord('₁'): '1', ord('₂'): '2', ord('₃'): '3'}

# （A）/（B）等选项编号后紧跟 1~2 个上标数字
RE = re.compile(u'([（(][A-D][）)])([⁰¹²³⁴⁵⁶⁷⁸⁹]{1,2})')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    rows = c.execute("SELECT id,resource_id,stem FROM questions WHERE pickable=1").fetchall()
    bak = []
    for r in rows:
        s = r['stem'] or ''
        if not RE.search(s):
            continue
        new = RE.sub(lambda m: m.group(1) + m.group(2).translate(BACK), s)
        if new != s:
            bak.append((r['id'], r['resource_id'], s, new))
    print(u"命中 %d 题" % len(bak))
    for q, rid, o, n in bak[:6]:
        print(u"  q%s: %s" % (q, re.search(u"（[A-D]）.{0,6}", n).group(0) if re.search(u"（[A-D]）", n) else n[:24]))
    if not a.apply:
        print(u"（dry run）")
        return
    at = time.strftime('%Y-%m-%d %H:%M:%S')
    c.execute("CREATE TABLE IF NOT EXISTS _opt_sup_bak(qid INTEGER PRIMARY KEY, rid INTEGER,"
              " old_stem TEXT, new_stem TEXT, at TEXT)")
    c.executemany("INSERT OR REPLACE INTO _opt_sup_bak VALUES(?,?,?,?,?)",
                  [(q, rid, o, n, at) for q, rid, o, n in bak])
    c.executemany("UPDATE questions SET stem=? WHERE id=?", [(n, q) for q, _, _, n in bak])
    c.commit()
    print(u"已写库 %d 题" % len(bak))


if __name__ == '__main__':
    main()
