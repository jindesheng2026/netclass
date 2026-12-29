# -*- coding: utf-8 -*-
"""给「计算训练」资料打业务标签 is_calc（与档案分类 category 解耦）
用法：
  python tools\tag_calc.py          # 只看统计
  python tools\tag_calc.py --run    # 建列 + 写标签
"""
import sqlite3, sys, os, time
DB = r'E:\jin\netclass\data\app.db'
RUN = '--run' in sys.argv

KW = ("(name like '%计算训练%' or name like '%计算题%' or name like '%计算专项%' "
      "or name like '%口算%' or name like '%速算%' or name like '%脱式%' or name like '%竖式%' "
      "or name like '%计算练习%' or name like '%计算能力%' or name like '%简便计算%' "
      "or name like '%解方程练习%' or name like '%计算过关%' or name like '%计算天天练%')")
WHERE = (f"{KW} and coalesce(subject,'')='数学' and stage in ('小学','初中') "
         f"and name not like '%答案%' and coalesce(ext,'') in ('.doc','.docx','.pdf')")

c = sqlite3.connect(DB, timeout=90); c.text_factory = str; cur = c.cursor()
cols = [r[1] for r in cur.execute("pragma table_info(resources)")]
if RUN and 'is_calc' not in cols:
    cur.execute("alter table resources add column is_calc integer default 0")
    c.commit()
    print('added column is_calc')

if 'is_calc' in cols or RUN:
    n = cur.execute(f"select count(*) from resources where {WHERE}").fetchone()[0]
    print('候选卷', n)
    print('按学段', cur.execute(f"select stage,count(*) from resources where {WHERE} group by 1").fetchall())
    print('按解析状态', cur.execute(f"select parse_status,count(*) from resources where {WHERE} group by 1 order by 2 desc").fetchall())
    q = cur.execute(f"""select count(q.id), sum(case when q.pickable=1 then 1 else 0 end),
        sum(case when q.has_answer=1 and q.pickable=1 then 1 else 0 end)
        from resources r left join questions q on q.resource_id=r.id where {WHERE}""").fetchone()
    print('题/可挑/可挑且有答案', q)
    if RUN:
        cur.execute("update resources set is_calc=0")
        cur.execute(f"update resources set is_calc=1 where {WHERE}")
        cur.execute("create index if not exists idx_r_calc on resources(is_calc)")
        c.commit()
        print('标记完成 is_calc=1:', cur.execute("select count(*) from resources where is_calc=1").fetchone()[0])
else:
    print('尚无 is_calc 列，加 --run 建列并写标签')
