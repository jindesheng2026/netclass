# -*- coding: utf-8 -*-
"""同卷差异卷：只补库内没有的题（增量 INSERT，答案留空待补）
   默认 dry；--apply 才写。逐卷事务。
   判据：卷面题号在库内不存在 + 题干与库内所有题相似度 <0.85
"""
import os, re, sys, csv, json, time, shutil, sqlite3
from difflib import SequenceMatcher

sys.path.insert(0, r'E:\jin\netclass')
sys.path.insert(0, r'E:\jin\netclass\tools')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P
import dedupe as DD
import pick_rules as PR
import _d7a_run as R

MEDIA = P.MEDIA_DIR
DB = r'E:\jin\netclass\data\app.db'
DST = r'E:\jin\netclass\data\media'
F = r'E:\jin\netclass\data\export\D7A_最终判定_20261209_150537.csv'
APPLY = '--apply' in sys.argv


def han(s):
    return re.sub(r'[^\u4e00-\u9fa5A-Za-z0-9]', '', s or '')


rows = [r for r in csv.DictReader(open(F, encoding='utf-8-sig'))
        if r['kind'] == 'paper' and r['same'] == '同卷差异' and r['verdict'] == '需确认']
print('同卷差异卷 %d，模式 %s' % (len(rows), 'APPLY' if APPLY else 'DRY'))

con = sqlite3.connect(DB, timeout=90)
con.row_factory = sqlite3.Row
res = []
t0 = time.time()
for i, r in enumerate(rows, 1):
    p = r['path']
    nm = os.path.basename(p)
    bank = con.execute('SELECT id,question_count FROM resources WHERE name=? LIMIT 1', (nm,)).fetchone()
    if not bank:
        print('[%2d] SKIP 库内查不到 %s' % (i, nm[:40]))
        continue
    rid = bank['id']
    old = con.execute('SELECT id,src_seq,stem,seq FROM questions WHERE resource_id=? ORDER BY seq', (rid,)).fetchall()
    if not old:
        res.append(dict(name=nm, rid=rid, old=0, new=0, add=0, note='库内 0 题'))
        print('[%2d] SKIP 库内 0 题 %s' % (i, nm[:40]))
        continue
    oldnum = {(str(x['src_seq'] or '').strip()): x for x in old}
    oldhan = [han(x['stem'])[:60] for x in old]
    shadow = -700000 - i
    rr = {'id': shadow, 'path': p, 'name': nm, 'ext': os.path.splitext(p)[1].lower(),
          'subject': '数学', 'unit': ''}
    st, qs, msg, qual = P.parse_resource(rr)[:4]
    if qs:
        qs, _d = R.merge_dup_by_num(qs)
    add = []
    for q in qs:
        n = str(q.get('_num') or '').strip()
        if n and n in oldnum:
            continue
        h = han(q.get('stem'))[:60]
        if len(h) < 8:
            continue
        if any(SequenceMatcher(None, h, oh).ratio() >= 0.85 for oh in oldhan if len(oh) >= 8):
            continue
        q['answer'] = None            # 答案留空待补
        q['analysis'] = None
        q['has_answer'] = 0
        add.append(q)
    # 补题前硬校验（66m）：新解析内部题号必须唯一，否则整卷不补
    nums = [str(q.get('_num') or '').strip() for q in add]
    dups = [n for n in set(nums) if n and nums.count(n) > 1]
    if dups:
        res.append(dict(name=nm, rid=rid, old=len(old), new=len(qs), add=0,
                        note='题号重复 %s，整卷不补' % dups[:5]))
        print('[%2d] SKIP 题号重复 %-20s %s' % (i, str(dups[:5]), nm[:34]))
        continue
    # 补题后指纹查重复核（66m）：与库内其它卷重复的不补
    if add:
        keep = []
        for q in add:
            fp = DD.fp_of(q.get('stem'), q.get('options'), q.get('qtype'))
            if fp and DD.lookup(con, [fp], exclude_rid=rid):
                continue
            keep.append(q)
        if len(keep) != len(add):
            print('[%2d] 指纹剔除 %d 条（与库内其它卷重复）' % (i, len(add) - len(keep)))
        add = keep
    # 图搬移（真实 rid 目录，前缀 d8b）
    n_img = 0
    if APPLY and add:
        src = os.path.join(MEDIA, str(shadow))
        if os.path.isdir(src):
            d = os.path.join(DST, str(rid))
            os.makedirs(d, exist_ok=True)
            ren = {}
            for f in os.listdir(src):
                sp = os.path.join(src, f)
                if not os.path.isfile(sp):
                    continue
                nn = 'd8b%d_%s' % (rid, f)
                shutil.copy2(sp, os.path.join(d, nn))
                ren[f] = nn
            n_img = len(ren)
            if ren:
                pat = re.compile('|'.join(re.escape(k) for k in sorted(ren, key=len, reverse=True)))
                for q in add:
                    for k in ('stem', 'analysis', 'answer'):
                        if isinstance(q.get(k), str):
                            q[k] = pat.sub(lambda mm: ren[mm.group(0)], q[k])
                    for j, o in enumerate(q.get('options') or []):
                        if isinstance(o, str):
                            q['options'][j] = pat.sub(lambda mm: ren[mm.group(0)], o)
                    q['images'] = [ren.get(x, x) for x in (q.get('images') or [])]
    if APPLY and add:
        con.execute('BEGIN IMMEDIATE')
        try:
            base = con.execute('SELECT COALESCE(MAX(seq),0) m FROM questions WHERE resource_id=?', (rid,)).fetchone()['m']
            qids = []
            for k, q in enumerate(add, 1):
                srcv = q.get('_num') if isinstance(q.get('_num'), int) else q['seq']
                c = con.execute(
                    'INSERT INTO questions(resource_id,seq,src_seq,qtype,stem,options,answer,analysis,points,score,'
                    'difficulty,images,has_answer) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    (rid, base + k, srcv, q.get('qtype') or 'fill', q.get('stem') or '',
                     json.dumps(q.get('options') or [], ensure_ascii=False), None, '',
                     json.dumps(q.get('points') or [], ensure_ascii=False), q.get('score') or 0, '中',
                     json.dumps(q.get('images') or [], ensure_ascii=False), 0))
                qids.append(c.lastrowid)
            con.execute('UPDATE resources SET question_count=question_count+? WHERE id=?', (len(qids), rid))
            con.execute('UPDATE questions SET pickable = CASE WHEN (%s) THEN 1 ELSE 0 END '
                        'FROM resources AS r WHERE questions.resource_id=r.id AND questions.id IN (%s)'
                        % (PR.cond('questions', 'r.subject'), ','.join(map(str, qids))))
            tn = time.strftime('%Y-%m-%d %H:%M:%S')
            con.executemany('INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source)'
                            ' VALUES(?,?,?,?,?,?,?) ON CONFLICT(qid,flag) DO UPDATE SET active=1',
                            [(qid, rid, 'answer_missing', 1, '同卷补题，答案留空待补', tn, 'd8b') for qid in qids])
            con.execute('COMMIT')
        except Exception as e:
            con.execute('ROLLBACK')
            res.append(dict(name=nm, rid=rid, old=len(old), new=len(qs), add=0, note='写失败:%s' % e))
            print('[%2d] FAIL %-38s %s' % (i, nm[:36], e))
            continue
    res.append(dict(name=nm, rid=rid, old=len(old), new=len(qs), add=len(add), img=n_img,
                    note='' if not APPLY else '已写'))
    print('[%2d] %-6s %-38s 库%-3d 新%-3d 可补%-3d 图%-3d %s' % (
        i, 'APPLY' if APPLY else 'DRY', nm[:36], len(old), len(qs), len(add), n_img, note_ := ''))

con.close()
ok = [x for x in res if x.get('add')]
print('\n可补卷 %d，合计补题 %d，耗时 %.0fs' % (len(ok), sum(x['add'] for x in ok), time.time() - t0))
ts = time.strftime('%Y%m%d_%H%M%S')
bp = r'E:\jin\netclass\data\backup\D8B_同卷补题_%s.json' % ts
json.dump(dict(mode='apply' if APPLY else 'dry', ts=ts, rows=res),
          open(bp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('备份 ->', bp)
