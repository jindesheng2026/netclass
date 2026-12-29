# -*- coding: utf-8 -*-
u"""乱码卷重建试点：备份 -> parse_v2 重建 -> 指标对比 -> 不合格自动回滚
用法: python _cmap_rebuild.py --dry 739760 31754     (dry=只比对不写, 默认 --apply 写库)
"""
import sqlite3, sys, json, re, time
sys.stdout.reconfigure(encoding='utf-8')
import db

CJK = re.compile(u'[\u4e00-\u9fff]')
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
BAD = re.compile(u'[\ufffd\ud800-\udfff]')
DRY = '--dry' in sys.argv
vols = [int(x) for x in sys.argv[1:] if x.isdigit()]

c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
c.execute('CREATE TABLE IF NOT EXISTS _cmap_bak_20261212(qid INT, rid INT, payload TEXT, at TEXT)')
c.execute('DELETE FROM _cmap_bak_20261212 WHERE rowid NOT IN (SELECT max(rowid) FROM _cmap_bak_20261212 GROUP BY qid)')
c.execute('CREATE UNIQUE INDEX IF NOT EXISTS _cmap_bak_uq ON _cmap_bak_20261212(qid)')
now = time.strftime('%Y-%m-%d %H:%M')


def metrics(rid):
    rows = c.execute('SELECT stem,answer,has_answer,options,qtype FROM questions WHERE resource_id=? AND pickable=1', (rid,)).fetchall()
    if not rows:
        return {'n': 0, 'cn': 0, 'bad': 0, 'ans': 0, 'opt': 0}
    return {
        'n': len(rows),
        'cn': sum(len(CJK.findall(IMG.sub('', r['stem'] or ''))) for r in rows),
        'bad': sum(len(BAD.findall(r['stem'] or '')) for r in rows),
        'ans': sum(1 for r in rows if r['has_answer']),
        'opt': sum(1 for r in rows if r['qtype'] in ('choice', 'multi') and len(r['options'] or []) >= 4),
    }


for rid in vols:
    r = c.execute('SELECT name,subject,ext FROM resources WHERE id=?', (rid,)).fetchone()
    print('=' * 72)
    print(u'卷 %s %s 学科=%s ext=%s' % (rid, (r['name'] or '')[:44], r['subject'], r['ext']))
    before = metrics(rid)
    print(u'  重建前 题%d 中文%d 乱码%d 答案%d 选项齐%d' % (before['n'], before['cn'], before['bad'], before['ans'], before['opt']))
    if DRY:
        continue
    rows = c.execute('SELECT * FROM questions WHERE resource_id=?', (rid,)).fetchall()
    for x in rows:
        c.execute('INSERT OR REPLACE INTO _cmap_bak_20261212 VALUES(?,?,?,?)',
                  (x['id'], rid, json.dumps(dict(x), ensure_ascii=False), now))
    c.commit()
    import parse_v2
    try:
        res = parse_v2.parse_paper(rid)
    except Exception as ex:
        print(u'  重建异常: %s' % str(ex)[:120]); res = {'ok': False}
    print(u'  重建返回:', {k: res.get(k) for k in ('ok', 'status', 'count', 'answers', 'dropped', 'seconds', 'msg')})
    after = metrics(rid)
    print(u'  重建后 题%d 中文%d 乱码%d 答案%d 选项齐%d' % (after['n'], after['cn'], after['bad'], after['ans'], after['opt']))
    bad_reason = None
    if after['bad'] > before['bad']:
        bad_reason = u'乱码增加了'
    elif before['cn'] and after['cn'] < before['cn'] * 0.9:
        bad_reason = u'中文字数掉>10%'
    elif before['n'] and after['n'] < before['n'] * 0.85:
        bad_reason = u'题数掉>15%'
    elif before['ans'] and after['ans'] < before['ans'] - max(1, int(before['ans'] * 0.1)):
        bad_reason = u'有答案数掉超过10%'
    if bad_reason:
        # 回滚
        c.execute('DELETE FROM questions WHERE resource_id=?', (rid,))
        bak = c.execute('SELECT qid,payload FROM _cmap_bak_20261212 WHERE rid=?', (rid,)).fetchall()
        cols = None
        for b in bak:
            d = json.loads(b['payload'])
            if cols is None:
                cols = list(d.keys())
                ph = ','.join('?' * len(cols))
            c.execute('INSERT OR REPLACE INTO questions(%s) VALUES(%s)' % (','.join(cols), ph), [d[k] for k in cols])
        c.commit()
        print(u'  → 回滚：%s（%d 条旧题已恢复）' % (bad_reason, len(bak)))
    else:
        print(u'  → 采用')
        rows2 = c.execute('SELECT seq,stem,answer,qtype FROM questions WHERE resource_id=? AND pickable=1 ORDER BY seq LIMIT 4', (rid,)).fetchall()
        for x in rows2:
            print(u'     %s. %r ans=%r' % (x['seq'], re.sub(u'\n', u'|', x['stem'] or '')[:64], (x['answer'] or '')[:10]))

print()
print(u'全库在池', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
