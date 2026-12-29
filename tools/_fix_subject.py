# -*- coding: utf-8 -*-
"""D190 按跨科错配确认清单改 subject（8 条）+ 两条待定资源处理
先整库快照，再改；每步打印核对结果。
"""
import sys, os, sqlite3, datetime
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"
BK = r"E:\jin\netclass\data\backup\_app_before_subjectfix_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + ".db"

src = sqlite3.connect(DB)
os.makedirs(os.path.dirname(BK), exist_ok=True)
dst = sqlite3.connect(BK)
src.backup(dst); dst.close()
print("快照:", BK, round(os.path.getsize(BK)/1048576, 1), "MB")

c = src; c.row_factory = sqlite3.Row
FIX = {16724: ('数学','物理'), 11671: ('数学','物理'), 11722: ('数学','物理'),
       29389: ('生物','物理'), 1732: ('物理','化学'), 1734: ('物理','化学'),
       45598: ('数学','英语'), 45685: ('语文','数学')}
before = {}
for rid, (old, new) in FIX.items():
    r = c.execute("SELECT id,name,subject FROM resources WHERE id=?", (rid,)).fetchone()
    if not r:
        print("跳过（不存在）", rid); continue
    if (r["subject"] or '') != old:
        print("注意：%s 当前 subject=%s，与清单 %s 不符，仍按清单改成 %s" % (rid, r["subject"], old, new))
    before[rid] = r["subject"]
    c.execute("UPDATE resources SET subject=? WHERE id=?", (new, rid))
    print("改", rid, old, "→", new, "|", (r["name"] or "")[:44])

# 理综合卷 20058：标「综合」并出池
c.execute("UPDATE resources SET subject='综合' WHERE id=20058")
print("改 20058 生物 → 综合（理综合卷）")

# 卷级出池（不进组卷，题留库）
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
for rid, reason, note in ((20058, 'qc:mixedpaper', '理综合卷（物化生混排），单科卷型不适用，2026-12-06 人工出池'),
                          (730518, 'qc:notpaper', '非试卷：初二寒假学习规划表（语文学习计划条目被解析成题），2026-12-06 人工出池')):
    old = c.execute("SELECT rid,active FROM pool_block WHERE rid=?", (rid,)).fetchone()
    if old:
        c.execute("UPDATE pool_block SET active=1, reason=?, note=?, added=? WHERE rid=?", (reason, note, now, rid))
        print("出池(已存在，置 active=1)", rid)
    else:
        c.execute("INSERT INTO pool_block(rid, level, reason, added, note, active) VALUES(?,?,?,?,?,1)", (rid, 'Q', reason, now, note))
        print("出池(新增)", rid)

# 730518 也是非单科的非试卷，subject 一并归「综合」，避免继续计到物理
c.execute("UPDATE resources SET subject='综合' WHERE id=730518")
print("改 730518 物理 → 综合（非试卷）")
c.commit()

print("\n改后核对：")
for rid in list(FIX) + [20058, 730518]:
    r = c.execute("SELECT id,subject,question_count FROM resources WHERE id=?", (rid,)).fetchone()
    print(" ", rid, before.get(rid, ''), "→", r["subject"], "|", r["question_count"], "题")
print("\n池内检查（应为 0）：")
for rid in (20058, 730518):
    n = c.execute("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
                     WHERE r.id=? AND q.pickable=1 AND COALESCE(r.internal_only,0)=0
                     AND COALESCE(trim(r.dup_of),'')=''
                     AND NOT EXISTS(SELECT 1 FROM pool_block pb WHERE pb.rid=r.id AND COALESCE(pb.active,1)=1)""", (rid,)).fetchone()[0]
    print("  ", rid, n)
print("\nsubject 分布（改后）:")
for r in c.execute("SELECT subject, COUNT(*) FROM resources GROUP BY 1 ORDER BY 2 DESC"):
    if r[1] > 100 or r[0] in ('综合','生物','英语'):
        print("  ", r[0], r[1])
