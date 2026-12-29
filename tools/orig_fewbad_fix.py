# -*- coding: utf-8 -*-
"""orig_fewbad_fix.py —— few_bad 卷剩余 orig_unverified 的收口与定性

1) 同卷题干完全重复（≥6 字）→ 改判 dup_in_bank
2) 其余按类别导出清单（空题干 / 纯图 / 纯公式 / 极短 / 正常但缺字），保留 orig_unverified
"""
import sqlite3, re, csv, collections, datetime

DB = r"E:\jin\netclass\data\app.db"
APPLY = '--apply' in __import__('sys').argv
now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
CJK = re.compile(r'[\u4e00-\u9fff]')

con = sqlite3.connect(DB, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
rows = con.execute("""select f.qid,f.rid,q.seq,q.stem,q.pickable from quality_flags f
  join questions q on q.id=f.qid where f.flag='orig_unverified' and f.active=1""").fetchall()
print('orig_unverified', len(rows))

byr = collections.defaultdict(list)
for r in rows:
    byr[r[1]].append(r)

dup, rest = [], []
for rid, rs in byr.items():
    c = collections.Counter((s or '').strip() for s, in
                            con.execute("select stem from questions where resource_id=?", (rid,)))
    for r in rs:
        s = (r[3] or '').strip()
        if len(s) >= 6 and c[s] > 1:
            dup.append(r)
        else:
            rest.append(r)


def cls(s):
    t = re.sub(r'【[^】]*】', '', s or '').strip()
    h = len(CJK.findall(t)); d = len(re.findall(r'\d', t))
    if not t:
        return '空题干'
    if h == 0 and d == 0:
        return '纯图/纯符号'
    if h == 0:
        return '纯公式无汉字'
    if len(t) < 12:
        return '极短题干'
    return '正常长度但卷面缺字'


print('同卷重复 → dup_in_bank', len(dup), '其余', len(rest))
print(collections.Counter(cls(r[3]) for r in rest))

if APPLY:
    for r in dup:
        qid, rid = r[0], r[1]
        con.execute("update quality_flags set active=0 where qid=? and flag='orig_unverified'", (qid,))
        con.execute("""insert into quality_flags (qid,rid,flag,sev,detail,detected_at,source,active)
                       values (?,?,?,?,?,?,?,1)
                       on conflict(qid,flag) do update set active=1, sev=1, detail=excluded.detail,
                         detected_at=excluded.detected_at, source=excluded.source""",
                    (qid, rid, 'dup_in_bank', 1, 'few_bad 收口：同卷题干重复', now, 'orig_fewbad_fix'))
    con.commit()
    print('已改判，orig_unverified 剩',
          con.execute("select count(*) from quality_flags where flag='orig_unverified' and active=1").fetchone()[0])

out = r"E:\jin\netclass\data\export\orig_fewbad_%s.csv" % datetime.datetime.now().strftime('%Y%m%d_%H%M')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['类别', '题id', '卷id', '卷名', '学科', '题序', '题干前120'])
    for r in sorted(rest, key=lambda x: cls(x[3])):
        nm, sj = con.execute("select coalesce(name,''),coalesce(subject,'') from resources where id=?",
                             (r[1],)).fetchone()
        w.writerow([cls(r[3]), r[0], r[1], (nm or '')[:50], sj, r[2],
                    (r[3] or '').replace('\n', ' ')[:120]])
print('清单', out)
con.close()