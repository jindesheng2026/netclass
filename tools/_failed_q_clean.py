# -*- coding: utf-8 -*-
"""failed 卷旧题收口：删垃圾、留真题、按题重判卷状态
   --dry 只统计；--write 执行（先备份）
"""
import sqlite3, sys, re, json, time, collections
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"
WRITE = '--write' in sys.argv
c = sqlite3.connect(DB, timeout=60)
c.row_factory = sqlite3.Row

def kind(r):
    s = (r['stem'] or '')
    if '\ufffd' in s or '(cid:' in s or len(re.findall(r'[^\u4e00-\u9fa5A-Za-z0-9\s，。、；：？！（）【】=+\-×÷<>≤≥△∠⊥∥°]', s)) > len(s) * 0.3:
        return '乱码'
    if r['L'] < 20:
        return '残句'
    if re.match(r'^\s*(注意|解[:：]|答[:：]|分析|【解析】|【答案】|故答案为|综上所述|考点)', s):
        return '解析残片'
    if r['L'] > 2500 and not re.search(r'求|计算|证明|判断|化简|？|\?', s):
        return '长讲义段'
    return '像真题'

rows = c.execute("""SELECT q.id qid, q.resource_id rid, q.seq, q.qtype, q.has_answer, q.pickable,
       q.answer, q.analysis, q.stem, length(q.stem) L, r.name, r.subject, r.question_count, r.answer_count
     FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='failed'""").fetchall()
kill = [r['qid'] for r in rows if kind(r) != '像真题']
keep_by_rid = collections.defaultdict(list)
for r in rows:
    if kind(r) == '像真题':
        keep_by_rid[r['rid']].append(r)

print("旧题 %d 道 / %d 卷；判为垃圾 %d 道，保留 %d 道" % (len(rows), len({r['rid'] for r in rows}), len(kill), len(rows) - len(kill)))

# 卷级重判
plan = []
for rid in {r['rid'] for r in rows}:
    keep = keep_by_rid.get(rid, [])
    if not keep:
        plan.append((rid, 0, 0, 'failed'))
        continue
    has = sum(1 for k in keep if k['has_answer'])
    plan.append((rid, len(keep), has, 'parsed' if has else 'noanswer'))
cnt = collections.Counter(p[3] for p in plan)
print("卷级重判:", dict(cnt))
print("  样例:")
for p in plan[:6]:
    print("   卷%d 留%d题 %d答案 -> %s" % p)

if not WRITE:
    print("\n（dry，不写库）")
    sys.exit()

bak = [dict(r) for r in c.execute("""SELECT q.* FROM resources r JOIN questions q ON q.resource_id=r.id
   WHERE r.parse_status='failed' AND q.id IN (%s)""" % ",".join("?" * len(kill)), kill)]
p = r"E:\jin\netclass\data\backup\failed残题清理_%s.json" % time.strftime("%Y%m%d_%H%M%S")
json.dump({"killed": bak}, open(p, "w", encoding="utf-8"), ensure_ascii=False)
print("备份", p, len(bak), "条")

if kill:
    c.execute("DELETE FROM question_fp WHERE qid IN (%s)" % ",".join("?" * len(kill)), kill)
    c.execute("DELETE FROM questions WHERE id IN (%s)" % ",".join("?" * len(kill)), kill)
for rid, qn, an, st in plan:
    c.execute("UPDATE resources SET question_count=?, answer_count=?, parse_status=? WHERE id=?", (qn, an, st, rid))
c.commit()
print("写完。questions 总数:", c.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("状态分布:", c.execute("SELECT parse_status,COUNT(*) FROM resources GROUP BY 1").fetchall())
