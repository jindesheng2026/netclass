# -*- coding: utf-8 -*-
"""分批重解：对指定卷重解析，按原卷题号(src_seq)原地更新题干/选项/答案/解析，不删题不换 id。
题号集合不一致、或 IMG 引用集合变了的卷/题，一律跳过并记台账。
用法: python _absorb_apply.py dry 500 | python _absorb_apply.py run 500 [--seed 5]"""
import sys, re, os, json, time, csv, sqlite3, random, difflib
sys.path.insert(0, r'E:\jin\netclass')
import db, ingest, parser

IMG = re.compile(u'【(?:IMG|FIG)[₀-₉]*[:：]([^】]+)】')
SUB = re.compile(u'[\\u2080-\\u2089]')
SUP = re.compile(u'[\\u00b2\\u00b3\\u00b9\\u2070\\u2074-\\u2079\\u207a-\\u207f]')
SIM_MIN = 0.80
MEDIA = r'E:\jin\netclass\data\media'

def imgs_of(s):
    return set(IMG.findall(s or ''))

def _norm(t):
    return re.sub(u'[\\s\\u3000]+', '', t or '')

def _sig_old(o):
    return _norm(o['stem']) + '|' + _norm(o['options'] or '[]')[:60]

def _sig_new(q):
    return _norm(q.get('stem') or '') + '|' + _norm(json.dumps(q.get('options') or [], ensure_ascii=False))[:60]

def _sim(a, b):
    if not a or not b:
        return 0.0
    if len(a) < 10 or len(b) < 10:
        return 1.0 if a == b else 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()


HAN_LET = re.compile(u'[\\u4e00-\\u9fff][A-Za-z][\\u4e00-\\u9fff]')


def _dup_insert(old, new):
    """新文本「多出来的每一段」都已经在旧文本里出现过 —— 碎片被原样重复贴了一遍"""
    a, b = _norm(old), _norm(new)
    if len(a) < 6 or len(b) < 6:
        return False
    sm = difflib.SequenceMatcher(None, a, b)
    adds = [b[j1:j2] for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag == 'insert']
    adds = [x for x in adds if x]
    if not adds:
        return False
    return all(len(x) >= 2 and x in a for x in adds)

def pick_rids(n, seed):
    if '--rid' in sys.argv:
        raw = sys.argv[sys.argv.index('--rid') + 1]
        return [int(x) for x in raw.split(',') if x.strip().isdigit()]
    conn = sqlite3.connect(r'E:\jin\netclass\data\app.db'); conn.execute('PRAGMA busy_timeout=300000')
    allr = [r[0] for r in conn.execute(
        "select id from resources where subject='数学' and parse_status='parsed' and question_count>0")]
    hit = json.load(open(r'E:\jin\netclass\data\export\_rows_expand_det.json', encoding='utf-8'))
    hitset = sorted(set(d['rid'] for d in hit))
    random.seed(seed)
    rest = random.sample([x for x in allr if x not in hitset], max(0, n - len(hitset)))
    return (hitset + rest)[:n]

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    seed = 5
    if '--seed' in sys.argv:
        seed = int(sys.argv[sys.argv.index('--seed') + 1])
    rids = pick_rids(n, seed)
    print('卷数', len(rids), '模式', mode)
    if mode == 'run':
        with db.db() as conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS _absorb_bak(
                qid INTEGER PRIMARY KEY, rid INTEGER, stem TEXT, options TEXT, answer TEXT, analysis TEXT,
                ts TEXT)''')
    rows = []
    det = []
    ok_vol = 0; skip_vol = 0; upd_q = 0; skip_q = 0
    t0 = time.time()
    for i, rid in enumerate(rids):
        r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
        if not r:
            continue
        try:
            r = ingest._stage_gate(r)
            os.environ['PARSE_ABSORB'] = '1'
            status, qs, msg, quality = parser.parse_resource(r)
            # 对照解：关吸附再解一遍。若某题在两版里完全一样，说明它的变化不是吸附
            # 引起的（是 subsup/切题等其它规则漂移，可能变好也可能变坏），保守跳过。
            os.environ['PARSE_ABSORB'] = '0'
            st0, qs0, m0, g0 = parser.parse_resource(r)
            os.environ['PARSE_ABSORB'] = '1'
        except Exception as e:
            rows.append([rid, '解析失败', '', '', '', str(e)[:80]])
            skip_vol += 1
            continue
        with db.db() as _c:
            old = _c.execute('SELECT id,src_seq,stem,options,answer,analysis FROM questions WHERE resource_id=?', (rid,)).fetchall()
            old = [dict(x) for x in old]
        om = {}
        for o in old:
            k = o['src_seq'] if o['src_seq'] is not None else o['id']
            om[k] = o
        nm = {}
        for q in qs:
            k = q.get('_num') if isinstance(q.get('_num'), int) else q.get('seq')
            nm.setdefault(k, q)
        # 一对一文本互选配对：序号错位（旧解多/少伪题导致整体位移）也能正确对上
        so = [_sig_old(o) for o in old]
        sn = [_sig_new(q) for q in qs]
        if not so or not sn:
            rows.append([rid, '空卷', len(so), len(sn), '', ''])
            skip_vol += 1
            continue
        M = [[_sim(a, b) for b in sn] for a in so]
        bi = [max(range(len(sn)), key=lambda j: M[i][j]) for i in range(len(so))]
        bj = [max(range(len(so)), key=lambda i: M[i][j]) for j in range(len(sn))]
        pairs = [(i, bi[i], M[i][bi[i]]) for i in range(len(so))
                 if M[i][bi[i]] >= SIM_MIN and bj[bi[i]] == i]
        unpair = len(so) - len(pairs)
        nupd = 0; nskip = 0
        s0 = [_sig_new(q) for q in qs0]
        n0upd = 0; n0det = 0
        for i, j, sc in pairs:
            o = old[i]; q = qs[j]
            k = o['src_seq'] if o['src_seq'] is not None else o['id']
            ns = q.get('stem') or ''
            # 吸附可能把下标字符挤进图片标记（【IMG₅:xxx】），写库前统一归一化
            ns = re.sub(u'【IMG[\\u2080-\\u2089]*[:：]', u'【IMG:', ns)
            no = json.dumps(q.get('options') or [], ensure_ascii=False)
            na = q.get('answer') or ''
            nx = q.get('analysis') or ''
            same = (ns == (o['stem'] or '') and no == (o['options'] or '[]')
                    and na == (o['answer'] or '') and nx == (o['analysis'] or ''))
            if same:
                continue
            j0 = max(range(len(s0)), key=lambda z: _sim(sn[j], s0[z])) if s0 else -1
            if j0 >= 0 and _sim(sn[j], s0[j0]) >= 0.9:
                b = qs0[j0]
                if ((b.get('stem') or '') == ns
                        and json.dumps(b.get('options') or [], ensure_ascii=False) == no
                        and (b.get('answer') or '') == na
                        and (b.get('analysis') or '') == nx):
                    n0det += 1
                    continue
            # 吸附把碎片数字当成了下标（过点 B₈ / 顶点 A、B₆ / y=ax₂）：新增下标却没新增上标，判为噪声
            if (len(SUB.findall(ns)) > len(SUB.findall(o['stem'] or ''))
                    and len(SUP.findall(ns)) <= len(SUP.findall(o['stem'] or ''))):
                nskip += 1
                continue
            # 新增两个以上上标（³⁰、⁻¹ 之类），多半是碎片错当指数
            if len(SUP.findall(ns)) - len(SUP.findall(o['stem'] or '')) >= 2:
                nskip += 1
                continue
            # 单字母被插进汉字之间（「下x 列各式中」）
            if HAN_LET.search(_norm(ns)) and not HAN_LET.search(_norm(o['stem'])):
                nskip += 1
                continue
            # 碎片被重复贴一遍（「+ + 的值为（） a b ab a b ab」）
            if _dup_insert(o['stem'], ns):
                nskip += 1
                continue
            # 图引用变化：允许「新增且盘上真的有这张图」的纯增量（吸附把碎片图归位常见），
            # 缺失图/丢掉图引用一律跳过，避免题干引用不存在文件造成缺图标记。
            io_, in_ = imgs_of(o['stem']), imgs_of(ns)
            news = in_ - io_
            if (io_ - in_) or any(not os.path.exists(os.path.join(MEDIA, str(rid), x)) for x in news):
                nskip += 1
                continue
            nupd += 1
            if len(det) < 4000:
                det.append([rid, o['id'], k, round(sc, 3),
                            'Y' if ns != (o['stem'] or '') else '',
                            'Y' if no != (o['options'] or '[]') else '',
                            'Y' if na != (o['answer'] or '') else '',
                            'Y' if nx != (o['analysis'] or '') else '',
                            (o['stem'] or '')[:120], ns[:120]])
            if mode == 'run':
                with db.db() as conn:
                    conn.execute('INSERT OR REPLACE INTO _absorb_bak(qid,rid,stem,options,answer,analysis,ts) VALUES(?,?,?,?,?,?,datetime("now"))',
                                 (o['id'], rid, o['stem'], o['options'], o['answer'], o['analysis']))
                    conn.execute('UPDATE questions SET stem=?, options=?, answer=?, analysis=? WHERE id=?',
                                 (ns, no, na, nx, o['id']))
        upd_q += nupd; skip_q += nskip
        ok_vol += 1
        rows.append([rid, 'ok', nupd, nskip, len(pairs), '未配%d 非吸附%d 新题%d' % (unpair, n0det, len(qs))])
        if (i + 1) % 25 == 0:
            print('进度 %d/%d 卷 成功%d 更新题%d 跳过题%d 用时%.0fs' % (i + 1, len(rids), ok_vol, upd_q, skip_q, time.time() - t0))
    print('完成 卷 %d（跳过%d） 更新题 %d 跳过题 %d 用时 %.0fs' % (ok_vol, skip_vol, upd_q, skip_q, time.time() - t0))
    p = r'E:\jin\netclass\data\export\行切块吸附_重解台账_20261213.csv'
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rid', '结果', '更新题数', '跳过题数(IMG变)', '配对题数', '备注'])
        w.writerows(rows)
    print('->', p)
    p2 = r'E:\jin\netclass\data\export\行切块吸附_更新明细_%s_20261213.csv' % mode
    with open(p2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rid', 'qid', 'seq', '相似度', '题干变', '选项变', '答案变', '解析变', '旧题干', '新题干'])
        w.writerows(det)
    print('->', p2, len(det))

main()
