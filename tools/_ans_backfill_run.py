# -*- coding: utf-8 -*-
"""答案段漏抓：重解析后把答案按题干补回库内旧题（D206，题号与题 id 一律不动）

用法：
  python tools\_ans_backfill_run.py --limit 300          # 试跑
  python tools\_ans_backfill_run.py                      # 全量
  python tools\_ans_backfill_run.py --dry --limit 50      # 只统计不写库
范围：parse_status in (parsed,noanswer,failed) 且 answer_count=0 且 question_count>0
      （notpaper 不碰；question_count=0 的卷没有旧题可补，另走整卷入题）
"""
import sqlite3, sys, os, time, csv, argparse
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import db as DB
import parser as P
import answer_carry

LOG = r"data\export\答案回填_明细.csv"
ap = argparse.ArgumentParser()
ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--dry", action="store_true")
ap.add_argument("--whitelist", default="")   # 只跑这些 rid（CSV 第一列）
ap.add_argument("--subjects", default="")    # 只跑这些学科，逗号分隔
args = ap.parse_args()

conn = sqlite3.connect(r"data\app.db")
conn.row_factory = sqlite3.Row
if args.whitelist:
    ids = [int(x) for x in open(args.whitelist, encoding="utf-8-sig").read().split() if x.strip().isdigit()]
    rows = [dict(conn.execute("SELECT * FROM resources WHERE id=?", (i,)).fetchone()) for i in ids]
    rows = [r for r in rows if r]
else:
    q = """SELECT * FROM resources WHERE parse_status IN ('parsed','noanswer','failed')
           AND COALESCE(answer_count,0)=0 AND COALESCE(question_count,0)>0
           ORDER BY CASE subject WHEN '英语' THEN 0 WHEN '语文' THEN 1 WHEN '生物' THEN 2
                                 WHEN '地理' THEN 3 ELSE 9 END, id"""
    rows = [dict(r) for r in conn.execute(q)]
if args.limit:
    rows = rows[:args.limit]
if args.subjects:
    subs = set(x.strip() for x in args.subjects.replace('，', ',').split(',') if x.strip())
    rows = [r for r in rows if (r['subject'] or '') in subs]
print("待处理", len(rows), "dry" if args.dry else "写入", flush=True)

new_file = not os.path.exists(LOG)
f = open(LOG, "a", encoding="utf-8-sig" if new_file else "utf-8", newline="")
w = csv.writer(f)
if new_file:
    w.writerow(["rid", "subject", "grade", "q_before", "a_before", "q_new", "a_new", "filled", "status_before", "status_after", "name"])

t0 = time.time()
tot = {'doc': 0, 'filled': 0, 'upgrade': 0, 'err': 0, 'zero': 0}
for n, r in enumerate(rows, 1):
    rid = r['id']
    try:
        status, qs, msg, quality = P.parse_resource(r)
    except Exception as e:
        tot['err'] += 1
        continue
    idx = answer_carry.index(qs)
    filled = 0
    if idx[0] or idx[1]:
        if args.dry:
            filled, _ = answer_carry.backfill_conn(conn, rid, idx, dry=True)
        else:
            filled, _ = answer_carry.backfill_conn(conn, rid, idx, dry=False)
    n_ans = conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1", (rid,)).fetchone()[0]
    n_q = conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=?", (rid,)).fetchone()[0]
    pick = conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1 AND pickable=1", (rid,)).fetchone()[0]
    tot['pick'] = tot.get('pick', 0) + pick
    st_after = r['parse_status']
    if not args.dry:
        if n_ans and r['parse_status'] == 'noanswer':
            st_after = 'parsed'
        conn.execute("UPDATE resources SET answer_count=?, parse_status=? WHERE id=?", (n_ans, st_after, rid))
    if filled:
        tot['doc'] += 1
        tot['filled'] += filled
    if st_after != r['parse_status']:
        tot['upgrade'] += 1
    if not filled:
        tot['zero'] += 1
    w.writerow([rid, r['subject'], r['grade'], r['question_count'], r['answer_count'],
                len(qs), n_ans, filled, r['parse_status'], st_after, r['name']])
    if n % 50 == 0:
        f.flush()
        if not args.dry:
            conn.commit()
        print("  %d/%d  补回%d答案/涉及%d卷  %.0fs" % (n, len(rows), tot['filled'], tot['doc'], time.time() - t0), flush=True)
if not args.dry:
    conn.commit()
f.close()
print("完成 %.0fs；能补的卷 %d，共补回答案 %d 个（其中可抽池 %d 道）；noanswer→parsed %d 卷；补不出的卷 %d；出错 %d"
      % (time.time() - t0, tot['doc'], tot['filled'], tot.get('pick', 0), tot['upgrade'], tot['zero'], tot['err']))
