# -*- coding: utf-8 -*-
"""D264 答案清洗：
  1) 把 10 条脏补答案按备份回滚（old 值还原，has_answer 归 0）
  2) 对 66 道新增题的 answer 逐条判脏：题干回显、页眉单字、空壳、解析残片 → 清空留待补
  3) 同步 resources.answer_count / has_answer，打台账
用法：python tools/_d264_clean.py          只打印
      python tools/_d264_clean.py --apply  执行
"""
import sys, os, re, json, glob, sqlite3, time
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
bak = sorted(glob.glob(os.path.join(ROOT, 'data', 'backup', 'D264_入库_*.json')))[-1]
b = json.load(open(bak, encoding='utf-8'))
do = '--apply' in sys.argv
con = sqlite3.connect(DB, timeout=120)
con.row_factory = sqlite3.Row

# 已知脏的补答案（人工判定：题干回显 / 页眉单字 / 空壳）
BAD_FILL = [1144497, 1144511, 1144521, 1144528, 1144531,
            919438, 919440, 919443, 919444, 919445]

CH = re.compile(r'[\u4e00-\u9fa5]')


def norm(s):
    return re.sub(r'[\s\u3000\xa0]', '', s or '')


def dirty(stem, ans, qtype):
    a = (ans or '').strip()
    if not a:
        return False
    s = norm(stem)
    na = norm(a)
    if not na:
        return False
    # 选择题：必须是 A/B/C/D 组合
    if qtype in ('choice', 'multi'):
        if not re.match(r'^[A-D]{1,4}$', na):
            return True
        return False
    # 题干回显：答案与题干前 12 字相同，或答案里含题干前 10 字且占答案八成
    if len(na) >= 6 and na[:12] == s[:12]:
        return True
    if len(na) >= 10 and s[:10] and s[:10] in na and len(na) < len(s[:10]) * 3:
        return True
    if re.match(r'^(计算|化简|解方程|解不等式|证明|先化简|已知|如图|求|如果|若)', na):
        return True
    # 页眉/水印单字、双字（培/思/优/勤/学…）
    if len(na) <= 2 and not re.match(r'^[A-D0-9．.．\-+±√]+$', na):
        return True
    # 空壳小问
    if re.match(r'^（?[1-3]）?[．.、]?\s*（?[2-3]）?[．.、]?$', na):
        return True
    if len(CH.findall(na)) == 0 and len(na) > 40:
        return True
    if re.search(r'【(?:IMG|FIG):', a):
        return True
    return False


print('--- 回滚 10 条脏补答案 ---')
for qid in BAD_FILL:
    row = con.execute('SELECT id,resource_id,answer,has_answer FROM questions WHERE id=?', (qid,)).fetchone()
    old = ''
    for x in b['answer_filled']:
        if x['qid'] == qid:
            old = x['old'] or ''
    print('  qid%-8s rid%-6s 现:%r → 回:%r' % (qid, row['resource_id'], (row['answer'] or '')[:22], old))

print('\n--- 新增题答案审查 ---')
bad_new, good_new = [], []
for x in b['new']:
    q = con.execute('SELECT id,resource_id,qtype,stem,answer FROM questions WHERE id=?', (x['qid'],)).fetchone()
    if not q:
        continue
    if dirty(q['stem'], q['answer'], q['qtype']):
        bad_new.append(q)
    elif (q['answer'] or '').strip():
        good_new.append(q)
for q in bad_new:
    print('  脏 qid%-8s rid%-6s %-6s %r | 题干 %s'
          % (q['id'], q['resource_id'], q['qtype'], (q['answer'] or '')[:26], (q['stem'] or '')[:34].replace('\n', ' ')))
print('  新增题：脏答案 %d 条，保留答案 %d 条，无答案 %d 条'
      % (len(bad_new), len(good_new), len(b['new']) - len(bad_new) - len(good_new)))

if not do:
    print('\n（未写库，加 --apply 执行）')
    sys.exit()

tn = time.strftime('%Y-%m-%d %H:%M:%S')
for qid in BAD_FILL:
    old = ''
    for x in b['answer_filled']:
        if x['qid'] == qid:
            old = x['old'] or ''
    con.execute('UPDATE questions SET answer=?, has_answer=? WHERE id=?', (old, 1 if old.strip() else 0, qid))
    con.execute("INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)"
                " VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=excluded.sev,"
                " detail=excluded.detail,detected_at=excluded.detected_at,source=excluded.source,active=1",
                (qid, con.execute('SELECT resource_id FROM questions WHERE id=?', (qid,)).fetchone()['resource_id'],
                 'answer_rejected_d264', 1, '补入答案判为题干回显/页眉残片，已回滚', tn, 'd264'))
for q in bad_new:
    con.execute('UPDATE questions SET answer=NULL, has_answer=0 WHERE id=?', (q['id'],))
    con.execute("INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)"
                " VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=excluded.sev,"
                " detail=excluded.detail,detected_at=excluded.detected_at,source=excluded.source,active=1",
                (q['id'], q['resource_id'], 'answer_rejected_d264', 1,
                 '新解析答案判为残片/回显，置空待补', tn, 'd264'))
rids = {con.execute('SELECT resource_id FROM questions WHERE id=?', (qid,)).fetchone()['resource_id']
        for qid in BAD_FILL}
rids |= {q['resource_id'] for q in bad_new}
for rid in rids:
    con.execute('UPDATE resources SET answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1)'
                ' WHERE id=?', (rid, rid))
con.commit()
print('\n已回滚 %d 条、清空 %d 条，更新 %d 卷计数' % (len(BAD_FILL), len(bad_new), len(rids)))
con.close()
