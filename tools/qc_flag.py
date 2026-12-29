# -*- coding: utf-8 -*-
"""把 qc_scan 的判定沉淀成持久标记（opts_bad / cond_bad / 清假答案），
保证重跑 tools\build_pickable.py 后缺陷题不会回到组卷池。
用法: python tools\qc_flag.py [--run]
"""
import sys, os, re, json, csv, sqlite3
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
DB = r'E:\jin\netclass\data\app.db'; RUN = '--run' in sys.argv
OUT = r'E:\jin\netclass\data\export'

sys.path.insert(0, r'E:\jin\netclass\tools')
import qc_scan as Q

def main():
    conn = sqlite3.connect(DB); conn.text_factory = str
    cur = conn.cursor()
    cur.execute("select id,resource_id,qtype,stem,options,answer,opts_bad,cond_bad from questions")
    rows = []; affected_res = set()
    for qid, rid, qt, st, op, an, ob, cb in cur:
        codes = Q.issues(qt, st, op, an)
        if not codes: continue
        acts = {c: a for c, a in codes}
        rec = None
        if any(code in acts for code in ('R04_选项不足','R05_空选项','R05_选项重复','R06_答案超选项','R09_选择答案非字母')) and not ob:
            rec = ('opts_bad', 1, ''); 
        elif 'R09_选择答案非字母' in acts and any('ans2letter' == acts[k] for k in acts if k.startswith('R09')):
            rec = None
        elif 'R17_纯数字乱码' in acts and not cb:
            rec = ('cond_bad', 1, '题面乱码')
        elif 'R20_题号刷屏乱码' in acts and not cb:
            rec = ('cond_bad', 1, '题面乱码')
        elif any(a == 'drop' for a in acts.values()) and not cb:
            bad = [k for k, v in acts.items() if v == 'drop'][0]
            rec = ('cond_bad', 1, '质检判废:' + bad)
        elif 'R02_答案等于题干' in acts and (an or '').strip():
            rec = ('clear_ans', 1, '')
        elif 'R07_整卷答案表' in acts and qt != 'multi' and (an or '').strip():
            rec = ('clear_ans', 1, '')
        if rec: rows.append((qid, rid, qt, rec[0], rec[2], (an or '')[:60]))
    from collections import Counter
    c = Counter(r[3] + ':' + (r[4] or '') for r in rows)
    print('待沉淀', len(rows), dict(c))
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, '题目质检_标记留档_20261205.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['题目id','资源id','题型','动作','原因','原答案']); w.writerows(rows)
    if not RUN:
        print('dry-run'); return
    for qid, rid, qt, act, reason, oldans in rows:
        if act == 'opts_bad':
            cur.execute("update questions set opts_bad=1 where id=?", (qid,))
        elif act == 'cond_bad':
            cur.execute("update questions set cond_bad=1, cond_reason=? where id=?", (reason, qid))
        elif act == 'clear_ans':
            cur.execute("update questions set answer='', has_answer=0, pickable=0 where id=?", (qid,))
            affected_res.add(rid)
    conn.commit()
    print('已写标记', len(rows))
    # 重算受影响资源的 answer_count
    for rid in affected_res:
        cur.execute("select count(*) from questions where resource_id=? and has_answer=1", (rid,))
        n = cur.fetchone()[0]
        cur.execute("update resources set answer_count=? where id=?", (n, rid))
    conn.commit(); print('重算 answer_count 的资源', len(affected_res))
    conn.close()
main()
