"""化学上下标归位效果核验：正文里出现 Unicode 下标的题有多少"""
import sqlite3, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
SUB = "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎"
SUP = "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾"
n = c.execute("select count(*) from questions where subject_x is null").fetchone() if False else None
tot = c.execute("""select count(*) from questions q join resources r on q.resource_id=r.id where r.subject='化学'""").fetchone()[0]
hit = 0
for ch in SUB + SUP:
    hit += c.execute("""select count(*) from questions q join resources r on q.resource_id=r.id
        where r.subject='化学' and instr(q.stem, ?)>0""", (ch,)).fetchone()[0]
print("化学题 %d，含 Unicode 上下标的题 %d（%.1f%%）" % (tot, hit, 100.0 * hit / max(tot, 1)))
print("\n样本 6：")
for r in c.execute("""select q.id, q.stem from questions q join resources r on q.resource_id=r.id
    where r.subject='化学' and instr(q.stem,'₃')>0 limit 6"""):
    print("  #%s %s" % (r["id"], (r["stem"] or "")[:110].replace("\n", "⏎")))
print("\n反例探针（应为空才是干净）：")
for pat in ("C H O", "Fe O", "CuSO 4"):
    k = c.execute("""select count(*) from questions q join resources r on q.resource_id=r.id
        where r.subject='化学' and instr(q.stem, ?)>0""", (pat,)).fetchone()[0]
    print("  含「%s」的化学题 %d" % (pat, k))
