# -*- coding: utf-8 -*-
"""R05 v4：按「整行句式」判断，而不是关键词命中
一行若是标准的卷首/页脚须知句式（覆盖该行 ≥85%），整行删；
整题删完剩不下东西的，出池（pickable=0，不物理删）。
用法 --run 写库
"""
import sqlite3, re, sys, time
DB = r'E:\jin\netclass\data\app.db'
DRY = '--run' not in sys.argv
TAG = time.strftime('%Y%m%d')

# 整行须知句式（match 到行尾附近即算整行须知）
SENTS = [re.compile(p) for p in (
    u'^\\s*\\d?[．.、]?\\s*答卷前.*$',
    u'^\\s*\\d?[．.、]?\\s*答题前.*条形码.*$',
    u'^\\s*\\d?[．.、]?\\s*答题前.*答题卡.*$',
    u'^.*回答第[Ⅰ1一]卷时.*涂黑.*$',
    u'^.*回答选择题时.*涂黑.*$',
    u'^.*答选择题时.*涂黑.*$',
    u'^.*选出每小题答案后.*涂黑.*$',
    u'^\\s*非选择题.*作答.*$',
    u'^\\s*第[Ⅰ1一]卷必须用.*$',
    u'^.*请在各题目的答题区域内作答.*$',
    u'^.*请按题号顺序.*答题区域.*$',
    u'^.*超出.{0,8}答题区.{0,8}(书写|作答)?的答案无效.*$',
    u'^.*超出黑色矩形边框.{0,12}无效.*$',
    u'^\\s*使用答题纸时.*$',
    u'^\\s*所有试题的答案均填写在题卡上.*$',
    u'^.*答案写在(试卷|试题卷|题卷)上无效.*$',
    u'^\\s*作答选考题时.*$',
    u'^\\s*(密封线|装订线|此卷只装订).*$',
    u'^\\s*非\\s*答\\s*题\\s*区.*$',
    u'^\\s*请保持条形码.*$',
)]
IMG = re.compile(u'【IMG:[^】]*】')
# 题目特征：含这些的行不是须知，不能整行删
QWORD = re.compile(u'（[1-9]）|\\([1-9]\\)|[①②③④⑤⑥]|\\?|？|∠|求[证解]|证明|计算|如图|下列|已知')


def meat(s):
    return len(re.sub(u'\\s', '', IMG.sub('', s)))


def is_notice(line):
    core = IMG.sub('', line).strip()
    if not core:
        return False
    if QWORD.search(core):
        return False
    for p in SENTS:
        m = p.match(core)
        if m and len(m.group(0)) >= len(core) * 0.85:
            return True
    return False


def clean(stem):
    lines = [l for l in (stem or '').split('\n')]
    keep, nd = [], 0
    for l in lines:
        if is_notice(l):
            nd += 1
        else:
            keep.append(l)
    return '\n'.join(keep).strip(), nd


c = sqlite3.connect(DB, timeout=180)
c.row_factory = sqlite3.Row
SQL = ("SELECT id,resource_id,stem,answer,analysis,qtype,pickable FROM questions WHERE "
       "stem LIKE '%答题区域%' OR stem LIKE '%答案无效%' OR stem LIKE '%密封线%' "
       "OR stem LIKE '%装订线%' OR stem LIKE '%条形码%' OR stem LIKE '%答卷前%' OR stem LIKE '%卷上无效%'")
rows = [r for r in c.execute(SQL) if any(is_notice(l) for l in (r['stem'] or '').split('\n'))]
print('新版候选 %d 题' % len(rows))
drop, strip, keep_whole = [], [], []
for r in rows:
    new, nd = clean(r['stem'])
    if nd == 0:
        continue
    if meat(new) < 12:
        drop.append((r, new, nd))
    else:
        strip.append((r, new, nd))
print('整题只须知（出池）%d，在池 %d' % (len(drop), sum(1 for r, *_ in drop if r['pickable'] == 1)))
print('删行保留 %d，在池 %d' % (len(strip), sum(1 for r, *_ in strip if r['pickable'] == 1)))

print('\n— 删行保留 抽 8 —')
for r, new, nd in strip[:8]:
    print('\n#%-8d rid=%-6d pick=%d 删%d行 %d→%d' % (r['id'], r['resource_id'], r['pickable'], nd,
                                            len(r['stem']), len(new)))
    print('  新:', new[:130].replace('\n', ' ⏎ '))

print('\n— 整题须知 抽 5 —')
for r, new, nd in drop[:5]:
    print('  #%-8d len=%d nd=%d | %s' % (r['id'], len(r['stem']), nd, (r['stem'] or '')[:70].replace(chr(10), ' ')))

print('\n— 在池明细（会出池/会动题干，必看）—')
for r, new, nd in drop + strip:
    if r['pickable'] == 1:
        print('\n#%-8d rid=%-6d %s 删%d行 %d→%d' % (r['id'], r['resource_id'],
                                                   '出池' if (r, new, nd) in drop else '删行',
                                                   nd, len(r['stem']), len(new)))
        print('  原:', (r['stem'] or '')[:160].replace('\n', ' ⏎ '))
        print('  新:', new[:160].replace('\n', ' ⏎ '))

if DRY:
    print('\ndry run')
    c.close()
    sys.exit(0)

now = time.strftime('%Y-%m-%d %H:%M:%S')
c.execute("""CREATE TABLE IF NOT EXISTS _r05_bak_%s(id INTEGER PRIMARY KEY, qid INTEGER, rid INTEGER,
  action TEXT, old_stem TEXT, old_answer TEXT, old_analysis TEXT, new_stem TEXT, backup_at TEXT)""" % TAG)
for r, new, nd in drop:
    c.execute('INSERT INTO _r05_bak_%s(qid,rid,action,old_stem,old_answer,old_analysis,new_stem,backup_at) '
              'VALUES(?,?,?,?,?,?,?,?)' % TAG,
              (r['id'], r['resource_id'], 'unpool', r['stem'], r['answer'], r['analysis'], None, now))
    c.execute("UPDATE questions SET pickable=0 WHERE id=?", (r['id'],))
for r, new, nd in strip:
    c.execute('INSERT INTO _r05_bak_%s(qid,rid,action,old_stem,old_answer,old_analysis,new_stem,backup_at) '
              'VALUES(?,?,?,?,?,?,?,?)' % TAG,
              (r['id'], r['resource_id'], 'strip', r['stem'], r['answer'], r['analysis'], new, now))
    c.execute("UPDATE questions SET stem=? WHERE id=?", (new, r['id']))
c.commit()
print('\n执行：出池 %d，删行 %d，备份 _r05_bak_%s' % (len(drop), len(strip), TAG))
c.close()
