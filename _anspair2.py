# -*- coding: utf-8 -*-
u"""整卷无答案配对·严格版：同名核心 + 题干前缀对齐 + 答案合法性闸"""
import sqlite3, sys, os, re, json, time, argparse, collections, csv
sys.stdout.reconfigure(encoding='utf-8')
import textkit
from normalize import paper_name_key as _key

ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
ap.add_argument('--minhit', type=float, default=0.5)
a = ap.parse_args()
CJK = re.compile(u'[\u4e00-\u9fff]')
KW = (u'答案', u'解析', u'教师', u'详解', u'参考答案')
NUM = re.compile(u'(?m)^\\s*(\\d{1,2})\\s*[．.、)）]\\s*(\\S.*)')
OPT_ANS = re.compile(u'(?m)^\\s*(\\d{1,2})\\s*[．.、)）]\\s*([A-DＡ-Ｄ])(?![A-Za-z0-9])')
JUDGE = re.compile(u'(?m)^\\s*(\\d{1,2})\\s*[．.、)）]\\s*(√|×|对|错)')

c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,q.has_answer,
       r.path,r.name,r.subject,r.is_answer_key
 FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1""").fetchall()
vol = collections.OrderedDict()
for r in rows:
    vol.setdefault(r['resource_id'], []).append(dict(r))

cands = [(rid, qs) for rid, qs in vol.items() if len(qs) >= 3 and not qs[0]['is_answer_key']
         and all((not x['has_answer']) and not (x['answer'] or '').strip() for x in qs)]

def exact_sibs(path):
    """同目录里卷名核心完全一致的答案类文件"""
    d = os.path.dirname(path or '')
    me = os.path.basename(path or '')
    if not d or not me:
        return []
    key = re.sub(u'\\s', u'', _key(me))
    out = []
    try:
        names = os.listdir(d)
    except Exception:
        return []
    for fn in names:
        if fn == me:
            continue
        if os.path.splitext(fn)[1].lower() not in ('.doc', '.docx'):
            continue
        if not any(k in fn for k in KW):
            continue
        if re.sub(u'\\s', u'', _key(fn)) == key:
            out.append(os.path.join(d, fn))
    return out[:2]

def ans_from(path):
    try:
        lines, _ = textkit.extract_text_lines(path, None, 'y')
    except Exception:
        return {}
    text = u'\n'.join(lines)
    got = {}
    for m in OPT_ANS.finditer(text):
        got.setdefault(int(m.group(1)), (m.group(2).upper(), u'choice'))
    for m in JUDGE.finditer(text):
        got.setdefault(int(m.group(1)), (u'对' if m.group(2) in (u'√', u'对') else u'错', u'judge'))
    # 逐题块「N．… 【答案】…」取主观题答案
    blocks = [(m.start(), int(m.group(1))) for m in NUM.finditer(text)]
    for i, (st, n) in enumerate(blocks):
        end = blocks[i + 1][0] if i + 1 < len(blocks) else len(text)
        body = text[st:end]
        if n in got:
            continue
        m = re.search(u'(?:【答案】|答案[：:])\\s*(\\S.{0,200})', body)
        if m:
            v = m.group(1).strip()
            if u'【IMG' not in v and u'.wmf' not in v.lower():
                got[n] = (v, u'text')
    return got

def legit(v, kind, qt):
    if not v or u'【IMG' in v or u'.wmf' in v.lower():
        return False
    if kind == 'choice':
        return bool(re.match(u'^[A-D]$', v))
    if kind == 'judge':
        return v in (u'对', u'错')
    if qt in ('choice', 'multi') and not re.match(u'^[A-D]+$', v):
        return False
    return len(v) <= 200 and len(CJK.findall(v)) + len(re.findall(u'\\d', v)) >= 1

plan = []; hit_v = 0; hit_q = 0; sib_map = {}
for rid, qs in cands:
    sibs = exact_sibs(qs[0]['path'])
    sib_map[rid] = [os.path.basename(x) for x in sibs]
    if not sibs:
        plan.append((rid, qs[0]['name'], len(qs), 0, u'无同名答案文件', '')); continue
    best = None
    for sp in sibs:
        am = ans_from(sp)
        if not am:
            continue
        got = {}
        for q in qs:
            k = re.sub(u'\\s', u'', q['stem'] or u'')[:12]
            # 在答案文件里按题干前缀找题号
            for n, (v, kind) in am.items():
                pass
            got_key_n = None
            for n, (v, kind) in am.items():
                pass
        # 用答案文件的题干前缀建索引
        stems = {}
        try:
            lines, _ = textkit.extract_text_lines(sp, None, 'y')
        except Exception:
            lines = []
        text = u'\n'.join(lines)
        blk = [(m.start(), int(m.group(1)), m.group(2)) for m in NUM.finditer(text)]
        for i, (st, n, rest) in enumerate(blk):
            stems.setdefault(re.sub(u'\\s', u'', rest)[:12], n)
        for q in qs:
            k = re.sub(u'\\s', u'', q['stem'] or u'')[:12]
            if len(k) < 8:
                continue
            n = stems.get(k)
            if n is None or n not in am:
                continue
            v, kind = am[n]
            if legit(v, kind, q['qtype']):
                got[q['id']] = v
        if got and (best is None or len(got) > len(best[1])):
            best = (sp, got)
    if not best:
        plan.append((rid, qs[0]['name'], len(qs), 0, u'有文件但没配上', '')); continue
    sp, got = best
    rate = 1.0 * len(got) / len(qs)
    if rate < a.minhit:
        plan.append((rid, qs[0]['name'], len(qs), len(got), u'命中率低(%.0f%%)' % (rate * 100),
                     os.path.basename(sp))); continue
    hit_v += 1; hit_q += len(got)
    plan.append((rid, qs[0]['name'], len(qs), len(got), u'回填(%.0f%%)' % (rate * 100), os.path.basename(sp)))

cnt = collections.Counter(p[4][:4] for p in plan)
print('候选卷 %d，题 %d' % (len(cands), sum(len(q) for _, q in cands)))
print('可回填卷 %d，题 %d' % (hit_v, hit_q))
for k, v in cnt.most_common():
    print('  %-6s %5d' % (k, v))
print()
ok = [p for p in plan if p[4].startswith(u'回填')]
for p in ok[:5]:
    print('--- 卷%s %s %d/%d <- %s' % (p[0], (p[1] or '')[:40], p[3], p[2], p[5][:50]))
pth = r'data\export\整卷无答案_严格配对_20261212.csv'
with open(pth, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow([u'卷ID', u'卷名', u'在池题', u'回填题', u'结果', u'答案文件'])
    for p in plan:
        w.writerow([p[0], (p[1] or '')[:60], p[2], p[3], p[4], p[5]])
print('清单 ->', pth)

if not a.apply:
    print('（dry run）'); sys.exit(0)
c.execute('CREATE TABLE IF NOT EXISTS _anspair_bak_20261212(qid INT, rid INT, payload TEXT, src TEXT, at TEXT)')
now = time.strftime('%Y-%m-%d %H:%M')
n = 0
for rid, qs in cands:
    sibs = exact_sibs(qs[0]['path'])
    if not sibs:
        continue
    best = None
    for sp in sibs:
        am = ans_from(sp)
        if not am:
            continue
        try:
            lines, _ = textkit.extract_text_lines(sp, None, 'y')
        except Exception:
            continue
        text = u'\n'.join(lines)
        stems = {}
        for m in NUM.finditer(text):
            stems.setdefault(re.sub(u'\\s', u'', m.group(2))[:12], int(m.group(1)))
        got = {}
        for q in qs:
            k = re.sub(u'\\s', u'', q['stem'] or u'')[:12]
            if len(k) < 8:
                continue
            nn = stems.get(k)
            if nn is None or nn not in am:
                continue
            v, kind = am[nn]
            if legit(v, kind, q['qtype']):
                got[q['id']] = v
        if got and (best is None or len(got) > len(best[1])):
            best = (os.path.basename(sp), got)
    if not best or len(best[1]) / len(qs) < a.minhit:
        continue
    for q in qs:
        v = best[1].get(q['id'])
        if not v:
            continue
        c.execute('INSERT OR REPLACE INTO _anspair_bak_20261212 VALUES(?,?,?,?,?)',
                  (q['id'], rid, json.dumps(q, ensure_ascii=False), best[0], now))
        c.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?', (v, q['id']))
        n += 1
c.commit()
print('已回填 %d 题' % n)
print('全库在池有答案', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1 AND has_answer=1').fetchone()[0])
