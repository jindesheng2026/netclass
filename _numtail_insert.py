# -*- coding: utf-8 -*-
u"""题号后置手术：题干切在题号处，被并进来的下一题原样插成新题，再跑质量闸"""
import sqlite3, sys, re, json, time, argparse, csv, collections
sys.stdout.reconfigure(encoding='utf-8')
import quality_gate as qg

ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
ap.add_argument('--vols', default='')
ap.add_argument('--subject', default='')
ap.add_argument('--n', type=int, default=0)
a = ap.parse_args()
IMG = re.compile(u'【(?:IMG|FIG)([^】]*)】')
CJK = re.compile(u'[\u4e00-\u9fff]')
CLUE_W = (u'？', u'（1）', u'(1)', u'请', u'求', u'计算', u'化简', u'下列', u'选择',
          u'判断', u'如图', u'填空', u'证明', u'写出', u'画出', u'《')
OPT = re.compile(u'[A-D]\\s*[．.、]\\s*\\S')
ANSSTR = re.compile(u'^[\\d\\s、，,．.A-H]*[A-H][\\d\\s、，,．.A-H]*$')

def has_clue(t):
    return any(w in t for w in CLUE_W) or bool(OPT.search(t))

def find_split(s):
    lines = s.split(u'\n')
    for i in range(1, len(lines)):
        m = re.match(u'^\\s*(\\d{1,3})\\s*[．.、]\\s*(\\S.*)', lines[i])
        if not m or m.group(2)[:1].isdigit() or len(m.group(2).strip()) < 2:
            continue
        return i, u'\n'.join(lines[:i]), u'\n'.join(lines[i:])
    return None

def guess_qtype(t):
    if len(set(re.findall(u'[A-D]\\s*[．.、]', t))) >= 3:
        return 'choice'
    if u'___' in t or u'＿＿' in t or u'（　）' in t.replace(u'（ ）', u'（　）'):
        return 'fill'
    return 'solve'

c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
q = "SELECT q.*, r.subject, r.name FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1"
rows = c.execute(q).fetchall()
if a.vols:
    keep = set(int(x) for x in a.vols.split(',') if x.strip())
    rows = [r for r in rows if r['resource_id'] in keep]
if a.subject:
    rows = [r for r in rows if r['subject'] == a.subject]

plan = []
for r in rows:
    sp = find_split(r['stem'] or u'')
    if not sp:
        continue
    i, head, tail = sp
    t = IMG.sub(u'', tail)
    if ANSSTR.match(re.sub(u'\\s', u'', t)[:40]) or not has_clue(t[:120]):
        plan.append((u'跳过', r, head, tail)); continue
    h = IMG.sub(u'', head)
    if len(CJK.findall(re.sub(u'\\s', u'', h))) < 6 and not has_clue(h):
        plan.append((u'跳过', r, head, tail)); continue
    if has_clue(head) is False:
        plan.append((u'跳过', r, head, tail)); continue
    plan.append((u'手术', r, head, tail))

vols = collections.OrderedDict()
for p in plan:
    if p[0] == u'手术':
        vols.setdefault(p[1]['resource_id'], []).append(p)
print('可手术题 %d，涉及卷 %d' % (sum(len(v) for v in vols.values()), len(vols)))
for rid, ps in list(vols.items())[:3]:
    print('--- 卷%s %s' % (rid, (ps[0][1]['name'] or '')[:42]))
    for p in ps[:3]:
        print('   原 seq%s 切后=%r' % (p[1]['seq'], re.sub(u'\n', u'|', p[2])[-70:]))
        print('         新题=%r -> %s' % (re.sub(u'\n', u'|', p[3])[:70], guess_qtype(p[3])))
if not a.apply:
    print('（dry run）'); sys.exit(0)

c.execute('CREATE TABLE IF NOT EXISTS _numtail_ins_bak_20261212(rid INT, payload TEXT, at TEXT, kind TEXT)')
now = time.strftime('%Y-%m-%d %H:%M')
INS_COLS = ['resource_id', 'seq', 'qtype', 'stem', 'options', 'answer', 'analysis', 'points', 'score',
            'difficulty', 'images', 'has_answer', 'opts_bad', 'cond_bad', 'cond_reason', 'pickable',
            'kp', 'txt_bad', 'txt_reason', 'sub', 'src_seq', 'diff_score', 'diff_star', 'is_final']
tot_new = 0
done_vols = 0
for rid, ps in vols.items():
    snap = c.execute('SELECT * FROM questions WHERE resource_id=?', (rid,)).fetchall()
    c.execute('INSERT INTO _numtail_ins_bak_20261212 VALUES(?,?,?,?)',
              (rid, json.dumps([dict(x) for x in snap], ensure_ascii=False), now, u'手术前'))
    c.commit()
    for p in sorted(ps, key=lambda x: (x[1]['seq'] or 0), reverse=True):
        r, head, tail = p[1], p[2], p[3]
        # 1) 原题题干截断
        c.execute('UPDATE questions SET stem=? WHERE id=?', (head.rstrip(), r['id']))
        # 2) 后续题 seq +1，腾出位置
        c.execute('UPDATE questions SET seq=seq+1 WHERE resource_id=? AND id<>? AND seq>?',
                  (rid, r['id'], r['seq']))
        # 3) 插入新题
        imgs = IMG.findall(tail)
        vals = {
            'resource_id': rid, 'seq': (r['seq'] or 0) + 1, 'qtype': guess_qtype(tail),
            'stem': tail.rstrip(), 'options': '[]', 'answer': '', 'analysis': '',
            'points': r['points'] or '[]', 'score': r['score'], 'difficulty': r['difficulty'],
            'images': json.dumps(imgs, ensure_ascii=False), 'has_answer': 0,
            'opts_bad': 0, 'cond_bad': 0, 'cond_reason': None, 'pickable': 1,
            'kp': r['kp'], 'txt_bad': 0, 'txt_reason': None, 'sub': r['sub'],
            'src_seq': None, 'diff_score': None, 'diff_star': None, 'is_final': 0,
        }
        c.execute('INSERT INTO questions(%s) VALUES(%s)' % (','.join(INS_COLS), ','.join('?' * len(INS_COLS))),
                  [vals[k] for k in INS_COLS])
        tot_new += 1
    # 4) 整卷 seq 重编
    ids = [x['id'] for x in c.execute('SELECT id FROM questions WHERE resource_id=? ORDER BY seq, id', (rid,))]
    for i, qid in enumerate(ids, 1):
        c.execute('UPDATE questions SET seq=? WHERE id=?', (i, qid))
    c.commit()
    nb, nw = qg.apply(c, rid)
    done_vols += 1
    if done_vols <= 3:
        print('卷%s：插入 %d 题，闸门 block %d / warn %d' % (rid, len(ps), nb, nw))
print('完成 %d 卷，新插入 %d 题' % (done_vols, tot_new))
print('全库在池', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
