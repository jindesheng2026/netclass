# -*- coding: utf-8 -*-
"""R09 定点重建：用选项内容在新解析里认领同一题，确认后原地 UPDATE（保留 qid）"""
import sys, os, sqlite3, re, time, json, difflib
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import db, parser
DB = r'E:\jin\netclass\data\app.db'
GO = '--go' in sys.argv
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
rows = con.execute("SELECT qid,rid FROM quality_flags WHERE flag='issue_r09_stem_onlyopt'").fetchall()
by_rid = {}
for r in rows:
    by_rid.setdefault(r['rid'], []).append(r['qid'])
OPT = re.compile(r'[AＡ]\s*[.．、)）:：]\s*([^\n]*)')


def old_opts(stem):
    parts = [x.strip() for x in OPT.findall(stem or '') if x.strip()]
    return parts


def pick(qs, oq):
    """在新解析里认领这一题：先按选项文字，再按题干相似度"""
    cand_opts = old_opts(oq['stem'])
    best = None
    for q in qs:
        if re.match(r'^\s*[AＡ]\s*[.．、]', (q.get('stem') or '')):
            continue
        no = [x for x in (q.get('options') or []) if x]
        hit = 0
        for c in cand_opts:
            if any(difflib.SequenceMatcher(None, c, n).ratio() >= 0.6 for n in no):
                hit += 1
        sc = hit / max(len(cand_opts), 1) if cand_opts else 0
        sim = difflib.SequenceMatcher(None, re.sub(r'\s', '', oq['stem'] or '')[:40],
                                      re.sub(r'\s', '', q.get('stem') or '')[:40]).ratio()
        score = sc * 1.6 + sim
        if best is None or score > best[0]:
            best = (score, q)
    return best


def head(s, n=30):
    return re.sub(r'\s+', ' ', (s or '')).strip()[:n]


now = time.strftime('%Y-%m-%d %H:%M:%S')
print('模式', 'GO' if GO else 'dry')
if GO:
    con.execute('DROP TABLE IF EXISTS _r09_refix_bak_20261211')
    con.execute('CREATE TABLE _r09_refix_bak_20261211 AS SELECT * FROM questions WHERE 0')

nfix = 0
for rid, qids in by_rid.items():
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r:
        continue
    qs = parser.parse_resource(dict(r))[1]
    for qid in qids:
        oq = con.execute('SELECT * FROM questions WHERE id=?', (qid,)).fetchone()
        if not oq:
            continue
        best = pick(qs, oq)
        if not best:
            print('  #%-8s 找不到对应题' % qid)
            continue
        score, q = best
        ns = (q.get('stem') or '').strip()
        tail_ok = bool(re.search(r'[）)。？?]$', ns)) and len(ns) >= 12
        ok = score >= 0.55 and tail_ok
        print('  #%-8s %s score=%.2f 旧:%s → 新:%s%s' % (qid, '修' if ok else '跳过', score,
                                                    head(oq['stem'], 22), head(q.get('stem'), 30),
                                                    '' if tail_ok else ' [新题干不完整]'))
        if not ok or not GO:
            continue
        new = {'stem': q.get('stem') or '', 'options': json.dumps(q.get('options') or [], ensure_ascii=False),
               'answer': q.get('answer') or oq['answer'], 'analysis': q.get('analysis') or oq['analysis'],
               'qtype': q.get('qtype') or oq['qtype']}
        con.execute('INSERT INTO _r09_refix_bak_20261211 (%s) VALUES (%s)'
                    % (','.join(oq.keys()), ','.join('?' * len(oq.keys()))), tuple(oq[k] for k in oq.keys()))
        con.execute('UPDATE questions SET stem=?,options=?,answer=?,analysis=?,qtype=?,pickable=1 WHERE id=?',
                    (new['stem'], new['options'], new['answer'], new['analysis'], new['qtype'], qid))
        con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='issue_r09_stem_onlyopt'", (qid,))
        con.execute("INSERT OR REPLACE INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                    (qid, rid, 'R09', 'reparse_fix', '定点重建（新解析器）', 2, now))
        nfix += 1
if GO:
    con.commit()
    print('已修', nfix, '条；备份 _r09_refix_bak_20261211')
