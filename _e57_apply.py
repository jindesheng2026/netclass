# -*- coding: utf-8 -*-
"""D436 处置：题干公式层缺失 / 上下标炸行 / 易错点条目 / 答案碎片 → 出池
用法：python _e57_apply.py          # 只算不改
      python _e57_apply.py --apply  # 备份 + 写 manual_block
"""
import json
import os
import re
import sqlite3
import sys

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"

S1 = re.compile(r'(设|已知|若|对于|方程|函数|式|表达式|代数式)\s{1,3}(是|的|为|有|与)')
S2 = re.compile(r'[a-zA-Z]\s{1,3}1\s{1,3}2(?![0-9０-９])')
ERR = re.compile(r'漏解|错解|算错|出错|错位|无效|舍去|删除|漏掉|防止|避免|切忌|切记|杜绝|默认|忽略|不取舍|直接保留')
ENTRY = re.compile(r'^(忽略|不分类|分不清|乱用|概念混淆|符号|比例|公式|无图|位似|长度|超出|误认为|题目说|忽视|多项式|开平方|注意|若题目|最后作答|写比例|列相似|运算顺序|面积公式|公式法)')
S4H = re.compile(r'[+*/]\s{1,3}(的值为|的值是)|x\s{1,3}x')
TAB = re.compile(r'[0-9]\s{1,3}[0-9]\s{1,3}[0-9]\s{1,3}[0-9]')
FORCE = {1918715: ('S5', '上下标混写(x1 与 x² 同题，2x x1 2 断行)')}

con = sqlite3.connect(DB)
con.execute('PRAGMA busy_timeout=900000')
rows = con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.has_answer,r.name
                      FROM questions q JOIN resources r ON r.id=q.resource_id
                      WHERE q.pickable=1""").fetchall()

plan = []
cnt = {}
s3dump = []
for id_, rid, qt, st, an, ha, nm in rows:
    s = st or ''
    flat = re.sub(r'\s+', '', s)
    tbl = ('表' in flat) or bool(TAB.search(s))
    rs = []
    if len(S1.findall(s)) >= 2 and not tbl:
        rs.append('S1 公式层缺失(虚词洞>=2)')
    if S2.search(s) and not tbl:
        rs.append('S2 上下标炸行')
    if ('易错题' in (nm or '') and len(flat) <= 100 and '_' not in s and '＿' not in s
            and '？' not in flat and '?' not in flat and '(' not in flat and '（' not in flat
            and (ERR.search(flat) or ENTRY.search(flat))):
        rs.append('S3 易错点条目冒充题干')
        s3dump.append((id_, rid, qt, flat[:90], nm))
    a = re.sub(r'\s+', '', an or '')
    if qt == 'fill' and 0 < len(a) <= 3 and a.isalpha() and a.islower() and S4H.search(s):
        rs.append('S4 答案字段是公式字母碎片')
    if id_ in FORCE:
        rs.append('S5 %s' % FORCE[id_][1])
    if rs:
        plan.append({'id': id_, 'rid': rid, 'qtype': qt, 'stem': s[:220], 'ans': a,
                     'ha': ha, 'res': nm, 'reasons': rs})
        for r in rs:
            k = r.split(' ')[0]
            cnt[k] = cnt.get(k, 0) + 1

print('在池 %d ｜ 待出池 %d' % (len(rows), len(plan)))
for k, v in sorted(cnt.items()):
    print('  %s: %d' % (k, v))
print('\nS3 全部 %d 条：' % len(s3dump))
for x in s3dump:
    print('  #%-8d %-6d | %s | %s' % (x[0], x[1], x[3][:70], x[4][:38]))

REP = [1912283, 1931523, 1912894, 1913027, 1918715]
print('\n报题覆盖：')
ok = True
for qid in REP:
    f = [p for p in plan if p['id'] == qid]
    if not f:
        ok = False
    print('  #%-8d %s' % (qid, '/'.join(f[0]['reasons']) if f else '未命中！'))

json.dump(plan, open(os.path.join(EXP, '_d436_plan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n名单已写 data\\export\\_d436_plan.json')

if '--apply' not in sys.argv:
    print('\n（dry run，未写库）')
    sys.exit(0)

if not ok:
    print('报题未全覆盖，停止')
    sys.exit(1)

cur = con.cursor()
cur.execute("DROP TABLE IF EXISTS _d436_bak")
cur.execute("""CREATE TABLE _d436_bak AS
               SELECT id,resource_id,qtype,stem,answer,has_answer,pickable,substr(reason_str,1,0) AS r
               FROM questions LEFT JOIN (SELECT '' AS reason_str) WHERE 0""")
cur.execute("DROP TABLE IF EXISTS _d436_bak")
cur.execute("""CREATE TABLE _d436_bak(id INTEGER PRIMARY KEY, resource_id INT, qtype TEXT,
               stem TEXT, answer TEXT, has_answer INT, pickable INT)""")
ids = [p['id'] for p in plan]
qmarks = ','.join('?' * len(ids))
cur.execute("INSERT INTO _d436_bak SELECT id,resource_id,qtype,stem,answer,has_answer,pickable FROM questions WHERE id IN (%s)" % qmarks, ids)
bak_n = cur.execute('SELECT COUNT(*) FROM _d436_bak').fetchone()[0]
before_mb = cur.execute('SELECT COUNT(*) FROM manual_block').fetchone()[0]
for p in plan:
    cur.execute("INSERT OR REPLACE INTO manual_block(qid,reason,ts) VALUES(?,?,?)",
                (p['id'], 'D436 ' + '/'.join(p['reasons'])[:120], '2026-12-15'))
con.commit()
after_mb = cur.execute('SELECT COUNT(*) FROM manual_block').fetchone()[0]
print('备份 _d436_bak=%d ｜ manual_block %d -> %d' % (bak_n, before_mb, after_mb))
