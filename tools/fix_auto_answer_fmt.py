# -*- coding: utf-8 -*-
"""2026-12-02：可自动判分题的答案格式规范化
范围：has_answer=1 且 qtype in (choice,multi,judge) 且 opts_bad=0 cond_bad=0 的题
选择题：
  1) 已是 1-4 个 A-D 字母 → 合格，不动
  2) 开头是字母 + 脏尾巴 → 截断为字母；尾巴含「解析」且原 analysis 为空则补进 analysis
  3) 开头不是字母，但全文只有一处「故选：X」「答案：X」→ 取该字母
  4) 都不满足 → has_answer=0（不进自动判分），不动 answer
判断题：答案首字归一化 ✓✔√→√，✗✕×→×，正确/对→正确，错误/错→错误；判定不了 → has_answer=0
用法：python tools/fix_auto_answer_fmt.py dry|run
"""
import os, sys, re, json, sqlite3
from collections import Counter

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'
c = sqlite3.connect('data/app.db')
AUTO = "qtype IN ('choice','judge','multi') AND has_answer=1 AND opts_bad=0 AND cond_bad=0"

OK_L = re.compile(r'^[A-Da-d]{1,4}$')
# 只认「连续字母」或「字母用标点分隔」：B / ABD / B,C / A、B；空格分隔不算（a c B 这种是正文里的字母）
LEAD = re.compile(r'^([A-Da-d]{1,4}(?:\s*[,，、;；/]\s*[A-Da-d]){0,3})')
# 块后允许：结束 / 换行 / 中文句读 / 空格后跟非汉字（后续题答案粘连）
TAIL_OK = re.compile(r'^(?:$|[\s]*[\n\r。．，；：、)）]|[\s]+(?![一-龥A-Da-d]))')
PICK = re.compile(r'(?:故选|答案|应选|选)\s*[:：]?\s*([A-D])')
TRUE_SET = ('正确', '对', '√', '✓', '✔', 'T', 'True', '是')
FALSE_SET = ('错误', '错', '×', '✕', '✗', 'F', 'False', '否')

rows = c.execute('SELECT id,resource_id,qtype,answer,analysis,options FROM questions WHERE ' + AUTO).fetchall()
acts = []   # (id, kind, new_answer|None, new_ana|None)
stat = Counter()
for qid, rid, qt, ans, ana, opts in rows:
    a = (ans or '').strip()
    if qt in ('choice', 'multi'):
        if OK_L.match(a):
            stat['ch_ok'] += 1; continue
        m = LEAD.match(a)
        try:
            nopt = len(json.loads(opts or '[]'))
        except Exception:
            nopt = 4
        if m and TAIL_OK.match(a[m.end():]):
            raw = m.group(1)
            # 只留字母，去重保序（B,C → BC；B A → BA）
            letters = ''.join(dict.fromkeys(re.findall(r'[A-Da-d]', raw))).upper()
            if letters and len(letters) <= max(2, nopt) and max(letters) <= chr(64 + max(2, nopt)):
                tail = a[m.end():].strip(' 　:：.．、,，')
                new_ana = tail if (not (ana or '').strip() and len(tail) >= 15 and '解析' in tail) else None
                acts.append((qid, 'trunc', letters, new_ana)); stat['ch_trunc'] += 1
                continue
        hits = set(PICK.findall(a))
        if len(hits) == 1:
            acts.append((qid, 'pick', hits.pop(), None)); stat['ch_pick'] += 1
            continue
        acts.append((qid, 'off', None, None)); stat['ch_off'] += 1
    else:  # judge
        head = a[:2]
        if a in ('正确', '错误', '对', '错', '√', '×'):
            stat['jg_ok'] += 1; continue
        if head[:1] in ('√', '✓', '✔') or a.startswith('正确') or a.startswith('对'):
            acts.append((qid, 'norm', '√' if head[:1] in ('√', '✓', '✔') else '正确', None)); stat['jg_norm'] += 1
        elif head[:1] in ('×', '✕', '✗') or a.startswith('错误') or a.startswith('错'):
            acts.append((qid, 'norm', '×' if head[:1] in ('×', '✕', '✗') else '错误', None)); stat['jg_norm'] += 1
        elif a in ('T', 'True', '是'):
            acts.append((qid, 'norm', '正确', None)); stat['jg_norm'] += 1
        elif a in ('F', 'False', '否'):
            acts.append((qid, 'norm', '错误', None)); stat['jg_norm'] += 1
        else:
            acts.append((qid, 'off', None, None)); stat['jg_off'] += 1

print('可判分题 %d 道' % len(rows))
print('选择题：合格 %d，截断修复 %d，从「故选」提取 %d，无法修 %d'
      % (stat['ch_ok'], stat['ch_trunc'], stat['ch_pick'], stat['ch_off']))
print('判断题：合格 %d，符号归一 %d，无法修 %d' % (stat['jg_ok'], stat['jg_norm'], stat['jg_off']))
print('合计：修好 %d 道，撤销可判分 %d 道，修后约 %d 道'
      % (stat['ch_trunc'] + stat['ch_pick'] + stat['jg_norm'], stat['ch_off'] + stat['jg_off'],
         len(rows) - stat['ch_off'] - stat['jg_off']))
for a in acts[:6]:
    print('  样例', a)
json.dump([{'id': a[0], 'kind': a[1], 'new_answer': a[2], 'new_ana': a[3]} for a in acts],
          open('data/_auto_fmt_plan.json', 'w', encoding='utf-8'), ensure_ascii=False)

if mode == 'run':
    bak = [{'id': r[0], 'answer': r[3], 'analysis': r[4], 'has_answer': 1} for r in rows
           if r[0] in {a[0] for a in acts}]
    json.dump(bak, open('data/_auto_fmt_bak.json', 'w', encoding='utf-8'), ensure_ascii=False)
    n = 0
    rids = set()
    for qid, kind, na, nana in acts:
        if kind == 'off':
            c.execute('UPDATE questions SET has_answer=0 WHERE id=?', (qid,))
        elif kind == 'norm':
            c.execute('UPDATE questions SET answer=? WHERE id=?', (na, qid))
        elif kind == 'trunc':
            if nana:
                c.execute('UPDATE questions SET answer=?, analysis=? WHERE id=?', (na, nana, qid))
            else:
                c.execute('UPDATE questions SET answer=? WHERE id=?', (na, qid))
        else:
            c.execute('UPDATE questions SET answer=? WHERE id=?', (na, qid))
        n += 1
    for (rid,) in c.execute("SELECT DISTINCT resource_id FROM questions WHERE id IN (%s)"
                            % ','.join('?' * len(acts)), [a[0] for a in acts]):
        rids.add(rid)
    for rid in rids:
        k = c.execute('SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1', (rid,)).fetchone()[0]
        c.execute('UPDATE resources SET answer_count=? WHERE id=?', (k, rid))
    c.commit()
    print('\n写入 %d 条，涉及 %d 卷，原值备份 data/_auto_fmt_bak.json' % (n, len(rids)))
    print('修后可自动判分题:', c.execute('SELECT COUNT(*) FROM questions WHERE ' + AUTO).fetchone()[0])
    left = [r for r in c.execute('SELECT id,qtype,answer FROM questions WHERE ' + AUTO)
            if (r[1] in ('choice', 'multi') and not OK_L.match((r[2] or '').strip()))
            or (r[1] == 'judge' and (r[2] or '').strip() not in ('正确', '错误', '对', '错', '√', '×'))]
    print('仍不合规:', len(left))
