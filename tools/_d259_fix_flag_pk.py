# -*- coding: utf-8 -*-
"""修卷级 flag 主键冲突：quality_flags 主键是 (qid,flag)，qid=0 会互相覆盖，
改为 flag='align_bad_<rid>'，一卷一 flag"""
import sqlite3, sys, csv, time
sys.stdout.reconfigure(encoding='utf-8')
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

con.execute("DELETE FROM quality_flags WHERE flag='align_bad'")  # 之前只剩 1 条，且表达不了 99 卷
vols = []
with open(r'E:\jin\netclass\data\export\D259_疑似整卷错位卷.csv', encoding='utf-8-sig') as f:
    for x in csv.DictReader(f):
        vols.append((int(x['rid']), float(x['adj_rate'])))
now = time.strftime('%Y-%m-%d %H:%M:%S')
for rid, ar in vols:
    con.execute("INSERT OR REPLACE INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) "
                "VALUES(0,?,'align_bad_%d',3,?,?,'D259',1)" % rid,
                (rid, '相邻重复率%.0f%%，题号与原卷错位' % ar, now))
# 53644 也一并换成带 rid 的 flag
con.execute("DELETE FROM quality_flags WHERE flag='align_bad' AND rid=53644")
con.execute("INSERT OR REPLACE INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) "
            "VALUES(0,53644,'align_bad_53644',3,'相邻重复48/893，题号与原卷错位，题干分式压平',?,'D259',1)",
            (now,))
con.commit()
print('align_bad_* flag 条数:', con.execute(
    "SELECT COUNT(*) FROM quality_flags WHERE flag LIKE 'align_bad%' AND active=1").fetchone()[0])
r = con.execute("SELECT flag,rid,detail FROM quality_flags WHERE flag LIKE 'align_bad%' LIMIT 3").fetchall()
for x in r:
    print(' ', x['flag'], x['rid'], x['detail'])
