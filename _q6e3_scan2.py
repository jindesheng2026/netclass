# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    print("=== F answer 含 ## 抽样 12 ===")
    for r in c.execute("select id,answer from questions where pickable=1 and answer like '%##%' limit 12").fetchall():
        t = tuple(r)
        print("  #%s %r" % (t[0], t[1][:70]))
    print()
    pat = re.compile(r'([^#\n]{1,40})##([^#\n]{1,40})')
    same = other = 0
    for r in c.execute("select answer from questions where pickable=1 and answer like '%##%'").fetchall():
        a = tuple(r)[0]
        m = re.search(r'(.*)##(.*)', a, re.S)
        if not m: continue
        l = re.sub(r'\s+', '', m.group(1)); rr = re.sub(r'\s+', '', m.group(2))
        if l == rr or l == rr[::-1]:
            same += 1
        else:
            other += 1
    print("=== 两侧内容：相同/逆序 %d，不同 %d ===" % (same, other))
    print()
    print("=== E 只有 ? 的抽样 12 ===")
    for r in c.execute("select id,stem from questions where pickable=1 and stem like '%?，%' limit 12").fetchall():
        t = tuple(r)
        print("  #%s %r" % (t[0], t[1][:80]))
    print()
    print("=== D 选项含解析标记 12 ===")
    for r in c.execute("""select id,substr(options,1,110) from questions where pickable=1 and options like '%【IMG:%' and (options like '%【答案】%' or options like '%【分析】%' or options like '%故选%') limit 12""").fetchall():
        t = tuple(r)
        print("  #%s %r" % (t[0], t[1]))
