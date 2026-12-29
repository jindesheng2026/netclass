# -*- coding: utf-8 -*-
u"""R01 残量分型：修完角标下坠后，还有多少题干带「独立纯数字行」等不可文本修复的碎片"""
import os, sys, re, sqlite3, collections, csv
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'E:\jin\netclass'
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=60)
c.row_factory = sqlite3.Row

FRAG_LINE = re.compile(u'^[\\s　]*((?:[0-9][\\s　]*){2,})$')      # 整行 2+ 个数字
TAIL_NUMS = re.compile(u'(?<=\\S)[\\s　]((?:[0-9][\\s　]*){2,})\\s*$')  # 行末 2+ 个数字
rows = c.execute("SELECT id,resource_id,seq,pickable,stem,options FROM questions "
                 "WHERE stem LIKE '%1 1 1%'").fetchall()
cnt = collections.Counter()
hard, soft = [], []
for r in rows:
    s = r['stem'] or u''
    lines = [l.strip() for l in s.split(u'\n')]
    if any(FRAG_LINE.match(l) for l in lines):
        cnt['hard_独立纯数字行'] += 1; hard.append(r)
    elif any(TAIL_NUMS.search(l) for l in lines):
        cnt['soft_行末数字串'] += 1; soft.append(r)
    else:
        cnt['ok_已无碎片形态'] += 1

print(u'仍命中 %d 条' % len(rows))
for k, v in cnt.most_common():
    print(u'  %-18s %d' % (k, v))
print(u'\n在池：hard %d / soft %d' % (sum(1 for r in hard if r['pickable']), sum(1 for r in soft if r['pickable'])))

out = os.path.join(ROOT, 'data', 'export', 'R01_公式碎片_待版面重建_20261211.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow([u'级别', u'题id', u'卷id', u'seq', u'在池', u'题干摘要'])
    for tag, lst in ((u'hard', hard), (u'soft', soft)):
        for r in lst[:400]:
            w.writerow([tag, r['id'], r['resource_id'], r['seq'], r['pickable'],
                        (r['stem'] or u'').replace(u'\n', u' / ')[:160]])
print(u'\n清单已写 %s（各取前 400 条）' % out)
