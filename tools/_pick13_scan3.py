# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules

def split_and(s):
    out, depth, cur, i = [], 0, [], 0
    while i < len(s):
        if s[i] == '(': depth += 1
        elif s[i] == ')': depth -= 1
        if depth == 0 and s[i:i+5] == ' AND ':
            out.append(''.join(cur)); cur = []; i += 5; continue
        cur.append(s[i]); i += 1
    out.append(''.join(cur)); return out

c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
B13 = split_and(pick_rules.cond('q', 'r.subject'))[13]
GUARD = """COALESCE(trim(r.subject),'')<>'' AND COALESCE(trim(r.dup_of),'')='' AND COALESCE(r.internal_only,0)=0
   AND COALESCE(q.opts_bad,0)=0 AND COALESCE(q.cond_bad,0)=0 AND COALESCE(q.txt_bad,0)=0
   AND length(trim(q.stem))>=8 AND instr(q.stem, char(65533))=0"""

def cnt(extra):
    return c.execute(f"""SELECT r.subject, COUNT(*) n FROM questions q JOIN resources r ON r.id=q.resource_id
                         WHERE ({B13})=0 AND {GUARD} AND {extra} GROUP BY 1 ORDER BY 2 DESC""").fetchall()

for label, cond in (("含填空线 ___", "instr(q.stem,'___')>0"),
                    ("含「下列说法/下列/正确/错误」", "(q.stem LIKE '%下列%' OR q.stem LIKE '%正确%' OR q.stem LIKE '%错误%')"),
                    ("含填空线 或 下列/正确/错误", "(instr(q.stem,'___')>0 OR q.stem LIKE '%下列%' OR q.stem LIKE '%正确%' OR q.stem LIKE '%错误%')")):
    rows = cnt(cond)
    print(f"[{label}] 合计 {sum(x['n'] for x in rows)} |", {x['subject']: x['n'] for x in rows})

print("\n=== 「含填空线 ___」抽样 12 条")
for r in c.execute(f"""SELECT q.id, r.subject, q.qtype, length(q.stem) L, substr(q.stem,1,80) s
                       FROM questions q JOIN resources r ON r.id=q.resource_id
                       WHERE ({B13})=0 AND {GUARD} AND instr(q.stem,'___')>0
                       LIMIT 12"""):
    print(f"   #{r['id']} {r['subject']}/{r['qtype']} {r['L']}字 | {r['s']}".replace(chr(10),' '))

print("\n=== 「含填空线 ___」但抽出来像讲义的（含 知识/归纳/梳理/总结/口诀），应继续挡")
n = c.execute(f"""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
                  WHERE ({B13})=0 AND {GUARD} AND instr(q.stem,'___')>0
                  AND (q.stem LIKE '%知识%' OR q.stem LIKE '%归纳%' OR q.stem LIKE '%梳理%' OR q.stem LIKE '%口诀%' OR q.stem LIKE '%总结%')""").fetchone()[0]
print("   ", n)
