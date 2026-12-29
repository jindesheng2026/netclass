# -*- coding: utf-8 -*-
u"""删卷内重复的页眉/页脚/卷名行（多页合集卷的根因）"""
import sqlite3, sys, re, json, argparse, collections, csv, time
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
ap.add_argument('--n', type=int, default=0)
ap.add_argument('--subject', default='')
a = ap.parse_args()
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
CJK = re.compile(u'[\u4e00-\u9fff]')
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row

rows = c.execute("""SELECT q.id,q.resource_id,q.stem,r.subject,r.name FROM questions q
 JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1""").fetchall()
if a.subject:
    rows = [r for r in rows if r['subject'] == a.subject]

vol = collections.defaultdict(list)
for r in rows:
    vol[r['resource_id']].append(r)

def norm(l):
    return re.sub(u'\\s', u'', IMG.sub(u'', l))

PAGE_W = (u'第', u'共', u'页', u'日期', u'姓名', u'班级', u'得分', u'满分', u'注意事项',
          u'考试时间', u'分钟', u'卷', u'冲刺', u'专项', u'练习')
def headish(n, name_n):
    if n.startswith(u'【考点') or n.startswith(u'【专题'):   # 章节导航标记
        return True
    if u'【' in n or u'知识点' in n or u'素养' in n or u'题型' in n:
        return False
    if any(w in n for w in (u'第', u'共', u'日期', u'姓名', u'班级', u'得分', u'注意事项', u'考试时间')):
        return True
    if name_n and len(n) >= 6:
        inter = sum(1 for ch in set(n) if ch in name_n)
        if inter / max(1, len(set(n))) >= 0.6 and any(w in n for w in (u'冲刺', u'专项', u'练习', u'预习', u'复习')):
            return True
    return False

plan = []
for rid, qs in vol.items():
    if len(qs) < 4:
        continue
    name_n = norm((qs[0]['name'] or u'').rsplit(u'.', 1)[0])
    cnt = collections.Counter()
    for q in qs:
        for l in (q['stem'] or u'').split(u'\n'):
            n = norm(l)
            if 4 <= len(n) <= 46 and not n.endswith(u'？') and not n.endswith(u'?'):
                cnt[n] += 1
    thr = max(3, int(len(qs) * 0.25))
    heads = set(k for k, v in cnt.items() if v >= thr and headish(k, name_n))
    if not heads:
        continue
    for q in qs:
        lines = (q['stem'] or u'').split(u'\n')
        keep = [l for l in lines if norm(l) not in heads]
        new = u'\n'.join(keep).strip()
        removed = [l for l in lines if norm(l) in heads]
        if removed and new and len(CJK.findall(IMG.sub(u'', new))) >= 4:
            plan.append((q, new, removed))

print('涉及卷 %d，题 %d' % (len(set(p[0]['resource_id'] for p in plan)), len(plan)))
sub = collections.Counter(p[0]['subject'] for p in plan)
print('学科分布', dict(sub.most_common(6)))
print()
for p in plan[:8]:
    print('--- q=%s rid=%s' % (p[0]['id'], p[0]['resource_id']))
    print('   删掉: %r' % [x[:30] for x in p[2]][:3])
    print('   之后: %r' % re.sub(u'\n', u'|', p[1])[:100])
pth = r'data\export\页眉页脚清理_20261212.csv'
with open(pth, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow([u'题ID', u'卷ID', u'学科', u'卷名', u'删掉的行', u'清理后题干'])
    for p in plan:
        w.writerow([p[0]['id'], p[0]['resource_id'], p[0]['subject'], (p[0]['name'] or '')[:50],
                    u' / '.join(x[:40] for x in p[2][:3]), re.sub(u'\n', u'|', p[1])[:200]])
print('清单 ->', pth)
if not a.apply:
    print('（dry run）'); sys.exit(0)
c.execute('CREATE TABLE IF NOT EXISTS _pagehead_bak_20261212(qid INT, rid INT, payload TEXT, at TEXT)')
now = time.strftime('%Y-%m-%d %H:%M')
for p in plan:
    c.execute('INSERT OR REPLACE INTO _pagehead_bak_20261212 VALUES(?,?,?,?)',
              (p[0]['id'], p[0]['resource_id'], json.dumps(dict(p[0]), ensure_ascii=False), now))
    c.execute('UPDATE questions SET stem=? WHERE id=?', (p[1], p[0]['id']))
c.commit()
print('已清理 %d 题' % len(plan))
