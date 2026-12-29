# -*- coding: utf-8 -*-
"""全库原地刷新（只改裸数字->上标，不动题数/id/答案）
python tools/_d9f_all.py <start> <count>
断点：data/export/_d9f_progress.txt（每卷一行 rid，已处理不重复）
"""
import os, re, sys, csv, json, sqlite3, shutil, collections, datetime, time
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import textkit

START = int(sys.argv[1]) if len(sys.argv) > 1 else 0
COUNT = int(sys.argv[2]) if len(sys.argv) > 2 else 500
IMG = re.compile(r'【IMG:[^】]*】')
IMG2 = re.compile(r'(【IMG:[^】]*】)')
SUPMAP = str.maketrans('0123456789', '\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079')

con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
rows = list(csv.DictReader(open(os.path.join(BASE, 'data', 'export', 'D9C_选项指数丢失台账_20261210.csv'), encoding='utf-8-sig')))
rids = sorted(set(int(r['rid']) for r in rows if r.get('rid').isdigit()))
prog = os.path.join(BASE, 'data', 'export', '_d9f_progress.txt')
done = set()
if os.path.exists(prog):
    done = set(int(x) for x in open(prog).read().split() if x.isdigit())
batch = [r for r in rids if r not in done][:COUNT]
print('台账卷 %d，已处理 %d，本批 %d' % (len(rids), len(done), len(batch)))
TMP = os.path.join(BASE, 'data', 'export', '_d9f_tmp2')

stat = collections.Counter()
bak = []
t0 = time.time()
for n, rid in enumerate(batch, 1):
    row = cur.execute("SELECT path FROM resources WHERE id=?", (rid,)).fetchone()
    if not row or not os.path.exists(row[0]):
        open(prog, 'a').write('%d\n' % rid); continue
    md = os.path.join(TMP, str(rid))
    shutil.rmtree(md, ignore_errors=True); os.makedirs(md, exist_ok=True)
    try:
        lines, _ = textkit.extract_text_lines(row[0], md, 'p%d' % rid)
    except Exception as e:
        shutil.rmtree(md, ignore_errors=True)
        open(prog, 'a').write('%d\n' % rid)
        print('skip', rid, str(e)[:60], flush=True); continue
    shutil.rmtree(md, ignore_errors=True)
    newt = ''.join(IMG.sub('', x) for x in lines)
    sup_ctx = set((m.group(1), m.group(2)) for m in re.finditer(r'(.)([\u00b2\u00b3\u2074-\u2079])', newt))

    qs = cur.execute("SELECT id,stem,options,analysis FROM questions WHERE resource_id=?", (rid,)).fetchall()
    for qid, stem, opts, ana in qs:
        upd = {}

        def fix(text, allow_upper=False):
            if not text:
                return text, 0
            cnt = [0]
            parts = IMG2.split(text)
            ii = [0]

            def rep(m):
                b, d = m.group(1), m.group(2)
                if d not in ('2', '3'):
                    return m.group(0)
                if b.isupper():
                    j = m.start() - 1
                    while j >= 0 and parts[ii[0]][j] in ' \u3000':
                        j -= 1
                    if j < 0 or not parts[ii[0]][j].isupper():
                        return m.group(0)
                u = d.translate(SUPMAP)
                if (b, u) in sup_ctx:
                    cnt[0] += 1
                    return b + u
                return m.group(0)
            ii = [0]
            out = []
            for k, p in enumerate(parts):
                ii[0] = k
                out.append(re.sub(r'([A-Za-z])([0-9]{1,2})(?![0-9])', rep, p) if k % 2 == 0 else p)
            return ''.join(out), cnt[0]
        for f, v in (('stem', stem), ('analysis', ana)):
            nv, c = fix(v)
            if c:
                upd[f] = nv; stat[f] += c
        if opts:
            try:
                ol = json.loads(opts)
            except Exception:
                ol = None
            if isinstance(ol, list):
                nl, tot = [], 0
                for o in ol:
                    nv, c = fix(o or '')
                    nl.append(nv); tot += c
                if tot:
                    upd['options'] = json.dumps(nl, ensure_ascii=False); stat['options'] += tot
        if upd:
            bak.append({'id': qid, 'stem': stem, 'options': opts, 'analysis': ana})
            cur.execute('UPDATE questions SET %s WHERE id=?' % ', '.join('%s=?' % k for k in upd),
                        list(upd.values()) + [qid])
    con.commit()
    open(prog, 'a').write('%d\n' % rid)
    if n % 50 == 0:
        print('进度 %d/%d 题改动%d 处%s %.0fs' % (n, len(batch), len(bak), dict(stat), time.time() - t0), flush=True)

bp = os.path.join(BASE, 'data', 'backup', 'D9F_all_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
json.dump(bak, open(bp, 'w', encoding='utf-8'), ensure_ascii=False)
print('本批完成：卷%d 题%d 替换%s' % (len(batch), len(bak), dict(stat)))
print('备份', bp)
con.close()
