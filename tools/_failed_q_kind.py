# -*- coding: utf-8 -*-
"""failed 卷旧题分型：哪些是纯垃圾（可删），哪些像真题（别误删）"""
import sqlite3, sys, csv, re, collections
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id qid, q.resource_id rid, q.seq, q.qtype, q.has_answer, q.pickable,
       q.answer, length(q.stem) L, q.stem, r.name, r.subject
     FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='failed'""").fetchall()

def kind(r):
    s = (r['stem'] or '')
    if '\ufffd' in s or '(cid:' in s or len(re.findall(r'[^\u4e00-\u9fa5A-Za-z0-9\s，。、；：？！（）【】=+\-×÷<>≤≥△∠⊥∥°]', s)) > len(s) * 0.3:
        return '乱码'
    if r['L'] < 20:
        return '残句'
    if re.match(r'^\s*(注意|解[:：]|答[:：]|分析|【解析】|【答案】|故答案为|综上所述|考点)', s):
        return '解析残片'
    if r['L'] > 2500 and not re.search(r'求|计算|证明|判断|化简|？|\?', s):
        return '长讲义段'
    return '像真题'

cnt = collections.Counter()
for r in rows:
    cnt[kind(r)] += 1
print("分型:", dict(cnt))
print()
print("各型 × 有答案/pickable:")
for k in ('乱码', '残句', '解析残片', '长讲义段', '像真题'):
    sub = [r for r in rows if kind(r) == k]
    print("  %-5s %3d 道  有答案 %3d  可抽 %3d  可抽且有答案 %3d" % (
        k, len(sub), sum(1 for r in sub if r['has_answer']), sum(1 for r in sub if r['pickable']),
        sum(1 for r in sub if r['pickable'] and r['has_answer'])))
print()
print("像真题里的 8 条样本:")
for r in [x for x in rows if kind(x) == '像真题'][:8]:
    print("  #%s 卷%s %-4s 长%-5d 答%d 抽%d | %s" % (
        r['qid'], r['rid'], r['subject'], r['L'], r['has_answer'], r['pickable'],
        re.sub(r'\s+', ' ', r['stem'])[:64]))
print()
print("解析残片 4 条样本:")
for r in [x for x in rows if kind(x) == '解析残片'][:4]:
    print("  #%s 卷%s 长%d | %s" % (r['qid'], r['rid'], r['L'], re.sub(r'\s+', ' ', r['stem'])[:64]))
