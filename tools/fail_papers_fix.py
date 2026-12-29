# -*- coding: utf-8 -*-
"""fail_papers_fix.py —— 处理全库重扫判 fail 的 332 卷

四类：
  A 答题卡/填涂说明（卷级 ≥50% 题命中）→ 整卷 relic_stem（GATE_BLOCK，出池）
  B 答案卷（题干缺失仅存答案 ≥50%）   → 整卷 ans_paper（出池）
  C 整卷残片（去标记后 <12 字或汉字<3 且 <40 字的题 ≥80%）→ 整卷 relic_stem
  D 其它 → 不动，保留 orig_unverified

出池前把 old_pickable 写进 _orig_unv_bak 以支持回滚。

  python tools/fail_papers_fix.py            # dry run
  python tools/fail_papers_fix.py --apply
"""
import argparse, datetime, re, sqlite3, collections

DB = r"E:\jin\netclass\data\app.db"
CARD = re.compile(r'答题卡|填涂|保持卡面|准考证|考场|座位号|注意事项|选择题答题区|用2B铅笔')
ANSONLY = re.compile(r'题干缺失，仅存答案|^\s*答案[：:]')
CARD2 = re.compile(r'\[\s*[A-D]\s*\]|错误填涂|正确填涂|缺考标记')
CJK = re.compile(r'[\u4e00-\u9fff]')


def frag(s):
    t = re.sub(r'【[^】]*】', '', s or '').strip()
    t = re.sub(r'\s+', '', t)
    if len(t) < 12:
        return True
    if len(CJK.findall(t)) < 3 and len(t) < 40:
        return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    con = sqlite3.connect(DB, timeout=120)
    con.execute("PRAGMA busy_timeout=300000")
    now = datetime.datetime.now().isoformat(timespec='seconds')

    v = {}
    for rid, d in con.execute("select rid,detail from q_review_log where code='ORIGCHK' "
                              "and action='rescan_all' order by id"):
        v[rid] = d or ''
    fail = [rid for rid, d in v.items() if d.startswith('fail')]
    print('fail 卷', len(fail))

    plan = collections.defaultdict(list)   # cls -> [(rid, rows)]
    cnt = collections.Counter()
    for rid in fail:
        rows = con.execute("select id,stem,pickable from questions where resource_id=?", (rid,)).fetchall()
        n = len(rows) or 1
        name = con.execute("select coalesce(name,'') from resources where id=?", (rid,)).fetchone()[0]
        rc = sum(1 for q in rows if CARD.search(q[1] or '') or len(CARD2.findall(q[1] or '')) >= 2) / n
        if rc < 0.5 and '答题卡' in name:
            rc = max(rc, sum(1 for q in rows if frag(q[1])) / n)
        ra = sum(1 for q in rows if ANSONLY.search(q[1] or '')) / n
        rf = sum(1 for q in rows if frag(q[1])) / n
        if '答题卡' in name and (rc >= 0.5 or rf >= 0.5):
            k = 'A_card'
        elif rc >= 0.5:
            k = 'A_card'
        elif ra >= 0.5:
            k = 'B_ans'
        elif rf >= 0.8:
            k = 'C_frag'
        else:
            k = 'D_keep'
        cnt[k] += 1
        cnt[k + '_q'] += len(rows)
        cnt[k + '_inpool'] += sum(q[2] for q in rows)
        plan[k].append((rid, rows))

    for k in ('A_card', 'B_ans', 'C_frag', 'D_keep'):
        print('%-8s 卷%4d  题%6d  在池%5d' % (k, cnt[k], cnt[k + '_q'], cnt[k + '_inpool']))
    if not a.apply:
        print('（dry run，加 --apply）')
        return

    flag_of = {'A_card': ('relic_stem', '答题卡/填涂说明（重扫 fail）'),
               'B_ans': ('ans_paper', '答案卷：题干缺失仅存答案'),
               'C_frag': ('relic_stem', '整卷残片：题干 <12 字或汉字<3（重扫 fail）')}
    n_q = 0
    for k in ('A_card', 'B_ans', 'C_frag'):
        flag, detail = flag_of[k]
        for rid, rows in plan[k]:
            for qid, stem, pk in rows:
                con.execute("insert into _orig_unv_bak (qid,rid,old_pickable,verdict,note,at) "
                            "values (?,?,?,?,?,?)", (qid, rid, pk, 'fail_fix', flag, now))
                con.execute("update questions set pickable=0 where id=? and pickable=1", (qid,))
                con.execute("update quality_flags set active=0 where qid=? and flag='orig_unverified'", (qid,))
                con.execute("""insert into quality_flags (qid,rid,flag,sev,detail,detected_at,source,active)
                               values (?,?,?,?,?,?,?,1)
                               on conflict(qid,flag) do update set active=1, sev=1,
                                 detail=excluded.detail, detected_at=excluded.detected_at,
                                 source=excluded.source""", (qid, rid, flag, 1, detail, now, 'fail_fix'))
                n_q += 1
            con.execute("insert into q_review_log (qid,rid,code,action,detail,at) values (NULL,?,?,?,?,?)",
                        (rid, 'ORIGCHK', 'fail_fix', '%s %s 题%d' % (k, flag, len(rows)), now))
        con.commit()
        print('已处理', k, '卷', len(plan[k]))
    print('共处理题', n_q)
    print('orig_unverified 剩', con.execute("select count(*) from quality_flags "
                                          "where flag='orig_unverified' and active=1").fetchone()[0])
    print('在池', con.execute("select sum(pickable) from questions").fetchone()[0])
    print('在池带sev1', con.execute("""select count(*) from quality_flags f join questions q on q.id=f.qid
                                        where f.active=1 and f.sev=1 and q.pickable=1""").fetchone()[0])
    con.close()


if __name__ == '__main__':
    main()