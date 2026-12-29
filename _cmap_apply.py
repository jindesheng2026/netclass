# -*- coding: utf-8 -*-
u"""乱码卷字段级回写：重抽解析 -> 与库内旧题对齐 -> 只换 stem/options/answer，id 不动
用法: python _cmap_apply.py --dry 739754 27066   (--apply 写库)
"""
import sqlite3, sys, re, difflib, time, json
sys.stdout.reconfigure(encoding='utf-8')
import db, parse_v2, ingest

FFFD = u'\ufffd'
SKIP = re.compile(u'[\\s，。、；：？！（）()【】\\[\\]．.…·“”"\'|]+')
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
DRY = '--dry' in sys.argv
vols = [int(x) for x in sys.argv[1:] if x.isdigit()]


def skel(s):
    return SKIP.sub('', s or '')


def parse_only(rid):
    cap = {}
    orig = ingest.save_questions

    def fake(*a, **k):
        cap['qs'] = a[1] if len(a) > 1 else k.get('qs')
        return None
    ingest.save_questions = fake
    try:
        res = parse_v2.parse_paper(rid)
    except Exception as ex:
        return [], {'ok': False, 'msg': str(ex)[:80]}
    finally:
        ingest.save_questions = orig
    return cap.get('qs') or [], res


c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
c.execute('CREATE TABLE IF NOT EXISTS _cmap_field_bak(qid INT PRIMARY KEY, rid INT, payload TEXT, at TEXT)')
now = time.strftime('%Y-%m-%d %H:%M')
st = {'vol': 0, 'hit': 0, 'skip': 0}

for rid in vols:
    r = c.execute('SELECT name,subject FROM resources WHERE id=?', (rid,)).fetchone()
    old = c.execute('SELECT id,seq,stem,options,answer,has_answer,qtype FROM questions WHERE resource_id=? AND pickable=1 ORDER BY seq', (rid,)).fetchall()
    new, res = parse_only(rid)
    print('=' * 72)
    print(u'卷 %s %s 旧在池 %d 新解析 %d %s' % (rid, (r['name'] or '')[:36], len(old), len(new),
                                          {k: res.get(k) for k in ('ok', 'count', 'answers')}))
    st['vol'] += 1
    # 对齐：seq 优先（题数一致），否则骨架贪心
    pair = []
    if new and len(new) == len(old):
        pair = [(o, n) for o, n in zip(old, new)]
    elif new:
        used = set()
        for o in old:
            osk = skel(o['stem'])
            best, bi, br = None, None, 0.0
            for i, n in enumerate(new):
                if i in used or FFFD in (n.get('stem') or ''):
                    continue
                nsk = skel(n.get('stem'))
                if not nsk:
                    continue
                rr = difflib.SequenceMatcher(None, osk, nsk).ratio()
                if rr > br:
                    best, bi, br = n, i, rr
            if best is not None and br >= 0.85:
                used.add(bi)
                pair.append((o, best))
            else:
                st['skip'] += 1
    for o, n in pair:
        ns = n.get('stem') or ''
        oldsk = skel(o['stem'])
        if FFFD in ns or len(skel(ns)) < len(oldsk) * 0.88:
            st['skip'] += 1
            continue
        # 旧图标记必须保留
        miss = [m for m in IMG.findall(o['stem'] or '') if m not in ns]
        if miss:
            ns = ns.rstrip() + u' ' + u' '.join(miss)
        # 页眉页脚残留：单独成行的「页」「第N页 共M页」
        ns = re.sub(u'\\n\\s*(?:第\\s*\\d+\\s*页\\s*(?:共\\s*\\d+\\s*页)?|页)\\s*\\n', u'\\n', ns)
        ns = re.sub(u'\\n\\s*(?:第\\s*\\d+\\s*页\\s*(?:共\\s*\\d+\\s*页)?|页)\\s*$', u'', ns)
        nopt = json.dumps(n.get('options') or [], ensure_ascii=False
                          ) if isinstance(n.get('options'), list) else (n.get('options') or '')
        st['hit'] += 1
        print(u'  题%s seq=%s' % (o['id'], o['seq']))
        print(u'    旧: %r' % (o['stem'] or '')[:100])
        print(u'    新: %r' % ns[:100])
        if not DRY:
            c.execute('INSERT OR REPLACE INTO _cmap_field_bak VALUES(?,?,?,?)',
                      (o['id'], rid, json.dumps(dict(o), ensure_ascii=False), now))
            c.execute('UPDATE questions SET stem=?,options=?,answer=?,has_answer=?,qtype=? WHERE id=?',
                      (ns, nopt, n.get('answer') or '', 1 if n.get('has_answer') else 0,
                       n.get('qtype') or o['qtype'], o['id']))
    if not DRY:
        c.commit()
print()
print(u'卷%d 回写%d 跳过%d' % (st['vol'], st['hit'], st['skip']))
