# -*- coding: utf-8 -*-
"""第二轮刷新（纯库内、无需抽原卷）：同题内已有同字母上标 -> 该字母的裸 2/3 视为上标
python tools/_d9f_all2.py [apply]
"""
import os, re, sys, json, sqlite3, collections, datetime
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG2 = re.compile(r'(【IMG:[^】]*】)')
SUPMAP = str.maketrans('0123456789', '\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079')
SUBC = set('\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089')
SUPC = set('\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079')
pat = re.compile(r'([A-Za-z])([0-9]{1,2})(?![0-9])')
APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
rows = cur.execute("""SELECT q.id,q.resource_id,q.stem,q.options,q.analysis FROM questions q JOIN resources r ON q.resource_id=r.id
 WHERE q.qtype='choice' AND (r.subject LIKE '%数学%' OR r.name LIKE '%数学%')""").fetchall()
stat = collections.Counter(); bak = []; chg = 0
for qid, rid, stem, opts, ana in rows:
    txt = (stem or '') + (opts or '') + (ana or '')
    up = set((m.group(1), m.group(2)) for m in re.finditer(r'(.)([\u00b2\u00b3\u2074-\u2079])', txt))
    down = set(m.group(1) for m in re.finditer(r'(.)[\u2080-\u2089]', txt))
    if not up:
        continue
    upd = {}
    for f, val in (('stem', stem), ('options', opts), ('analysis', ana)):
        if not val:
            continue
        cnt = [0]; parts = IMG2.split(val); ii = [0]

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
            if b in down:                     # 同题有同字母下标 -> 大概率是下标，不动
                stat['skip_sub_' + f] += 1
                return m.group(0)
            nxt = p[m.end()] if m.end() < len(p) else ''
            if nxt.isalpha():                 # 字母+2+字母 三元形态（a2k / x2f）：只有带系数(3a2b)才改
                k2 = m.start() - 1
                if not (k2 >= 1 and p[k2 - 1].isdigit()):
                    stat['skip_tri_' + f] += 1
                    return m.group(0)
            if (b, d.translate(SUPMAP)) in up:
                cnt[0] += 1
                return b + d.translate(SUPMAP)
            return m.group(0)
        out = []
        for k, p in enumerate(parts):
            ii[0] = k
            out.append(re.sub(r'([A-Za-z])([0-9]{1,2})(?![0-9])', rep, p) if k % 2 == 0 else p)
        nv = ''.join(out)
        if cnt[0]:
            upd[f] = nv; stat[f] += cnt[0]
            if not APPLY and len(bak) < 8:
                bak.append({'id': qid, 'f': f, 'before': val, 'after': nv})
    if upd:
        chg += 1
        if APPLY:
            bak.append({'id': qid, 'stem': stem, 'options': opts, 'analysis': ana})
            cur.execute('UPDATE questions SET %s WHERE id=?' % ', '.join('%s=?' % k for k in upd),
                        list(upd.values()) + [qid])
print('%s 可改题 %d 处%s' % ('APPLY' if APPLY else 'DRY', chg, dict(stat)))
if not APPLY:
    for b in bak:
        o, n = b['before'], b['after']
        d = [(i, o[max(0, i - 12):i + 14], n[max(0, i - 12):i + 14]) for i in range(min(len(o), len(n))) if o[i] != n[i]][:1]
        print('  #%d %s' % (b['id'], b['f']))
        for _, x, y in d:
            print('    - %s\n    + %s' % (x, y))
if APPLY:
    con.commit()
    bp = os.path.join(BASE, 'data', 'backup', 'D9F2_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    json.dump(bak, open(bp, 'w', encoding='utf-8'), ensure_ascii=False)
    print('备份', bp)
con.close()
