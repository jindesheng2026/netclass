# -*- coding: utf-8 -*-
"""七下数学入库 apply：15 卷增量 INSERT（不 DELETE、不改旧卷）
   默认 dry；--apply 才写库。逐卷事务，失败整卷回滚。
   规则：重复题照插但 pickable=0；cov<0.6 题 pickable=0 + orig_unverified。
   dup_of 保持 NULL —— 全站抽题/浏览都按「dup_of IS NULL」过滤，写了新卷会被直接排除。
"""
import os, re, sys, csv, json, time, shutil, sqlite3, glob

sys.path.insert(0, r'E:\jin\netclass')
sys.path.insert(0, r'E:\jin\netclass\tools')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P
import origcheck as OC
import dedupe as DD
import pick_rules as PR

import _d7b_run as R          # 复用七下的剥段/合并逻辑；它会把 P.MEDIA_DIR 指向 _d7b_media
MEDIA = P.MEDIA_DIR
DB = r'E:\jin\netclass\data\app.db'
DST_MEDIA = r'E:\jin\netclass\data\media'
F = sorted(glob.glob(r'E:\jin\netclass\data\export\D7B_七下数学_*.csv'))[-1]
APPLY = '--apply' in sys.argv
LIMIT = 0
if '--limit' in sys.argv:
    LIMIT = int(sys.argv[sys.argv.index('--limit') + 1])

EDITION = [('青岛版新教材', '青岛版'), ('北师大版', '北师版'), ('北师大', '北师版'), ('人教', '人教'),
           ('北师', '北师版'), ('沪教', '沪教版'), ('沪科', '沪科版'), ('华师', '华师版'),
           ('湘教', '湘教版'), ('浙教', '浙教版'), ('苏科', '苏科版'), ('青岛', '青岛版'),
           ('冀教', '冀教版'), ('北京', '北京版'), ('鲁教', '鲁教版')]

rows = [r for r in csv.DictReader(open(F, encoding='utf-8-sig'))
        if r['kind'] == 'paper' and r['verdict'] == '可入库']
if LIMIT:
    rows = rows[:LIMIT]
print('待入库卷 %d，模式 %s' % (len(rows), 'APPLY' if APPLY else 'DRY'))

# 同目录答案文件
dirs = {}
for r in rows:
    dirs.setdefault(os.path.dirname(r['path']), []).append(r['path'])
amap_files = {}
for d in dirs:
    for f in os.listdir(d):
        if not f.lower().endswith(('.pdf', '.docx', '.doc')):
            continue
        nm = os.path.splitext(f)[0]
        if R.kind_of(nm) == 'answer':
            amap_files.setdefault((d, R.core_of(nm)), []).append(os.path.join(d, f))


def guess_meta(name, path):
    ed = ''
    for k, v in EDITION:
        if ('【%s】' % k) in name or k in name[:12]:
            ed = v
            break
    exam = 1 if re.search(r'月考|期中|期末|模拟', name) else 0
    cat = '专项训练' if re.search(r'专题|专项|必刷|题型|分层练习', name) else '试卷'
    yr = ''
    m = re.search(r'(20\d{2})', name)
    if m:
        yr = m.group(1)
    return dict(edition=ed, is_exam=exam, category=cat, year=yr,
                size=os.path.getsize(path), mtime=int(os.path.getmtime(path)))


def move_media(old_rid, new_rid, qs):
    """把影子图搬到 data/media/<new_rid>/ 并改名，同步替换题干/解析/选项里的文件名"""
    src = os.path.join(MEDIA, str(old_rid))
    dst = os.path.join(DST_MEDIA, str(new_rid))
    ren = {}
    if os.path.isdir(src):
        os.makedirs(dst, exist_ok=True)
        for f in os.listdir(src):
            sp = os.path.join(src, f)
            if not os.path.isfile(sp):
                continue
            nn = 'd8d%d_%s' % (new_rid, f)
            shutil.copy2(sp, os.path.join(dst, nn))
            ren[f] = nn
    if not ren:
        return 0
    pat = re.compile('|'.join(re.escape(k) for k in sorted(ren, key=len, reverse=True)))

    def sub(m):
        return ren[m.group(0)]

    for q in qs:
        for k in ('stem', 'analysis'):
            if isinstance(q.get(k), str):
                q[k] = pat.sub(sub, q[k])
        if isinstance(q.get('answer'), str):
            q['answer'] = pat.sub(sub, q['answer'])
        for i, o in enumerate(q.get('options') or []):
            if isinstance(o, str):
                q['options'][i] = pat.sub(sub, o)
        q['images'] = [ren.get(x, x) for x in (q.get('images') or [])]
    return len(ren)


def process(idx, r):
    p = r['path']
    nm = os.path.splitext(os.path.basename(p))[0]
    has_same = int(r.get('nbank') or 0) > 0      # 库内有同名卷 → 同名异卷，加后缀区分
    newname = nm + '（新增·七下）' if has_same else nm
    shadow = -800000 - idx
    rr = {'id': shadow, 'path': p, 'name': os.path.basename(p),
          'ext': os.path.splitext(p)[1].lower(), 'subject': '数学', 'unit': ''}
    st, qs, msg, qual = P.parse_resource(rr)[:4]
    if qs:
        qs, _seg = R.strip_seg(qs)              # ① 剥答案段（与判定时一致）
        qs, n_dup = R.merge_dup_by_num(qs)      # ② 合并残余重复
        qs = R.order_by_num(qs)                 # ③ 按题号归位
    else:
        return dict(ok=False, why='解析 0 题', name=newname)
    # 答案
    nans_in = 0
    for q in qs:
        a = q.get('answer')
        if isinstance(a, str) and a.strip():
            sane, _w = P._ans_sane(q, a, why=True)
            if sane:
                nans_in += 1
            else:
                q['answer'] = None
    d = os.path.dirname(p)
    ap = (amap_files.get((d, R.core_of(nm))) or [None])[0]
    if ap:
        amap = R.answer_from_file(ap, '数学')[0]
        for q in qs:
            if isinstance(q.get('answer'), str) and q['answer'].strip():
                continue
            k = q.get('_num')
            if k is None or k not in amap:
                continue
            sane, _w = P._ans_sane(q, amap[k], why=True)
            if sane:
                q['answer'] = amap[k]
    nans = sum(1 for q in qs if isinstance(q.get('answer'), str) and q['answer'].strip())
    # 原卷对照（写回每题 _cov）
    try:
        pairs, verdict = OC.check_file(p, qs, subsup=False)
    except Exception:
        pairs, verdict = [], 'err'
    covmap = {s: c for s, _n, c in pairs}
    for q in qs:
        q['_cov'] = covmap.get(q['seq'])
    hit = sum(1 for _s, _n, c in pairs if c >= OC.MINCOV)
    cov = hit / max(1, len(pairs)) * 100
    # 查重
    con0 = sqlite3.connect(DB, timeout=60)
    con0.row_factory = sqlite3.Row
    dups = DD.check_questions(con0, qs)
    dupseq = {d['seq'] for d in dups}
    meta = guess_meta(nm, p)
    book = dict(name=newname, nq=len(qs), nans=nans, cov=round(cov), dupn=len(dups),
                st=st, npages=r['npages'], meta=meta, msg=(msg or '')[:70])

    if not APPLY:
        con0.close()
        return dict(ok=True, **book)

    # ---- 写库（整卷一个事务）----
    con = sqlite3.connect(DB, timeout=90, isolation_level=None)
    con.row_factory = sqlite3.Row
    con.execute('BEGIN IMMEDIATE')
    try:
        n_img = move_media(shadow, 900000 + idx, qs)   # 先占位真实 rid，稍后改为实际 id
        dup_rid = con0.execute("SELECT id FROM resources WHERE name=? LIMIT 1", (nm,)).fetchone()
        cur = con.execute(
            'INSERT INTO resources(path,name,ext,size,mtime,stage,grade,subject,category,edition,unit,year,'
            'is_exam,parse_status,question_count,answer_count,text_len,parse_msg,dup_of,quality,is_calc,src_noans,is_answer_key)'
            ' VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
            (p, newname, os.path.splitext(p)[1].lower(), meta['size'], meta['mtime'],
             '初中', '七年级', '数学', meta['category'], meta['edition'], '', meta['year'],
             meta['is_exam'], 'parsed', 0, 0, 0, book['msg'],
             str(dup_rid['id']) if dup_rid else None, qual, 0, 0, 0))
        rid = cur.lastrowid
        # 图目录改名到真实 rid
        tmp = os.path.join(DST_MEDIA, str(900000 + idx))
        real = os.path.join(DST_MEDIA, str(rid))
        ren2 = {}
        if os.path.isdir(tmp):
            os.makedirs(real, exist_ok=True)
            for f in os.listdir(tmp):
                sp = os.path.join(tmp, f)
                nn = f.replace('d8d%d_' % (900000 + idx), 'd8d%d_' % rid, 1)
                if os.path.isfile(sp):
                    shutil.move(sp, os.path.join(real, nn))
                    ren2[f] = nn
            shutil.rmtree(tmp, ignore_errors=True)
        if ren2:
            pat = re.compile('|'.join(re.escape(k) for k in sorted(ren2, key=len, reverse=True)))
            for q in qs:
                for k in ('stem', 'analysis', 'answer'):
                    if isinstance(q.get(k), str):
                        q[k] = pat.sub(lambda m: ren2[m.group(0)], q[k])
                for i, o in enumerate(q.get('options') or []):
                    if isinstance(o, str):
                        q['options'][i] = pat.sub(lambda m: ren2[m.group(0)], o)
                q['images'] = [ren2.get(x, x) for x in (q.get('images') or [])]
        qids = []
        for q in qs:
            src = q.get('_num') if isinstance(q.get('_num'), int) else q['seq']
            c = con.execute(
                'INSERT INTO questions(resource_id,seq,src_seq,qtype,stem,options,answer,analysis,points,score,'
                'difficulty,images,has_answer) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (rid, q['seq'], src, q.get('qtype') or 'fill', q.get('stem') or '',
                 json.dumps(q.get('options') or [], ensure_ascii=False),
                 q.get('answer'), q.get('analysis') or '',
                 json.dumps(q.get('points') or [], ensure_ascii=False),
                 q.get('score') or 0, '中',
                 json.dumps(q.get('images') or [], ensure_ascii=False),
                 1 if (isinstance(q.get('answer'), str) and q['answer'].strip()) else 0))
            qids.append(c.lastrowid)
        DD.register_many(con, [(i, q.get('stem'), q.get('options'), q.get('qtype'))
                               for i, q in zip(qids, qs)])
        con.execute('UPDATE resources SET question_count=?, answer_count=? WHERE id=?',
                    (len(qs), nans, rid))
        # pickable 统一算，再把重复题/低对照题踢出池
        con.execute('UPDATE questions SET pickable = CASE WHEN (%s) THEN 1 ELSE 0 END '
                    'FROM resources AS r WHERE questions.resource_id=r.id AND questions.resource_id=?'
                    % PR.cond('questions', 'r.subject'), (rid,))
        tn = time.strftime('%Y-%m-%d %H:%M:%S')
        flags = []
        for i, q in zip(qids, qs):
            if q['seq'] in dupseq:
                con.execute('UPDATE questions SET pickable=0 WHERE id=?', (i,))
                flags.append((i, rid, 'dup_in_bank', 1, '题干+选项指纹与库内已有题重复，卷内保留不抽', tn, 'd8d'))
            if q.get('_cov') is not None and q['_cov'] < OC.MINCOV:
                con.execute('UPDATE questions SET pickable=0 WHERE id=?', (i,))
                flags.append((i, rid, 'orig_unverified', 1,
                              '原卷对照覆盖率 %.2f（卷面题号 %s）' % (q['_cov'], q.get('_paper_no')), tn, 'orig'))
        if flags:
            con.executemany('INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source)'
                            ' VALUES(?,?,?,?,?,?,?) ON CONFLICT(qid,flag) DO UPDATE SET active=1',
                            flags)
        con.execute('COMMIT')
    except Exception as e:
        con.execute('ROLLBACK')
        con.close()
        con0.close()
        return dict(ok=False, why='写库失败:%s' % e, name=newname)
    con.close()
    try:
        c2 = sqlite3.connect(DB, timeout=90)
        c2.row_factory = sqlite3.Row
        import quality_gate as QG
        QG.apply(c2, rid, source='gate')
        import diffscore as DS
        DS.apply_rid(c2, rid)
        c2.commit()
        c2.close()
    except Exception as e:
        print('  [post] 卷%d 后处理异常（已入库，仅质检/打星未跑）：%s' % (rid, e))
    con0.close()
    return dict(ok=True, rid=rid, qids=len(qids), img=n_img, **book)


res = []
t0 = time.time()
for i, r in enumerate(rows, 1):
    try:
        x = process(i, r)
    except Exception as e:
        import traceback
        traceback.print_exc()
        x = dict(ok=False, why='异常:%s' % e, name=r['name'])
    x['src'] = r['path']
    x['same'] = '同名异卷' if int(r.get('nbank') or 0) > 0 else '库内无同名'
    res.append(x)
    print('[%2d] %s %-44s nq=%-3s ans=%-3s cov=%-3s dup=%-2s %s' % (
        i, 'OK ' if x['ok'] else 'FAIL', x['name'][:42], x.get('nq', '-'), x.get('nans', '-'),
        x.get('cov', '-'), x.get('dupn', '-'), x.get('why', '')[:30]))

okr = [x for x in res if x['ok']]
print('\n完成 %d/%d 卷，题 %d，答案 %d，重复题 %d，耗时 %.0fs' % (
    len(okr), len(res), sum(x['nq'] for x in okr), sum(x['nans'] for x in okr),
    sum(x['dupn'] for x in okr), time.time() - t0))

ts = time.strftime('%Y%m%d_%H%M%S')
bp = r'E:\jin\netclass\data\backup\D8D_入库_%s.json' % ts
json.dump(dict(mode='apply' if APPLY else 'dry', ts=ts, rows=res),
          open(bp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('备份 ->', bp)
