# -*- coding: utf-8 -*-
"""原地文本刷新：只把库里"裸数字"改回上标，题数/id/答案一律不动
证据：同卷新抽取文本里确实存在该处上标写法（同文档格式已确认）
用法：python tools/_d9f_refresh.py <csv> [apply]
"""
import os, re, sys, csv, json, sqlite3, shutil, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import textkit

CSV = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'data', 'export', 'D9E_200卷对照汇总.csv')
APPLY = len(sys.argv) > 2 and sys.argv[2] == 'apply'
IMG = re.compile(r'【IMG:[^】]*】')
IMG2 = re.compile(r'(【IMG:[^】]*】)')
SUPMAP = str.maketrans('0123456789', '\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079')
SUBMAP = str.maketrans('0123456789', '\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089')

con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
rids = []
for r in csv.DictReader(open(CSV, encoding='utf-8-sig')):
    if r.get('rid') and r.get('verdict'):
        rids.append(int(r['rid']))
rids = rids[:200]
print('卷', len(rids), 'apply' if APPLY else 'dry')

TMP = os.path.join(BASE, 'data', 'export', '_d9f_tmp')
changed_卷, stat = 0, collections.Counter()
bak, samples = [], []
for rid in rids:
    row = cur.execute("SELECT path FROM resources WHERE id=?", (rid,)).fetchone()
    if not row or not os.path.exists(row[0]):
        continue
    md = os.path.join(TMP, str(rid))
    shutil.rmtree(md, ignore_errors=True); os.makedirs(md, exist_ok=True)
    try:
        lines, _ = textkit.extract_text_lines(row[0], md, 'p%d' % rid)
    except Exception:
        shutil.rmtree(md, ignore_errors=True); continue
    shutil.rmtree(md, ignore_errors=True)
    newt = ''.join(IMG.sub('', x) for x in lines)
    # 新文本里出现过的「字母+上标数字」「数字+上标数字」组合
    sup_pairs = set(m.group(0) for m in re.finditer(r'[A-Za-z\u4e00-\u9fa5]\u00b2|\u00b3', newt))
    sup_ctx = set()
    for m in re.finditer(r'(.)([\u00b2\u00b3\u2074-\u2079])', newt):
        sup_ctx.add((m.group(1), m.group(2)))

    qs = cur.execute("SELECT id,stem,options,analysis FROM questions WHERE resource_id=?", (rid,)).fetchall()
    for qid, stem, opts, ana in qs:
        upd = {}
        for field, val in (('stem', stem), ('analysis', ana)):
            if not val:
                continue
            plain = IMG.sub('', val)
            cnt = [0]
            parts = IMG2.split(val)

            def rep(m):
                base, dig = m.group(1), m.group(2)
                # 只动平方/立方；单大写字母后跟数字多是几何点标记（A1），不碰；
                # 但两个大写字母连写（BD2、AB2）是线段平方，要改
                if dig not in ('2', '3'):
                    return m.group(0)
                if base.isupper():
                    j = m.start() - 1
                    while j >= 0 and parts[i][j] in ' \u3000':
                        j -= 1
                    if j < 0 or not parts[i][j].isupper():
                        return m.group(0)
                uni = dig.translate(SUPMAP)
                if (base, uni) in sup_ctx:
                    cnt[0] += 1
                    return base + uni
                return m.group(0)
            rebuilt = []
            for i, p in enumerate(parts):
                if i % 2 == 0:
                    rebuilt.append(re.sub(r'([A-Za-z])([0-9]{1,2})(?![0-9])', rep, p))
                else:
                    rebuilt.append(p)
            if cnt[0]:
                upd[field] = ''.join(rebuilt)
                stat[field] += cnt[0]
        if upd:
            bak.append({'id': qid, 'stem': stem, 'options': opts, 'analysis': ana})
            if len(samples) < 12:
                samples.append((qid, rid, (upd.get('stem') or stem)[:90]))
            if APPLY:
                cols = ', '.join('%s=?' % k for k in upd)
                cur.execute('UPDATE questions SET %s WHERE id=?' % cols, list(upd.values()) + [qid])
            changed_卷 += 1
    if APPLY:
        con.commit()

print('改动题数', changed_卷, '替换处', dict(stat))
if samples:
    print('\n样例：')
    for s in samples:
        print('  #%-9s rid=%-6s %s' % s)
if APPLY:
    import datetime
    bp = os.path.join(BASE, 'data', 'backup', 'D9F_refresh_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    json.dump(bak, open(bp, 'w', encoding='utf-8'), ensure_ascii=False)
    print('备份', bp, len(bak), '条')
con.close()
