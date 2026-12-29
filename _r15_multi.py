# -*- coding: utf-8 -*-
u"""R15 多选判定：qtype='multi' 到底是真多选，还是单选被解析错标"""
import sqlite3, sys, re, collections, json
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id,q.resource_id,q.stem,q.options,q.answer,q.qtype,q.pickable
 FROM questions q WHERE q.qtype='multi'""").fetchall()
print('multi 总数', len(rows), '在池', sum(1 for r in rows if r['pickable']))

MARK = re.compile(u'多选题|多项选择|多选|不定项|有两个或两个以上|有两个或以上|至少有两个|选项中有多个|全部选对|选对但不全|多选、错选')
LETTERS = re.compile(u'^[A-H](?:[,，、 ]*[A-H])*$')

stat = collections.Counter()
buckets = collections.defaultdict(list)
for r in rows:
    s = r['stem'] or u''
    ans = (r['answer'] or u'').strip()
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        opts = []
    letters = [x for x in re.findall(u'[A-Ha-h]', ans.upper())] if LETTERS.match(ans.upper().replace(u'．', u'')) else []
    n = len(set(letters))
    has_mark = bool(MARK.search(s))
    if n >= 2:
        k = '答案多字母'
    elif n == 1:
        k = '答案单字母' + ('+题干多选标记' if has_mark else '')
    elif ans:
        k = '答案非字母'
    else:
        k = '无答案'
    if not opts:
        k += '/无选项'
    stat[k] += 1
    if len(buckets[k]) < 8:
        buckets[k].append((r['id'], r['resource_id'], re.sub('\n', '|', s)[:80], ans, len(opts)))

print()
for k, v in stat.most_common():
    print('%-22s %5d' % (k, v))
print()
for k, lst in buckets.items():
    print('===', k)
    for x in lst:
        print('  q=%s rid=%s ans=%r opts=%d %r' % (x[0], x[1], x[3], x[4], x[2]))
