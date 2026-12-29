# -*- coding: utf-8 -*-
"""非试卷（答题卡）落地核对：状态、列表、详情页、解析队列"""
import sys, os, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as A

con = sqlite3.connect(r"data\app.db")
print("状态分布:", con.execute("SELECT parse_status, COUNT(*) FROM resources GROUP BY 1 ORDER BY 2 DESC").fetchall())
print("解析队列（pending+failed）:",
      con.execute("SELECT COUNT(*) FROM resources WHERE parse_status IN ('pending','failed')").fetchone()[0])

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 845


def html(url):
    r = c.get(url)
    return r.status_code, r.get_data(as_text=True)


code, h = html('/library?q=答题卡')
print("资料库搜「答题卡」:", code, "命中条数(卷卡数量近似):", h.count('class="rcard"') or h.count('>答题卡'))
print("  出现「非试卷」标签:", '非试卷' in h)
code, h = html('/library?q=期末模拟卷')
print("资料库搜「期末模拟卷」（其中含答题卡卷）:", code, "非试卷标签出现:", '非试卷' in h)

code, h = html('/paper/1930')
print("答题卡卷 /paper/1930:", code, "含非试卷说明:", '这是答题卡' in h, "有开始考试:", '开始考试' in h)

code, h = html('/library?tab=aids')
print("教辅讲义 tab:", code, "含非试卷:", '非试卷' in h)
