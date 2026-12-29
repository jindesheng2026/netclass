# -*- coding: utf-8 -*-
"""R07 收窄口径：尾括号 + 无选项 + 答案是「单个 A/B/C/D」+ 题干有选择疑问词。"""
import os, re, sqlite3
os.chdir(r'E:\jin\netclass')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
IMG = re.compile(u'【IMG:[^】]*】')
TAIL = re.compile(u'(（\\s*）|\\(\\s*\\)|（\\s*　\\s*）)\\s*[．.。]?\\s*$')
SEL = re.compile(u'下列|以下|说法|正确|错误|属于|不属于|符合|不符合|可以|不可以|能|不能|是（|有（')
ONE = re.compile(u'^[ABCD]$')

rows = c.execute("""SELECT id,resource_id,stem,answer,options,qtype,pickable FROM questions
                    WHERE (stem LIKE '%（）' OR stem LIKE '%()' OR stem LIKE '%（　）')
                      AND (options IS NULL OR options='' OR options='[]')""").fetchall()

for name, need_sel in (('单字母A-D', False), ('单字母+有选择词', True)):
    hit = []
    for r in rows:
        s = (r['stem'] or '').rstrip()
        s = re.sub(u'[．.。；;：:、\\s]+$', '', s)
        m = TAIL.search(s)
        if not m:
            continue
        head = s[:m.start()]
        if len(re.sub(u'\\s', '', IMG.sub('', head))) < 6:
            continue
        if not ONE.match((r['answer'] or '').strip()):
            continue
        if need_sel and not SEL.search(head):
            continue
        hit.append(r)
    print(name, len(hit), '在池', sum(1 for x in hit if x['pickable']))
    if need_sel:
        for r in hit[:12]:
            print('  #%d rid=%d %s pick=%d ans=%s | %s' % (r['id'], r['resource_id'], r['qtype'],
                  r['pickable'], r['answer'], re.sub(u'\\s+', ' ', r['stem'])[-62:]))
