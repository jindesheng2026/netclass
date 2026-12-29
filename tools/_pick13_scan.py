# -*- coding: utf-8 -*-
"""分支13（长段落无提问词）与分支20（图>6）的误杀面统计"""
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

def q(sql):
    return c.execute(sql).fetchall()

print("=== 仅因分支13 被挡的题（其它条件全过）")
sql = f"""SELECT r.subject, q.qtype, COUNT(*) n
          FROM questions q JOIN resources r ON r.id=q.resource_id
          WHERE ({B13})=0 AND ({B20})<>0
            AND COALESCE(trim(r.subject),'')<>'' AND COALESCE(trim(r.dup_of),'')='' AND COALESCE(r.internal_only,0)=0
            AND COALESCE(q.opts_bad,0)=0 AND COALESCE(q.cond_bad,0)=0 AND COALESCE(q.txt_bad,0)=0
            AND length(trim(q.stem))>=8 AND instr(q.stem, char(65533))=0
          GROUP BY 1,2 ORDER BY 3 DESC"""
rows = q(sql)
tot = 0
for r in rows:
    print(f"   {r['subject']:<5} {r['qtype']:<6} {r['n']:>6}")
    tot += r['n']
print("   合计:", tot)

print("\n=== 仅因分支20（一题>6 张碎片图）被挡")
sql2 = f"""SELECT r.subject, q.qtype, COUNT(*) n
          FROM questions q JOIN resources r ON r.id=q.resource_id
          WHERE ({B20})=0 AND ({B13})<>0
            AND COALESCE(trim(r.subject),'')<>'' AND COALESCE(trim(r.dup_of),'')='' AND COALESCE(r.internal_only,0)=0
            AND COALESCE(q.opts_bad,0)=0 AND COALESCE(q.cond_bad,0)=0 COALESCE(q.txt_bad,0)=0
            AND length(trim(q.stem))>=8 AND instr(q.stem, char(65533))=0
          GROUP BY 1,2 ORDER BY 3 DESC"""
try:
    rows2 = q(sql2); tot2 = 0
    for r in rows2:
        print(f"   {r['subject']:<5} {r['qtype']:<6} {r['n']:>6}"); tot2 += r['n']
    print("   合计:", tot2)
except Exception as e:
    print("   查询失败:", e)

print("\n=== 分支13 误杀样本（化学 solve，10 条）")
for r in q(f"""SELECT q.id, length(q.stem) L, substr(q.stem,1,90) s, substr(COALESCE(q.answer,''),1,40) a
               FROM questions q JOIN resources r ON r.id=q.resource_id
               WHERE ({B13})=0 AND r.subject='化学' AND q.qtype='solve'
                 AND COALESCE(trim(r.dup_of),'')='' AND COALESCE(r.internal_only,0)=0
                 AND COALESCE(q.opts_bad,0)=0 AND COALESCE(q.cond_bad,0)=0 COALESCE(q.txt_bad,0)=0
                 AND length(trim(q.stem))>=8 AND instr(q.stem, char(65533))=0
               LIMIT 10"""):
    print(f"   #{r['id']} {r['L']}字 ans={r['a'][:20]!r}")
    print("      ", r['s'].replace(chr(10),' '))
