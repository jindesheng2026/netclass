# -*- coding: utf-8 -*-
"""缺答案：整卷答案串被塞进一题的情况，可拆分性估算"""
import sqlite3, re, sys
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); cur = con.cursor()
cur.execute("create temp table _blob as select resource_id rid, max(length(coalesce(answer,''))), count(*), sum(has_answer=1) from questions group by resource_id having max(length(coalesce(answer,'')))>150")
print("答案串超长（>150字）的卷:", cur.execute("select count(*) from _blob").fetchone()[0])
print("  其中仍有缺答案题的卷:", cur.execute("select count(*) from _blob where 4<3").fetchone()[0])
print("  这些卷里缺答案题:", cur.execute("select count(*) from questions q join _blob b on b.rid=q.resource_id where q.has_answer=0 and (select 4 from _blob t where t.rid=q.resource_id)>3").fetchone()[0])
pat = re.compile(r'(?:^|[\s；;。])\s*(\d{1,2})\s*[．.、]\s*')
ok = tot = 0; nums = 0
for rid, ans in cur.execute("select resource_id, answer from questions where length(coalesce(answer,''))>150 limit 3000"):
    tot += 1
    toks = pat.findall(ans or "")
    if len(toks) >= 5:
        ok += 1; nums += len(toks)
print("抽样 %d 条超长答案，可切出 >=5 段的: %d (%.0f%%)，平均 %.1f 段" % (tot, ok, 100.0*ok/max(tot,1), nums/max(ok,1)))
