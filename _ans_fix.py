# -*- coding: utf-8 -*-
u"""题干混入答案：切分回填（A型）+ 整题即答案段出池（B型）。--apply 写库"""
import sqlite3, sys, re, json, argparse, datetime
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
ap.add_argument('--show', type=int, default=8)
a = ap.parse_args()
c = sqlite3.connect(r'data\app.db', timeout=300)
c.row_factory = sqlite3.Row

STRONG = re.compile(u'【\\s*(?:解析|答案|详解|分析|点评|解答|考点|点睛)\\s*】')
WEAK = re.compile(u'(?:^|\\n)\\s*(?:解析|解答|答案|详解|分析|点评|解|答)\\s*[：:]')
HEADOK = re.compile(u'[？?。．）)】]\\s*$')


def looks_like_stem(head):
    u"""切出来的前半是否像题干（而不是答案的分步得分点）"""
    if re.search(u'分[，,]|（\\s*\\d+\\s*分）', head) and not re.search(u'[？?]', head):
        return False
    if re.search(u'[？?]', head):
        return True
    if re.search(u'（\\s{2,}）|\\(\\s{2,}\\)|＿＿|____', head):
        return True
    if re.search(u'下列|如图|如图|求|计算|化简|证明|选择|填空|判断|解方程|列式', head):
        return True
    return False


def split_stem(s):
    u"""返回 (head, ans) 表示可切；返回 ('B', None) 表示整题就是答案段"""
    m = STRONG.search(s)
    if m:
        if m.start() < 6:
            return ('B', None)
        head = s[:m.start()].strip()
        if len(head) >= 8:
            if looks_like_stem(head):
                return (head, s[m.start():].strip())
            return ('B', None)
    for m in WEAK.finditer(s):
        pos = m.start()
        if pos < 6:
            return ('B', None)
        head = s[:pos].rstrip()
        tail = head[-24:]
        if len(head) >= 15 and HEADOK.search(tail):
            if looks_like_stem(head):
                return (head, s[pos:].strip())
            return ('B', None)
    return (None, None)


rows = c.execute("SELECT id, resource_id, seq, stem, answer, has_answer, pickable FROM questions").fetchall()
A, B = [], []
for r in rows:
    kind, ans = split_stem(r['stem'] or u'')
    if kind == 'B':
        B.append(r)
    elif kind:
        A.append((r, ans))
print(u'可切分回填（A）%d 题 / %d 卷；整题即答案段（B）%d 题 / %d 卷' % (
    len(A), len(set(x[0]['resource_id'] for x in A)), len(B), len(set(r['resource_id'] for r in B))))
print(u'A 中在池 %d、无答案 %d；B 中在池 %d' % (
    sum(1 for x in A if x[0]['pickable']), sum(1 for x in A if not x[0]['has_answer']),
    sum(1 for r in B if r['pickable'])))
for r, ans in A[:a.show]:
    print(u'\nA #%d 卷%d' % (r['id'], r['resource_id']))
    print(u'  头=%r' % (split_stem(r['stem'])[0][:90]))
    print(u'  答=%r  (原答=%r)' % (ans[:90], (r['answer'] or u'')[:40]))
for r in B[:a.show]:
    print(u'\nB #%d 卷%d stem=%r' % (r['id'], r['resource_id'], (r['stem'] or u'')[:100]))
if not a.apply:
    print(u'\n（dry run，未写库）')
    sys.exit(0)
now = datetime.datetime.now().isoformat(timespec='seconds')
bak = '_ans_bak_20261212'
c.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, rid INT, kind TEXT, payload TEXT, at TEXT)' % bak)
upd = out = 0
for r, ans in A:
    payload = json.dumps(dict(r), ensure_ascii=False)
    c.execute('INSERT OR REPLACE INTO %s(qid,rid,kind,payload,at) VALUES(?,?,?,?,?)' % bak,
              (r['id'], r['resource_id'], 'A', payload, now))
    head = split_stem(r['stem'])[0]
    old_ans = (r['answer'] or u'').strip()
    new_ans = old_ans if old_ans else ans[:400]
    c.execute('UPDATE questions SET stem=?, answer=?, has_answer=? WHERE id=?',
              (head, new_ans, 1 if new_ans else 0, r['id']))
    upd += 1
for r in B:
    payload = json.dumps(dict(r), ensure_ascii=False)
    c.execute('INSERT OR REPLACE INTO %s(qid,rid,kind,payload,at) VALUES(?,?,?,?,?)' % bak,
              (r['id'], r['resource_id'], 'B', payload, now))
    c.execute('UPDATE questions SET pickable=0 WHERE id=?', (r['id'],))
    out += 1
c.commit()
print(u'\n已写库：切分回填 %d 题，出池 %d 题；备份表 %s' % (upd, out, bak))
print(u'题数变化检查（应无变化）：')
for rid in sorted(set(x[0]['resource_id'] for x in A) | set(r['resource_id'] for r in B))[:5]:
    n = c.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
    print(u'  卷%d 现有 %d 题' % (rid, n))
