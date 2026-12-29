# -*- coding: utf-8 -*-
"""D16 KPI 汇总：六项能力落地状态 + 量化提升"""
import os, sys, json, sqlite3, re
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
DB = os.path.join(ROOT, 'data', 'app.db')
PAT = r'D:\资料库\01 教学资源\初中\七年级\数学%'

c = sqlite3.connect(DB)
rows = {}
for st in ('parsed', 'noanswer', 'scanned', 'duplicate', 'failed'):
    n, q, a = c.execute(
        "select count(*), coalesce(sum(question_count),0), coalesce(sum(answer_count),0) "
        "from resources where path like ? and parse_status=?", (PAT, st)).fetchone()
    rows[st] = (n, q, a)
print('== Q7 目录现状 ==')
for k, v in rows.items():
    print('  %-10s %5d 卷 %7d 题 %7d 答' % (k, v[0], v[1], v[2]))
tot = c.execute("select count(*), coalesce(sum(question_count),0), coalesce(sum(answer_count),0) "
                "from resources where path like ?", (PAT,)).fetchone()
print('  合计       %5d 卷 %7d 题 %7d 答' % tot)

# 全库
all_q = c.execute("select count(*) from questions").fetchone()[0]
all_p = c.execute("select count(*) from questions where has_answer=1").fetchone()[0]
print('\n== 全库 == 题 %d / 有答案 %d (%.1f%%)' % (all_q, all_p, 100.0 * all_p / all_q))

# 卷面题数 vs 入库题数（无答案卷的损失量）
lost = 0
for rid, msg in c.execute("select id, parse_msg from resources where path like ? and parse_status='noanswer'", (PAT,)):
    m = re.search(r'卷面[^\d]*(\d+)\s*题', msg or '')
    if m:
        lost += int(m.group(1))
print('  noanswer 卷面题量合计约 %d 题（被闸拦下的可救量）' % lost)

json.dump({'q7': rows, 'total': tot, 'db_q': all_q, 'db_ans': all_p},
          open(os.path.join(ROOT, 'data', 'export', 'D16_kpi_20261210.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('\n-> data\\export\\D16_kpi_20261210.json')
