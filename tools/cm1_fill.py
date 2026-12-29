# -*- coding: utf-8 -*-
u"""CM1：答案卷/合体卷里的表格式答案 → 就地回填到本卷同号题（只回填缺答案、题干像题的）"""
import os, sys, sqlite3, csv, json, argparse, datetime, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.stdout.reconfigure(encoding='utf-8')
import textkit, tbl_ans, parser as P
DB = os.path.join(ROOT, 'data', 'app.db')


def looks_q(stem):
    s = (stem or u'').strip()
    if len(s) < 6:
        return False
    if s.count(u'|') >= 3:
        return False
    if P.PAPER_HINT.search(s):
        return True
    return len(s) >= 12


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--csv', default='')
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=120); c.row_factory = sqlite3.Row
    f = a.csv or os.path.join(ROOT, 'data', 'export', 'CM1_表格式答案卷_%s.csv' % datetime.date.today().strftime('%Y%m%d'))
    rows = list(csv.DictReader(open(f, encoding='utf-8-sig')))
    print(u'答案卷 %d 份' % len(rows))
    bak = None
    now = datetime.datetime.now().isoformat(timespec='seconds')
    if a.apply:
        bak = '_cm1_bak_%s' % datetime.date.today().strftime('%Y%m%d')
        c.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, rid INT, old_answer TEXT, at TEXT)' % bak)
    tot_vol = tot_q = 0
    for r in rows:
        rid = int(r['rid'])
        res = c.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone()
        try:
            lines, _ = textkit.extract_text_lines(res['path'], os.path.join('data', 'media', str(rid)), 'p%d' % rid)
        except Exception:
            continue
        amap = {}
        for _, m in tbl_ans.table_answers(lines or []):
            for k, v in m.items():
                amap.setdefault(k, v)
        if not amap:
            continue
        qs = c.execute("SELECT id,seq,stem,answer,has_answer FROM questions WHERE resource_id=? AND pickable=1", (rid,)).fetchall()
        n = 0
        for q in qs:
            v = amap.get(q['seq'])
            if not v:
                continue
            if q['has_answer']:
                continue
            if not looks_q(q['stem']):
                continue
            n += 1
            if a.apply:
                c.execute("INSERT OR REPLACE INTO %s(qid,rid,old_answer,at) VALUES(?,?,?,?)" % bak,
                          (q['id'], rid, q['answer'] or u'', now))
                c.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?", (v, q['id']))
                c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                          (q['id'], rid, 'CM1', 'tbl_fill', v, 2, now))
        if n:
            tot_vol += 1; tot_q += n
            print(u'  #%s 抽 %d 项 回填 %d 条 | %s' % (rid, len(amap), n, res['name'][:36]))
    if a.apply:
        c.commit()
    print(u'\n汇总：卷 %d，回填 %d 条%s' % (tot_vol, tot_q, u'（已写库）' if a.apply else u'（dry）'))


if __name__ == '__main__':
    main()
