# -*- coding: utf-8 -*-
"""探测：从 resources.name/path 提取册次（上/下）与章号，统计覆盖率。

  python tools/probe_term_chapter.py
"""
import os, re, sys, sqlite3, collections

DB = r"E:\jin\netclass\data\app.db"

TERM_UP = re.compile(r"上册|上学期|（上）|\(上\)|[七八九]上(?!册?[下])|第[一二]学期")
TERM_DOWN = re.compile(r"下册|下学期|（下）|\(下\)|[七八九]下|第[二二]学期")
CH_ZHANG = re.compile(r"第\s*(\d{1,2})\s*章")
CH_DOT = re.compile(r"(?:^|[\s（(【\[])(\d{1,2})\.(\d{1,2})(?!\d)")
CH_UNIT = re.compile(r"第\s*(\d{1,2})\s*单元")


def term_of(s):
    if TERM_UP.search(s):
        return "上"
    if TERM_DOWN.search(s):
        return "下"
    return ""


def chapter_of(s):
    m = CH_ZHANG.search(s)
    if m:
        return int(m.group(1))
    m = CH_UNIT.search(s)
    if m:
        return int(m.group(1))
    m = CH_DOT.search(s)
    if m:
        return int(m.group(1))
    return 0


def main():
    c = sqlite3.connect(DB, timeout=20)
    rows = c.execute("select id,grade,subject,name,path from resources").fetchall()
    st = collections.Counter()
    per = collections.Counter()
    for rid, g, subj, name, path in rows:
        s = (name or "") + " " + (path or "")
        t = term_of(s)
        ch = chapter_of(s)
        st["term:" + (t or "空")] += 1
        st["ch:" + ("有" if ch else "空")] += 1
        st["both:" + ("齐" if (t and ch) else "缺")] += 1
        if subj == "数学":
            per["数学 term:" + (t or "空")] += 1
            per["数学 ch:" + ("有" if ch else "空")] += 1
    print("=== 全库 %d 条 ===" % len(rows))
    for k in sorted(st):
        print("  %-12s %d (%.1f%%)" % (k, st[k], st[k] * 100.0 / len(rows)))
    print("=== 数学 ===")
    n = sum(1 for r in rows if r[2] == "数学")
    for k in sorted(per):
        print("  %-16s %d (%.1f%%)" % (k, per[k], per[k] * 100.0 / max(1, n)))
    print("=== 章号分布（数学，前 30）===")
    cc = collections.Counter()
    for rid, g, subj, name, path in rows:
        if subj == "数学":
            ch = chapter_of((name or "") + " " + (path or ""))
            if ch:
                cc[ch] += 1
    print("  ", sorted(cc.items())[:30])
    c.close()


if __name__ == "__main__":
    main()
