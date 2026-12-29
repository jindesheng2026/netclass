# -*- coding: utf-8 -*-
"""独立复刻判据，显示在池 2 题被删的那一行"""
import sqlite3, re
DB = r'E:\jin\netclass\data\app.db'
SENTS = [re.compile(p) for p in (
    u'^\\s*\\d?[．.、]?\\s*答卷前.*$', u'^\\s*\\d?[．.、]?\\s*答题前.*条形码.*$',
    u'^\\s*\\d?[．.、]?\\s*答题前.*答题卡.*$', u'^.*回答第[Ⅰ1一]卷时.*涂黑.*$',
    u'^.*回答选择题时.*涂黑.*$', u'^.*答选择题时.*涂黑.*$', u'^.*选出每小题答案后.*涂黑.*$',
    u'^\\s*非选择题.*作答.*$', u'^\\s*第[Ⅰ1一]卷必须用.*$', u'^.*请在各题目的答题区域内作答.*$',
    u'^.*请按题号顺序.*答题区域.*$', u'^.*超出.{0,8}答题区.{0,8}(书写|作答)?的答案无效.*$',
    u'^.*超出黑色矩形边框.{0,12}无效.*$', u'^\\s*使用答题纸时.*$',
    u'^\\s*所有试题的答案均填写在题卡上.*$', u'^.*答案写在(试卷|试题卷|题卷)上无效.*$',
    u'^\\s*作答选考题时.*$', u'^\\s*(密封线|装订线|此卷只装订).*$',
    u'^\\s*非\\s*答\\s*题\\s*区.*$', u'^\\s*请保持条形码.*$')]
IMG = re.compile(u'【IMG:[^】]*】')
QWORD = re.compile(u'（[1-9]）|\\([1-9]\\)|[①②③④⑤⑥]|\\?|？|∠|求[证解]|证明|计算|如图|下列|已知')


def is_notice(line):
    core = IMG.sub('', line).strip()
    if not core or QWORD.search(core):
        return False
    for p in SENTS:
        m = p.match(core)
        if m and len(m.group(0)) >= len(core) * 0.85:
            return True
    return False


c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
for qid in (1666874, 1667613, 804890):
    r = c.execute("SELECT id,stem FROM questions WHERE id=?", (qid,)).fetchone()
    print('\n#%d' % qid)
    if r is None:
        print('  不在库')
        continue
    hits = [l for l in r['stem'].split('\n') if is_notice(l)]
    for l in hits:
        print('  [将删] ' + l[:160])
    if not hits:
        print('  无整行须知（不动）')
c.close()
