# -*- coding: utf-8 -*-
"""批量处理挂起卷：剔除库内重复题后入库；全重复的判"库内已有"不入库

用法: python tools/_q7_confirm.py          dry
      python tools/_q7_confirm.py --run    执行
"""
import os, sys, json, sqlite3, time
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
import ingest, db, dedupe
RUN = '--run' in sys.argv
PAT = r'D:\资料库\01 教学资源\初中\七年级\数学%'

rows = db.qall("""select * from ingest_pending where status='wait' and rid in
                   (select id from resources where path like ?)""", (PAT,))   # sqlite3.Row
print('待处理 %d 卷' % len(rows))
tot_keep = tot_drop = 0
full_dup = []
plan = []
for r in rows:
    qs = json.loads(r['payload'] or '[]')
    dups = json.loads(r['dup_detail'] or '[]')
    dseq = {d.get('seq') for d in dups}
    keep = [q for q in qs if q.get('_num') not in dseq]
    tot_keep += len(keep); tot_drop += len(qs) - len(keep)
    if not keep:
        full_dup.append(r['rid'])
    plan.append((r, keep))
print('可入题 %d，剔除重复 %d，全重复卷 %d' % (tot_keep, tot_drop, len(full_dup)))
if not RUN:
    print('dry，未改动')
    sys.exit(0)

t0 = time.time()
ok = skip = err = 0
for r, keep in plan:
    rid = r['rid']
    try:
        if not keep:
            db.execute("UPDATE ingest_pending SET status='rejected', decided_at=? WHERE rid=?", (time.strftime('%Y-%m-%d %H:%M:%S'), rid))
            db.execute("UPDATE resources SET parse_status='duplicate', parse_msg=?, question_count=0, answer_count=0 WHERE id=?",
                       ('库内已有等价题（%d 题全部重复，来源卷见 dup_detail）' % r['nq'], rid))
            skip += 1
            continue
        ingest.save_questions(rid, keep, r['parse_status'] or 'parsed', (r['parse_msg'] or '') + '｜已剔除库内重复 %d 条' % r['n_dup'],
                              r['quality'] or 0, r['difficulty'] or '中', force=True)
        db.execute("UPDATE ingest_pending SET status='confirmed', decided_at=? WHERE rid=?", (time.strftime('%Y-%m-%d %H:%M:%S'), rid))
        ok += 1
    except Exception as e:
        err += 1
        print('  卷%s 失败: %s' % (rid, str(e)[:80]))
    if (ok + skip) % 200 == 0:
        print('  ...%d/%d' % (ok + skip, len(plan)), flush=True)
print('完成：入库 %d 卷 / 判重复不入库 %d 卷 / 失败 %d，用时 %.1f 分' % (ok, skip, err, (time.time() - t0) / 60))
