# -*- coding: utf-8 -*-
u"""剩余在池「题干混入答案」149 条：分类 + 可切者切分回填"""
import sqlite3, sys, re, json, argparse, datetime, collections
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
a = ap.parse_args()
c = sqlite3.connect(r'data\app.db', timeout=300)
c.row_factory = sqlite3.Row

MARK = re.compile(u'【\\s*(解析|答案|详解|分析|点评|解答|考点|点睛)\\s*】|'
                  u'(?:^|\\n)\\s*(?:解析|解答|答案|详解|分析|点评)\\s*[：:]|'
                  u'(?:^|\\n)\\s*(?:解|答)\\s*[：:]')
STRONG = re.compile(u'【\\s*(?:解析|答案|详解|分析|点评|解答|考点|点睛)\\s*】')
WEAK = re.compile(u'(?:^|\\n)\\s*(?:解析|解答|答案|详解|分析|点评|解|答)\\s*[：:]')


def like(head):
    if re.search(u'分[，,]', head) and not re.search(u'[？?]', head):
        return False
    if re.search(u'[？?]', head):
        return True
    if re.search(u'（\\s{2,}）|\\(\\s{2,}\\)|＿＿|____', head):
        return True
    if re.search(u'下列|如图|求|计算|化简|证明|选择|填空|判断|解方程|列式', head):
        return True
    if len(re.findall(u'[\\u4e00-\\u9fff]', head)) >= 10:
        return True
    return False


def judge(stem):
    u"""返回 ('A',head,ans) 可切 | ('B',None) 整题答案 | (None,None) 存疑"""
    s = stem or u''
    m = STRONG.search(s)
    if m:
        pos = m.start()
        if pos < 4:
            return ('B', None, None)
        head = s[:pos].rstrip(u' \t\r\n；;，,。．.）)】')
        if like(head) and len(head) >= 6:
            return ('A', head, s[pos:].strip())
        return ('B', None, None)
    for m in WEAK.finditer(s):
        pos = m.start()
        if pos < 4:
            return ('B', None, None)
        head = s[:pos].rstrip(u' \t\r\n；;，,。．.）)】')
        if len(head) >= 6 and like(head):
            return ('A', head, s[pos:].strip())
    # 无标记但整题是答案段的特征
    if len(re.findall(u'（\\s*\\d+\\s*分[，,）)]', s)) >= 2 and not re.search(u'[？?]', s):
        return ('B', None, None)
    return (None, None, None)


rows = [r for r in c.execute(
    "SELECT q.id,q.resource_id,q.seq,q.stem,q.answer,q.has_answer,r.subject FROM questions q "
    "LEFT JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1") if MARK.search(r['stem'] or u'')]
print(u'在池剩余 %d 条' % len(rows))
cat = collections.Counter()
items = []
for r in rows:
    kind, head, ans = judge(r['stem'])
    cat[kind or u'存疑'] += 1
    items.append((r, kind, head, ans))
print(u'分类：%s' % dict(cat))
for r, kind, head, ans in items:
    if kind is None:
        print(u'\n[存疑] #%d 卷%d %s | %r' % (r['id'], r['resource_id'], r['subject'],
                                            (r['stem'] or u'')[:120]))
for r, kind, head, ans in items[:6]:
    if kind == 'A':
        print(u'\n[A] #%d 卷%d | 头=%r | 答=%r' % (r['id'], r['resource_id'], head[:80], (ans or u'')[:80]))
if not a.apply:
    print(u'\n（dry run）')
    sys.exit(0)
now = datetime.datetime.now().isoformat(timespec='seconds')
bak = '_ans2_bak_20261212'
c.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, rid INT, kind TEXT, payload TEXT, at TEXT)' % bak)
cut = out = 0
for r, kind, head, ans in items:
    if kind not in ('A', 'B'):
        continue
    c.execute('INSERT OR REPLACE INTO %s(qid,rid,kind,payload,at) VALUES(?,?,?,?,?)' % bak,
              (r['id'], r['resource_id'], kind, json.dumps(dict(r), ensure_ascii=False), now))
    if kind == 'A':
        old = (r['answer'] or u'').strip()
        first = (ans or u'').split(u'\n')[0].strip()[:200]
        c.execute('UPDATE questions SET stem=?, answer=?, has_answer=? WHERE id=?',
                  (head, old if old else first, 1 if (old or first) else 0, r['id']))
        cut += 1
    else:
        c.execute('UPDATE questions SET pickable=0 WHERE id=?', (r['id'],))
        out += 1
c.commit()
print(u'\n已写库：切 %d 条，出池 %d 条（备份 %s）' % (cut, out, bak))
print(u'全库在池:', c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
