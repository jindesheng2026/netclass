# -*- coding: utf-8 -*-
u"""无答案题 → 全库找同题（题干指纹相同）复用答案"""
import sqlite3, sys, re, json, time, argparse, collections, csv
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
ap.add_argument('--fp', type=int, default=30)     # 指纹字数
a = ap.parse_args()
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row

def fp(stem, n):
    """题干全文归一化（去空白、去图标记），用于「完全同题」判定"""
    s = re.sub(u'[\\s　]+', u'', IMG.sub(u'', stem or u''))
    return s[:400] if len(s) >= n else ''

QWORD = (u'？', u'（1）', u'请', u'求', u'计算', u'化简', u'下列', u'选择', u'判断',
         u'如图', u'填空', u'证明', u'写出', u'画出', u'多少', u'几')

def like_q(r):
    s = IMG.sub(u'', r['stem'] or u'')
    if len(re.findall(u'[\\u4e00-\\u9fff]', s)) + len(re.findall(u'\\d', s)) < 8:
        return False
    if r['qtype'] not in ('choice', 'judge', 'multi'):
        return False
    return True

def legit_ans(qt, v):
    v = (v or '').strip()
    if qt in ('choice', 'multi'):
        return bool(re.match(u'^[A-D]+$', v))
    if qt == 'judge':
        return v in (u'对', u'错', u'√', u'×')
    return False

CJK = re.compile(u'[\\u4e00-\\u9fff]')

rows = c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,q.has_answer,q.options,
       r.subject FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1""").fetchall()
n = a.fp
# 有答案题建指纹索引（题干全文相同才算同题）
idx = collections.defaultdict(list)
for r in rows:
    if not r['has_answer'] or not (r['answer'] or '').strip():
        continue
    if not like_q(r):
        continue
    k = (r['subject'], r['qtype'], fp(r['stem'], n))
    if len(k[2]) >= n:
        idx[k].append((r['id'], r['answer'].strip()))

cand = [r for r in rows if ((not r['has_answer']) or not (r['answer'] or '').strip()) and like_q(r)]
print('在池无答案题 %d' % len(cand))
hit = collections.defaultdict(list)
for r in cand:
    k = (r['subject'], r['qtype'], fp(r['stem'], n))
    if len(k[2]) < n:
        continue
    got = idx.get(k)
    if not got:
        continue
    vals = collections.Counter(v for _, v in got)
    top, cnt = vals.most_common(1)[0]
    hit[r['id']] = (top, cnt, len(got), got[0][0])
print('可复用答案题 %d（%.1f%%），涉及卷 %d' % (
    len(hit), 100.0 * len(hit) / max(1, len(cand)),
    len(set(r['resource_id'] for r in cand if r['id'] in hit))))
agree = collections.Counter()
for v, cnt, tot, _ in hit.values():
    agree['一致(全库同答案)' if cnt == tot else '有分歧'] += 1
print('答案一致性:', dict(agree))
print()
for r in cand:
    if r['id'] in hit and len([1 for _ in range(1)]) and list(hit).index(r['id']) < 6:
        v, cnt, tot, src = hit[r['id']]
        print('--- q=%s rid=%s %s' % (r['id'], r['resource_id'], r['qtype']))
        print('   题干 %r' % re.sub(u'\n', u'|', r['stem'] or '')[:95])
        print('   复用答案 %r（同源 %d/%d 条一致）' % (v[:60], cnt, tot))

pth = r'data\export\题库内同题复用答案_20261212.csv'
with open(pth, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow([u'题ID', u'卷ID', u'题型', u'复用答案', u'同源一致数', u'同源总数', u'题干'])
    for r in cand:
        if r['id'] in hit:
            v, cnt, tot, src = hit[r['id']]
            w.writerow([r['id'], r['resource_id'], r['qtype'], v[:80], cnt, tot, re.sub(u'\n', u'|', r['stem'] or '')[:120]])
print('\n清单 ->', pth)

if not a.apply:
    print('（dry run）'); sys.exit(0)
c.execute('CREATE TABLE IF NOT EXISTS _ansreuse_bak_20261212(qid INT, rid INT, payload TEXT, srcq INT, at TEXT)')
now = time.strftime('%Y-%m-%d %H:%M')
nn = 0
for r in cand:
    x = hit.get(r['id'])
    if not x:
        continue
    v, cnt, tot, src = x
    if cnt != tot:
        continue          # 全库答案有分歧的不动
    c.execute('INSERT OR REPLACE INTO _ansreuse_bak_20261212 VALUES(?,?,?,?,?)',
              (r['id'], r['resource_id'], json.dumps(dict(r), ensure_ascii=False), src, now))
    c.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?', (v, r['id']))
    nn += 1
c.commit()
print('已回填 %d 题' % nn)
print('全库在池有答案', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1 AND has_answer=1').fetchone()[0])

