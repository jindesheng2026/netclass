# -*- coding: utf-8 -*-
"""orig_rescan 后剩余的 orig_unverified(active=1) 收口：
1) 同卷题干完全重复 → 改判 dup_in_bank（orig_unverified 关闭 + dup_in_bank sev=1）
2) 其余原样保留，导出清单给人看
用法: python tools/orig_left_fix.py [--apply]
"""
import sqlite3, sys, re, csv, datetime, collections

DB = r"E:\jin\netclass\data\app.db"
APPLY = '--apply' in sys.argv
now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

con = sqlite3.connect(DB, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
rows = con.execute("""select f.qid,f.rid,q.seq,q.stem,q.images,q.qtype from quality_flags f
  join questions q on q.id=f.qid where f.flag='orig_unverified' and f.active=1""").fetchall()
print('剩余 orig_unverified', len(rows))

byr = collections.defaultdict(list)
for r in rows:
    byr[r[1]].append(r)

dup_ids, rest = [], []
for rid, rs in byr.items():
    st = con.execute("select stem from questions where resource_id=?", (rid,)).fetchall()
    c = collections.Counter((s[0] or '').strip() for s in st)
    for r in rs:
        s = (r[3] or '').strip()
        if s and len(s) >= 6 and c[s] > 1:
            dup_ids.append(r)
        else:
            rest.append(r)

print('同卷题干重复 → dup_in_bank', len(dup_ids))
print('其余待人工', len(rest))
nohan = sum(1 for r in rest if not re.search(r'[\u4e00-\u9fff]', r[3] or ''))
print('  其中纯公式/纯图(无汉字)', nohan)

if APPLY:
    for r in dup_ids:
        qid, rid = r[0], r[1]
        con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='orig_unverified'", (qid,))
        con.execute("""INSERT INTO quality_flags (qid,rid,flag,sev,detail,detected_at,source,active)
                       VALUES (?,?,?,?,?,?,?,1)
                       ON CONFLICT(qid,flag) DO UPDATE SET active=1, sev=1, detail=excluded.detail,
                         detected_at=excluded.detected_at, source=excluded.source""",
                    (qid, rid, 'dup_in_bank', 1, 'rescan2 剩余项：同卷题干重复', now, 'orig_rescan'))
    con.commit()
    left = con.execute("select count(*) from quality_flags where flag='orig_unverified' and active=1").fetchone()[0]
    print('已 apply：orig_unverified 剩', left)

out = r"E:\jin\netclass\data\export\orig_left_%s.csv" % datetime.datetime.now().strftime('%Y%m%d_%H%M')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', '卷名', '题序', '题型', '图片数', '题干前120'])
    for r in rest:
        nm = con.execute("select coalesce(name,'') from resources where id=?", (r[1],)).fetchone()
        w.writerow([r[0], r[1], nm[0] if nm else '', r[2], r[5], len([x for x in (r[4] or '').split('】') if 'IMG' in x]),
                    (r[3] or '').replace('\n', ' ')[:120]])
print('清单', out)
con.close()