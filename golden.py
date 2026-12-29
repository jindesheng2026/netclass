# -*- coding: utf-8 -*-
"""Golden 回归集（D401）

解决的问题：每次改 parser / textkit / 批量清洗脚本，只能抽看几条，改 A 伤 B
要等老师在使用中碰到才发现。这里把「已人工核对过的东西」冻结下来，让每次
改动在**上线前**就能被自动比对。

两层：

1. truth（真值层）
   老师报过、逐字对照原卷修好的题。stem / answer / analysis 是硬真值，
   任何重解析或清洗脚本把它改掉，都是错——不商量。数量少，但分量最重。

2. base（基线层）
   全库卷级快照：每卷的题数 + 所有题 stem/answer/analysis 的合并 hash。
   用途不是判对错，而是发现「未预期的大面积变化」——某个脚本一跑就把
   几千卷动了，hash 会立刻暴露，不必等用户报题。

用法：
    python golden.py seed            把 data/golden/truth_seed.json 里的题冻结成真值
    python golden.py snapshot        全库拍基线（写 golden_base）
    python golden.py check           真值 + 基线双校验，有差异退出码 1
    python golden.py check --rid 739072   只看某卷：库里现状 vs 当前引擎重解析
    python golden.py status          查看 truth / base 的规模与引擎版本

判读：退出码 0 = 通过，可上线；1 = 有差异，禁止上线，先看清单。
"""
import hashlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db
import engines

HERE = os.path.dirname(os.path.abspath(__file__))
GOLDEN_DIR = os.path.join(HERE, 'data', 'golden')


# ---------------- 建表 ----------------
def ensure():
    with db.db() as conn:
        conn.execute('PRAGMA busy_timeout=900000')
        conn.execute('''CREATE TABLE IF NOT EXISTS golden_truth(
            qid INTEGER PRIMARY KEY,
            rid INTEGER,
            engine TEXT,
            stem TEXT, answer TEXT, analysis TEXT,
            note TEXT,
            taken_at TEXT)''')
        conn.execute('''CREATE TABLE IF NOT EXISTS golden_base(
            rid INTEGER PRIMARY KEY,
            q_count INTEGER,
            q_hash TEXT,
            engine TEXT,
            taken_at TEXT)''')
        conn.commit()


# ---------------- 指纹 ----------------
def _h(s):
    return hashlib.sha1((s or '').encode('utf-8')).hexdigest()[:16]


def _q_finger(q):
    """一道题的指纹：只认内容，不认 id / seq（重编号不该算变化）"""
    return _h('%s|%s|%s' % (q.get('stem') or '', q.get('answer') or '', q.get('analysis') or ''))


def _vol_hash(rows):
    parts = sorted(_q_finger(q) for q in rows)
    return _h('::'.join(parts)), len(parts)


# ---------------- truth --------------
def seed(path=None):
    """从 JSON 冻结真值：{"items":[{"qid":..,"note":".."}, ...]}"""
    ensure()
    path = path or os.path.join(GOLDEN_DIR, 'truth_seed.json')
    payload = json.load(open(path, encoding='utf-8'))
    items = payload.get('items') or []
    ver = engines.fingerprint()
    n = 0
    with db.db() as conn:
        conn.execute('PRAGMA busy_timeout=900000')
        for it in items:
            qid = it['qid']
            q = conn.execute('SELECT resource_id,stem,answer,analysis FROM questions WHERE id=?',
                             (qid,)).fetchone()
            if not q:
                print('  跳过 %s：库里没有这道题' % qid)
                continue
            conn.execute('REPLACE INTO golden_truth(qid,rid,engine,stem,answer,analysis,note,taken_at)'
                         ' VALUES(?,?,?,?,?,?,?,?)',
                         (qid, q[0], ver, q[1] or '', q[2] or '', q[3] or '',
                          it.get('note') or '', time.strftime('%Y-%m-%d %H:%M:%S')))
            n += 1
        conn.commit()
    print('真值冻结 %d 题（引擎 %s）' % (n, ver))
    return n


def check_truth(verbose=True):
    """逐题比对真值。返回 (通过数, 差异列表)"""
    ensure()
    bad = []
    ok = 0
    with db.db() as conn:
        conn.execute('PRAGMA busy_timeout=900000')
        rows = conn.execute('SELECT qid,rid,stem,answer,analysis,note FROM golden_truth').fetchall()
        for qid, rid, stem, ans, anl, note in rows:
            q = conn.execute('SELECT stem,answer,analysis FROM questions WHERE id=?', (qid,)).fetchone()
            if not q:
                bad.append((qid, rid, '题目已从库里消失', note))
                continue
            diffs = []
            if (q[0] or '') != (stem or ''):
                diffs.append('stem')
            if (q[1] or '') != (ans or ''):
                diffs.append('answer')
            if (q[2] or '') != (anl or ''):
                diffs.append('analysis')
            if diffs:
                bad.append((qid, rid, '/'.join(diffs) + ' 与真值不同', note))
            else:
                ok += 1
    if verbose:
        print('真值校验：%d 通过，%d 失败' % (ok, len(bad)))
        for qid, rid, why, note in bad[:60]:
            print('  ✗ #%s (卷%s) %s   %s' % (qid, rid, why, note or ''))
        if len(bad) > 60:
            print('  ... 另有 %d 条' % (len(bad) - 60))
    return ok, bad


# ---------------- base ----------------
VOL_SQL = """
SELECT resource_id AS rid,
       COUNT(*) AS n,
       SUM(LENGTH(COALESCE(stem,''))+LENGTH(COALESCE(answer,''))+LENGTH(COALESCE(analysis,''))) AS tot,
       GROUP_CONCAT(LENGTH(COALESCE(stem,''))||':'||LENGTH(COALESCE(answer,''))
                    ||':'||LENGTH(COALESCE(analysis,''))||':'||COALESCE(qtype,''), '|') AS sig
  FROM questions WHERE pickable=1 GROUP BY resource_id
"""


def _vol_rows():
    """一条 SQL 出全部卷的卷级签名，避免逐卷 N 次查询（49,734 次查询要跑十几分钟）"""
    rows = db.qall(VOL_SQL)
    out = {}
    for r in rows:
        out[r['rid']] = (r['n'], r['tot'], _h(r['sig']))
    return out


def snapshot(verbose=True):
    """全库拍基线（卷级长度签名，一条 SQL 完成）"""
    ensure()
    ver = engines.fingerprint()
    vols = _vol_rows()
    with db.db() as conn:
        conn.execute('PRAGMA busy_timeout=900000')
        for rid, (n, tot, h) in vols.items():
            conn.execute('REPLACE INTO golden_base(rid,q_count,q_hash,engine,taken_at) VALUES(?,?,?,?,?)',
                         (rid, n, h, ver, time.strftime('%Y-%m-%d %H:%M:%S')))
        # 卷内已无在池题（整卷出池）时，基线同样不该留这一卷，否则 check 永远报 n→0
        stale = [r[0] for r in conn.execute('SELECT rid FROM golden_base').fetchall() if r[0] not in vols]
        if stale:
            conn.executemany('DELETE FROM golden_base WHERE rid=?', [(r,) for r in stale])
            os.makedirs(GOLDEN_DIR, exist_ok=True)
            p = os.path.join(GOLDEN_DIR, 'base_pruned.jsonl')
            with open(p, 'a', encoding='utf-8') as fh:
                for r in stale:
                    fh.write(json.dumps({'rid': r, 'at': time.strftime('%Y-%m-%d %H:%M:%S')}, ensure_ascii=False) + '\n')
            print('  清出整卷出池的基线卷 %d（记录 %s）' % (len(stale), p))
        conn.commit()
    print('基线快照 %d 卷（引擎 %s）' % (len(vols), ver))
    return len(vols)


def check_base(verbose=True, limit=80):
    """对比基线：找出被改动过的卷"""
    ensure()
    vols = _vol_rows()
    changed = []
    with db.db() as conn:
        conn.execute('PRAGMA busy_timeout=900000')
        bases = conn.execute('SELECT rid,q_count,q_hash,engine FROM golden_base').fetchall()
    for rid, oldn, oldh, oldver in bases:
        cur = vols.get(rid)
        if not cur:
            changed.append((rid, oldn, 0, oldh, '', oldver))
        elif cur[2] != oldh:
            changed.append((rid, oldn, cur[0], oldh, cur[2], oldver))
    n_new = len([x for x in vols if x not in set(r[0] for r in bases)])
    if verbose:
        print('基线校验：%d 卷有基线，其中 %d 卷内容发生变化，%d 卷是新增（无基线）'
              % (len(bases), len(changed), n_new))
        for rid, on, nn, oh, nh, ov in changed[:limit]:
            print('  卷%-8s 题数 %s→%s  基线引擎 %s' % (rid, on, nn, ov))
        if len(changed) > limit:
            print('  ... 另有 %d 卷' % (len(changed) - limit))
    return changed


# ---------------- 单卷差异（重解析前后用） -------------
def diff_rid(rid, verbose=True):
    """库里现状 vs 当前引擎重解析：逐题列出差异。用于重解析前先看清会改什么。"""
    import textkit
    import parser
    r = db.q1('SELECT id,name,path,subject,grade,ext FROM resources WHERE id=?', (rid,))
    if not r:
        print('卷不存在')
        return
    lines, _imgs = textkit.extract_text_lines(r['path'], media_dir=None, prefix='p%d' % rid)
    lines = parser.clean_lines(lines)
    qs = parser.parse_lines(lines, unit_hint=r.get('grade') or '', subject=r.get('subject') or '',
                            keep_num=True)
    old = db.qall('SELECT id,src_seq,seq,stem,answer,analysis FROM questions WHERE resource_id=?', (rid,))
    by_src = {}
    for q in old:
        key = q['src_seq'] if q['src_seq'] else q['seq']
        by_src[key] = q
    out = []
    for q in qs:
        k = q.get('_num')
        if k is None:
            continue
        o = by_src.get(k)
        if not o:
            out.append((k, '库里缺这道题', None, q))
            continue
        if (o['stem'] or '').strip() != (q.get('stem') or '').strip() \
                or (o['answer'] or '').strip() != (q.get('answer') or '').strip():
            out.append((k, '内容不同', o, q))
    if verbose:
        print('卷%d《%s》 库内 %d 题，重解析 %d 题，差异 %d 题'
              % (rid, (r['name'] or '')[:40], len(old), len(qs), len(out)))
        for k, why, o, n in out[:40]:
            print('\n--- 源题号 %s  %s' % (k, why))
            if o:
                print('  旧 stem:', (o['stem'] or '')[:110].replace('\n', ' / '))
                print('  新 stem:', (n.get('stem') or '')[:110].replace('\n', ' / '))
                if (o['answer'] or '') != (n.get('answer') or ''):
                    print('  旧 ans :', (o['answer'] or '')[:70])
                    print('  新 ans :', (n.get('answer') or '')[:70])
            else:
                print('  新 stem:', (n.get('stem') or '')[:110].replace('\n', ' / '))
        if len(out) > 40:
            print('\n... 另有 %d 题' % (len(out) - 40))
    return out


# ---------------- status -------------
def status():
    ensure()
    ver = engines.fingerprint()
    with db.db() as conn:
        conn.execute('PRAGMA busy_timeout=900000')
        t = conn.execute('SELECT COUNT(*) FROM golden_truth').fetchone()[0]
        b = conn.execute('SELECT COUNT(*) FROM golden_base').fetchone()[0]
        be = conn.execute('SELECT engine,COUNT(*) FROM golden_base GROUP BY engine').fetchall()
    print('当前引擎指纹：%s' % ver)
    print('真值题数      %s' % t)
    print('基线卷数      %s' % b)
    for e, n in be:
        print('   引擎 %-14s %d 卷%s' % (e, n, '  ← 与当前不同' if e != ver else ''))


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'status':
        status()
    elif a[0] == 'seed':
        seed(a[1] if len(a) > 1 else None)
    elif a[0] == 'snapshot':
        snapshot()
    elif a[0] == 'check':
        if len(a) > 2 and a[1] == '--rid':
            diff_rid(int(a[2]))
        else:
            ok, bad = check_truth()
            ch = check_base()
            print('\n结论：%s' % ('通过，可上线' if not bad and not ch else '有差异，禁止上线'))
            sys.exit(0 if (not bad and not ch) else 1)
    else:
        print(__doc__)
