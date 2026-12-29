# -*- coding: utf-8 -*-
"""非数理化题目「不可参与组卷」盘点（互斥归因，口径对齐 pick_rules/QUERY_WHERE）

不可组卷 = 不满足「pickable=1 且 卷不在 pool_block 且 学段∈小学初中」

按优先级取第一条命中的原因，互斥求和 = 不可组卷总数。
"""
import sqlite3, collections

DB = r"E:\jin\netclass\data\app.db"
NON = "('语文','英语','道法','生物','历史','地理','科学','')"

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

# 能进组卷池
OK = """(
  q.pickable=1
  AND coalesce(trim(r.stage),'') in ('小学','初中')
  AND NOT EXISTS (SELECT 1 FROM pool_block pb WHERE pb.rid=r.id AND coalesce(pb.active,1)=1)
)"""

print("=" * 80)
print("非数理化题目 · 可参与组卷 / 不可参与组卷")
print("=" * 80)
rows = con.execute("""
select coalesce(nullif(trim(r.subject),''),'(未标科目)') sj,
       count(*) n,
       sum(case when %s then 1 else 0 end) can,
       sum(case when %s then 0 else 1 end) cannot
from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s
group by sj order by n desc""" % (OK, OK, NON)).fetchall()
T = collections.Counter()
print("  %-10s %9s %9s %9s %7s" % ("学科", "题量", "可组卷", "不可组卷", "可用率"))
for r in rows:
    print("  %-10s %9d %9d %9d %6.1f%%" % (r['sj'], r['n'], r['can'], r['cannot'],
                                            100.0 * r['can'] / max(r['n'], 1)))
    T['n'] += r['n']; T['can'] += r['can']; T['cannot'] += r['cannot']
print("  %-10s %9d %9d %9d %6.1f%%" % ("合计", T['n'], T['can'], T['cannot'],
                                       100.0 * T['can'] / max(T['n'], 1)))

# 互斥归因
CASE = """
case
 when coalesce(trim(r.subject),'')='' then 'R1 未标科目（按学科组卷取不到）'
 when coalesce(trim(r.dup_of),'')<>'' then 'R2 重复卷（与正本同题，dup_of 指向别卷）'
 when coalesce(r.internal_only,0)=1 then 'R3 内部资料（internal_only，不对外组卷）'
 when coalesce(r.category,'')='教辅' then 'R4 教辅类资料'
 when coalesce(trim(r.stage),'') not in ('小学','初中') then
      'R5 学段不在小学初中（' || coalesce(nullif(trim(r.stage),''),'学段空') || '）'
 when exists (select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)
   then 'R6 卷级屏蔽（pool_block 公式失效/待视觉重建）'
 when coalesce(q.cond_bad,0)=1 then 'Q1 题级判废 ' || coalesce(q.cond_reason,'(无原因)')
 when coalesce(q.opts_bad,0)=1 then 'Q2 选项结构损坏（opts_bad）'
 when trim(q.stem)='（题干缺失，仅存答案与解析）' then 'Q3 占位题干（仅存答案与解析）'
 when length(trim(q.stem))<8 then 'Q4 题干过短（<8 字）'
 when q.stem like '%典型例题%' or q.stem like '%知识梳理%' or q.stem like '%方法点拨%'
   or q.stem like '%考点归纳%' or q.stem like '%例题%' or q.stem like '%【例%'
   or q.stem like '%★例题%' or q.stem like '%★分析%' or q.stem like '%★练习%'
   or q.stem like '%例题精讲%' then 'Q5 讲义/教辅话术'
 when q.stem like '作答选择题时%' or q.stem like '选择题每小题%'
   or q.stem like '非选择题必须%' or q.stem like '答卷前%'
   or q.stem like '%答题卡%' or q.stem like '%2B铅笔%'
   or q.stem like '%考生务必%' or q.stem like '%考生须%'
   then 'Q6 卷首答题须知当题'
 when length(q.stem)>150 and q.stem not like '%求%' and q.stem not like '%计算%'
   and q.stem not like '%解%' and q.stem not like '%证明%' and q.stem not like '%化简%'
   and q.stem not like '%判断%' and q.stem not like '%？%' and q.stem not like '%?%'
   and q.stem not like '%（%）' and q.stem not like '%（ ）%'
   then 'Q7 长段落无提问词（讲义段）'
 when q.stem like '%【详解】%' or q.stem like '%【解答】%' or q.stem like '%【分析】%'
   or q.stem like '%【点睛】%' or q.stem like '原式=%' or q.stem like '【答案】%'
   then 'Q8 题干本身是解答/解析'
 when q.stem like '%参考答案%' or q.stem like '%[参考答案]%' or q.stem like '%【参考答案】%'
   or q.stem like '%答案与解析%' or q.stem like '%【解析】%'
   or q.stem like '%【答案】%' or q.stem like '%【考点】%' or q.stem like '%【点评】%'
   then 'Q9 题干混入答案/解析区'
 when q.stem like '%见解析%' or q.stem like '%综上所述%' or q.stem like '%故答案为%'
   or q.stem like '%解析：%' or q.stem like '解析:%' or q.stem like '答案：%'
   or q.stem like '答案:%' or q.stem like '%解析 :%' or q.stem like '%答案 :%'
   then 'Q10 题干含解析/答案话术'
 when q.stem like '测试范围：%' or q.stem like '考试范围：%' or q.stem like '难度系数：%'
   or q.stem like '命题人：%' or q.stem like '审核人：%' or q.stem like '满分：%'
   or q.stem like '注意事项：%' or q.stem like '试卷说明：%' or q.stem like '本卷共%'
   or q.stem like '%考试结束后%' or q.stem like '%考试期间%'
   then 'Q11 卷首元信息当题'
 when length(q.stem)>case
   when q.qtype in ('solve','proof','解答','计算') then 2500
   when q.qtype='fill' then 800
   when q.qtype in ('judge','multi') then 600
   when r.subject='数学' then 320 else 800 end then 'Q12 题干超长（超题型上限）'
 when q.stem like '%不得分%' or q.stem like '%错别字%' then 'Q13 评分标准当题面'
 when (length(q.stem)-length(replace(q.stem,'【IMG:','')))/6
    + (length(q.stem)-length(replace(q.stem,'【FIG:','')))/6 > 6 then 'Q14 挂图超过 6 张'
 when q.stem like '%如图%' and q.stem not like '%【IMG:%'
   and (q.images is null or q.images='' or q.images='[]') then 'Q15 说「如图」但没有图'
 when q.qtype='choice' and length(trim(coalesce(q.answer,'')))>2
   and replace(replace(replace(replace(replace(upper(trim(coalesce(q.answer,''))),'A',''),'B',''),'C',''),'D',''),'E','')<>''
   then 'Q16 选择题答案不是 A-E 字母'
 when q.qtype='judge' and coalesce(q.has_answer,0)=1
   and upper(trim(coalesce(q.answer,''))) not in ('对','错','正确','错误','√','×','T','F','TRUE','FALSE','是','否')
   then 'Q17 判断题答案非对错'
 when instr(q.stem, char(65533))>0 then 'Q18 题干含乱码替换符'
 when instr(q.stem,'- + -')>0 then 'Q19 公式运算符塌陷'
 when exists (select 1 from manual_block mb where mb.qid=q.id) then 'Q20 人工判废名单'
 else 'Z9 其他（待回查）'
end"""

rows = con.execute("""
select %s as reason, count(*) n from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s and not %s
group by reason order by n desc""" % (CASE, NON, OK)).fetchall()
S = sum(r['n'] for r in rows)
print("\n" + "=" * 80)
print("不可组卷 %d 题的成因（互斥，按优先级取第一条）" % S)
print("=" * 80)
for r in rows:
    print("  %-50s %7d  %5.1f%%" % (r['reason'][:50], r['n'], 100.0 * r['n'] / max(S, 1)))

print("\n" + "=" * 80)
print("按学科 × 成因（每科 top 5）")
print("=" * 80)
rows = con.execute("""
select coalesce(nullif(trim(r.subject),''),'(未标科目)') sj, %s as reason, count(*) n
from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s and not %s
group by sj, reason order by sj, n desc""" % (CASE, NON, OK)).fetchall()
by = collections.OrderedDict()
for r in rows:
    by.setdefault(r['sj'], []).append((r['reason'], r['n']))
for sj, lst in by.items():
    t = sum(x[1] for x in lst)
    print("\n  【%s】不可组卷 %d 题" % (sj, t))
    for reason, n in lst[:5]:
        print("     %-46s %6d (%4.1f%%)" % (reason[:46], n, 100.0 * n / t))

con.close()
