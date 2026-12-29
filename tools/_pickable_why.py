# -*- coding: utf-8 -*-
"""诊断：某卷 pickable=0 的题，具体踩了 pick_rules 哪一条"""
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
from collections import Counter

RID = int(sys.argv[1]) if len(sys.argv) > 1 else 738609

def split_and(s):
    out, depth, cur = [], 0, []
    i = 0
    while i < len(s):
        if s[i] == '(':
            depth += 1
        elif s[i] == ')':
            depth -= 1
        if depth == 0 and s[i:i+5] == ' AND ':
            out.append(''.join(cur)); cur = []; i += 5; continue
        cur.append(s[i]); i += 1
    out.append(''.join(cur))
    return out

c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
expr = pick_rules.cond('q', 'r.subject')
parts = split_and(expr)
print("条件条数:", len(parts))

rows = c.execute("""SELECT q.id, q.qtype, q.sub, length(q.stem) L, substr(q.stem,1,50) s
                    FROM questions q JOIN resources r ON r.id=q.resource_id
                    WHERE q.resource_id=? AND q.pickable=0""", (RID,)).fetchall()
print("pickable=0 的题:", len(rows))
hit = Counter()
detail = {}
for row in rows:
    fails = []
    for k, p in enumerate(parts):
        try:
            ok = c.execute(f"SELECT ({p}) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=?", (row['id'],)).fetchone()[0]
        except Exception as e:
            ok = 1
        if not ok:
            fails.append(k)
    for k in fails:
        hit[k] += 1
    detail[row['id']] = (row, fails)

print("\n命中的条件（按出现次数）:")
for k, n in hit.most_common():
    p = parts[k].strip()
    print(f"  [{n:>2} 条] 分支{k}: {p[:160]}")
print("\n逐题:")
for qid, (row, fails) in list(detail.items())[:20]:
    print(f"  #{qid} {row['qtype']} {row['sub'] or '-'} {row['L']}字 分支{fails} | {row['s']}")
