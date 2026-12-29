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
parts = split_and(pick_rules.cond('q', 'r.subject'))
B13, B20 = parts[13], parts[20]
print("分支13:", B13[:260])
print("分支20:", B20[:200])

GUARD = """COALESCE(trim(r.subject),'')<>'' AND COALESCE(trim(r.dup_of),'')='' AND COALESCE(r.internal_only,0)=0
   AND COALESCE(q.opts_bad,0)=0 AND COALESCE(q.cond_bad,0)=0 AND COALESCE(q.txt_bad,0)=0
   AND length(trim(q.stem))>=8 AND instr(q.stem, char(65533))=0"""

print("\n=== 踩分支13 的题，按「题干是否含半角括号」分")
for label, cond in (("含半角 (", "instr(q.stem,'(')>0"), ("不含半角 (", "instr(q.stem,'(')=0")):
    rows = c.execute(f"""SELECT r.subject, COUNT(*) n FROM questions q JOIN resources r ON r.id=q.resource_id
                         WHERE ({B13})=0 AND {GUARD} AND {cond} GROUP BY 1 ORDER BY 2 DESC""").fetchall()
    print(f"  [{label}] 合计 {sum(x['n'] for x in rows)}：", {x['subject']: x['n'] for x in rows})

print("\n=== 踩分支20（图>6）的题")
rows = c.execute(f"""SELECT r.subject, q.qtype, COUNT(*) n FROM questions q JOIN resources r ON r.id=q.resource_id
                     WHERE ({B20})=0 AND ({B13})<>0 AND {GUARD} GROUP BY 1,2 ORDER BY 3 DESC""").fetchall()
print("  合计", sum(x['n'] for x in rows), {f"{x['subject']}/{x['qtype']}": x['n'] for x in rows[:8]})

print("\n=== 738609 那 19 条的共同点核对：含半角括号的占多少")
rows = c.execute(f"""SELECT COUNT(*) n, SUM(instr(q.stem,'(')>0) with_paren FROM questions q
                     WHERE q.resource_id=738609 AND q.pickable=0""").fetchone()
print("   该卷不可抽", rows['n'], "其中含半角括号", rows['with_paren'])

print("\n=== 抽样：踩分支13 且含半角括号的化学 solve（12 条）")
for r in c.execute(f"""SELECT q.id, length(q.stem) L, substr(q.stem,1,80) s FROM questions q JOIN resources r ON r.id=q.resource_id
                       WHERE ({B13})=0 AND {GUARD} AND r.subject='化学' AND q.qtype='solve' AND instr(q.stem,'(')>0
                       LIMIT 12"""):
    print(f"   #{r['id']} {r['L']}字 | {r['s']}".replace(chr(10),' '))
