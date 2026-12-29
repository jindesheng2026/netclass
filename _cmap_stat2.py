# -*- coding: utf-8 -*-
u"""看乱码题样本：乱码出现在题干什么位置、什么形态"""
import sqlite3, sys, re
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id,q.resource_id,q.seq,q.stem,q.answer,r.path,r.name
 FROM questions q JOIN resources r ON r.id=q.resource_id
 WHERE q.pickable=1""").fetchall()
def bad(s):
    for ch in (s or u''):
        o = ord(ch)
        if o == 0xFFFD or 0xD800 <= o <= 0xDFFF:
            return True
    return False
hit = [r for r in rows if bad(r['stem'])]
print('总 %d' % len(hit))
for r in hit[:12]:
    s = r['stem']
    i = next((k for k, ch in enumerate(s) if ord(ch) == 0xFFFD or 0xD800 <= ord(ch) <= 0xDFFF), 0)
    print('\n卷%s 题%s seq=%s' % (r['resource_id'], r['id'], r['seq']))
    print('  上下文: %r' % s[max(0, i - 30):i + 40])
    print('  FFFD 个数=%d 代理区=%d 长度=%d' % (s.count(u'\ufffd'), sum(1 for ch in s if 0xD800 <= ord(ch) <= 0xDFFF), len(s)))
# 统计乱码字符形态
import collections
cnt = collections.Counter()
for r in hit:
    for ch in r['stem']:
        o = ord(ch)
        if o == 0xFFFD or 0xD800 <= o <= 0xDFFF:
            cnt['FFFD' if o == 0xFFFD else 'D800'] += 1
print('\n乱码字符分布:', dict(cnt))
# 有多少条 stem 是「整题都是乱码」
allbad = [r for r in hit if len(re.sub(u'[\ufffd\ud800-\udfff]', '', r['stem']).strip()) < 3]
print('去掉乱码后几乎无内容: %d 条' % len(allbad))
