# -*- coding: utf-8 -*-
"""R09 逐题定点重建预演：用现在的解析器重解该卷，看坏题能不能救回来（不写库）"""
import sys, os, sqlite3, re, time
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import db, parser
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
rows = con.execute("SELECT qid,rid FROM quality_flags WHERE flag='issue_r09_stem_onlyopt'").fetchall()
by_rid = {}
for r in rows:
    by_rid.setdefault(r['rid'], []).append(r['qid'])
print('待修', len(rows), '题 /', len(by_rid), '卷')

def head(s, n=26):
    return re.sub(r'\s+', ' ', (s or '')).strip()[:n]

good = bad = 0
for rid, qids in by_rid.items():
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r:
        continue
    t0 = time.time()
    res = parser.parse_resource(dict(r))
    qs = res[1]
    olds = {q['id']: q for q in con.execute(
        'SELECT id,seq,qtype,stem,options FROM questions WHERE id IN (%s)' % ','.join(str(x) for x in qids))}
    print('--- 卷 %s %s（新解析 %d 题，%.1fs）' % (rid, (r['name'] or '')[:26], len(qs), time.time() - t0))
    for qid, oq in olds.items():
        seq = oq['seq']
        # 按题序找新解析里位置最接近的题（seq 从 1 起；多节卷会重号，取第 seq 个）
        cand = qs[seq - 1] if 0 < seq <= len(qs) else None
        ok = bool(cand) and not re.match(r'^\s*[AＡ]\s*[.．、]', (cand.get('stem') or '')) and len((cand.get('stem') or '')) >= 6
        if ok:
            good += 1
        else:
            bad += 1
        print('  #%s seq=%-3s %s  旧:%s' % (qid, seq, '可救' if ok else '救不回',
                                          head(oq['stem'])))
        if cand:
            print('        新:%s | opts=%s' % (head(cand.get('stem')), (cand.get('options') or [])[:2]))
print('可救', good, '救不回', bad)
