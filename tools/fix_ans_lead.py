# -*- coding: utf-8 -*-
"""2026-12-02：选择题 answer 字段「开头字母 + 脏尾巴」清洗
判据（严）：
  1) 只处理 qtype in (choice, multi)
  2) answer 首字符是 A-D（可紧跟 . 、 , ． 空格 或直接结束）
  3) 开头连续字母数 <= 4，且去重后种类数 <= 选项数
  4) 只写 answer=提取出的字母串，has_answer=1；剩余文本含「解析」且原 analysis 为空时补进 analysis
用法：python tools/fix_ans_lead.py dry|run
"""
import os, sys, re, json, sqlite3

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
LEAD = re.compile(r'^([A-Da-d]{1,4})(?=[\s．.、,，:：】)\]]|$)')
BADTAIL = re.compile(r'^(解析|【解析】|【分析】|\[解析\])')

mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'
c = sqlite3.connect('data/app.db')
rows = c.execute("SELECT id, resource_id, qtype, answer, analysis, options FROM questions "
                 "WHERE qtype IN ('choice','multi') AND has_answer=0 "
                 "AND answer IS NOT NULL AND trim(answer)<>''").fetchall()

plan, skip = [], []
for qid, rid, qt, ans, ana, opts in rows:
    a = ans.strip()
    if '见解析' in a:
        skip.append((qid, '答案含见解析')); continue
    m = LEAD.match(a)
    if not m:
        skip.append((qid, '开头不是选项字母')); continue
    letters = m.group(1).upper()
    try:
        nopt = len(json.loads(opts or '[]'))
    except Exception:
        nopt = 4
    if nopt < 2:
        skip.append((qid, '选项数异常%d' % nopt)); continue
    if len(set(letters)) > nopt or max(letters) > chr(64 + nopt):
        skip.append((qid, '字母超出选项范围 %s/%d' % (letters, nopt))); continue
    tail = a[m.end():].strip(' 　:：.．、,，')
    new_ana = None
    if not (ana or '').strip() and len(tail) >= 15 and ('解析' in tail or len(tail) >= 30):
        new_ana = tail
    plan.append({'id': qid, 'rid': rid, 'qtype': qt, 'old': ans, 'letters': letters,
                 'tail_len': len(tail), 'ana': new_ana})

print('候选 %d 道，跳过 %d 道' % (len(rows), len(skip)))
print('可清洗 %d 道（其中补解析 %d 道）' % (len(plan), sum(1 for p in plan if p['ana'])))
for p in plan[:12]:
    print('  #%d %s → %-3s | 原值 %r | 尾巴 %d 字 | 补解析:%s'
          % (p['id'], p['qtype'], p['letters'], p['old'][:28], p['tail_len'], bool(p['ana'])))
from collections import Counter
print('按题型:', dict(Counter(p['qtype'] for p in plan)))
print('跳过原因:', dict(Counter(s[1].split(' ')[0] for s in skip)))

json.dump(plan, open('data/_ans_lead_plan.json', 'w', encoding='utf-8'), ensure_ascii=False)

if mode == 'run':
    bak = [{'id': p['id'], 'answer': p['old']} for p in plan]
    json.dump(bak, open('data/_ans_lead_fix_bak.json', 'w', encoding='utf-8'), ensure_ascii=False)
    n = na = 0
    for p in plan:
        if p['ana']:
            c.execute("UPDATE questions SET answer=?, analysis=?, has_answer=1 WHERE id=?",
                      (p['letters'], p['ana'], p['id'])); na += 1
        else:
            c.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?", (p['letters'], p['id']))
        n += 1
    rids = sorted({p['rid'] for p in plan if p['rid']})
    for rid in rids:
        k = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1", (rid,)).fetchone()[0]
        c.execute("UPDATE resources SET answer_count=? WHERE id=?", (k, rid))
    c.commit()
    auto = ("qtype IN ('choice','judge','multi') AND has_answer=1 AND opts_bad=0 AND cond_bad=0")
    print('\n写入 %d 道（补解析 %d 道），原值备份 data/_ans_lead_fix_bak.json' % (n, na))
    print('可自动判分题:', c.execute('SELECT COUNT(*) FROM questions WHERE ' + auto).fetchone()[0])
