# -*- coding: utf-8 -*-
"""统计非数理化题目的「不可组卷」规模与成因

口径与 pick_rules.py + build_pickable.py 一致：
  不可组卷 = pickable=0（题面判据/资源级压回） 或 卷在 pool_block 或 学段不在小学初中

输出：
  1. 总盘子与可组卷比例
  2. pickable=0 的主归因（互斥，按规则优先级取第一条失败）
  3. 按学科 × 主归因
  4. pickable=1 但被卷级/学段挡住的量
"""
import sqlite3, collections, sys

DB = r"E:\jin\netclass\data\app.db"
NONSTEM = "('语文','英语','道法','生物','历史','地理','科学','')"

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

# ---------- 1. 总盘子 ----------
print("=" * 78)
print("一、非数理化题量与可组卷状态")
print("=" * 78)
rows = con.execute("""
select coalesce(nullif(trim(r.subject),''),'(未标科目)') sj,
       count(*) n,
       sum(case when q.pickable=1 then 1 else 0 end) pk1,
       sum(case when q.pickable=0 then 1 else 0 end) pk0
from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s
group by sj order by n desc""" % NONSTEM).fetchall()
tot = collections.Counter()
print("  %-8s %8s %8s %8s" % ("学科", "题量", "pickable=1", "pickable=0"))
for r in rows:
    print("  %-8s %8d %8d %8d" % (r['sj'], r['n'], r['pk1'], r['pk0']))
    tot['n'] += r['n']; tot['pk1'] += r['pk1']; tot['pk0'] += r['pk0']
print("  %-8s %8d %8d %8d" % ("合计", tot['n'], tot['pk1'], tot['pk0']))

# ---------- 2. pickable=1 但被卷级/学段挡 ----------
print("\n" + "=" * 78)
print("二、pickable=1 但实际进不了组卷（卷级屏蔽 / 学段）")
print("=" * 78)
r = con.execute("""
select count(*) n from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s and q.pickable=1
  and exists (select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)
""" % NONSTEM).fetchone()
print("  卷在 pool_block（公式失效/视觉待重建）: %d 题" % r['n'])
for x in con.execute("""
select coalesce(pb.level,'-') lv, count(*) n, count(distinct r.id) vol
from questions q join resources r on r.id=q.resource_id
join pool_block pb on pb.rid=r.id and coalesce(pb.active,1)=1
where coalesce(r.subject,'') in %s and q.pickable=1 group by lv order by n desc""" % NONSTEM):
    print("      level=%s  %d 题 / %d 卷" % (x['lv'], x['n'], x['vol']))
r = con.execute("""
select count(*) n from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s and q.pickable=1
  and coalesce(trim(r.stage),'') not in ('小学','初中')
""" % NONSTEM).fetchone()
print("  学段不在小学/初中（高中等）: %d 题" % r['n'])
for x in con.execute("""
select coalesce(nullif(trim(r.stage),''),'(空)') st, count(*) n
from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s and q.pickable=1 group by st order by n desc""" % NONSTEM):
    print("      stage=%-8s %d" % (x['st'], x['n']))

# ---------- 3. pickable=0 主归因 ----------
print("\n" + "=" * 78)
print("三、pickable=0 的主归因（互斥，按规则优先级取第一条失败）")
print("=" * 78)
CASE = """
case
 when coalesce(trim(r.subject),'')='' then 'A1 未标科目'
 when coalesce(r.internal_only,0)=1 then 'A2 内部资料不出池'
 when coalesce(r.category,'')='教辅' then 'A3 教辅类'
 when coalesce(trim(r.dup_of),'')<>'' then 'A4 重复卷(dup_of)'
 when length(trim(q.stem))<8 then 'B1 题干过短(<8字)'
 when q.stem like '%典型例题%' or q.stem like '%知识梳理%' or q.stem like '%方法点拨%'
   or q.stem like '%考点归纳%' or q.stem like '%例题%' or q.stem like '%【例%' then 'B2 讲义/教辅话术'
 when length(q.stem)>150 and q.stem not like '%求%' and q.stem not like '%计算%'
   and q.stem not like '%解%' and q.stem not like '%证明%' and q.stem not like '%化简%'
   and q.stem not like '%判断%' and q.stem not like '%？%' and q.stem not like '%?%'
   and q.stem not like '%（%）' and q.stem not like '%（ ）%' then 'B3 长段落无提问词(讲义段)'
 when q.stem like '%如图%' and q.stem not like '%【IMG:%'
   and (q.images is null or q.images='' or q.images='[]') then 'B4 说如图但无图'
 when coalesce(q.opts_bad,0)=1 then 'B5 选项结构损坏(opts_bad)'
 when coalesce(q.cond_bad,0)=1 then 'B6 题级判废(cond_bad) ' || coalesce(q.cond_reason,'(无原因)')
 when q.qtype='choice' and coalesce(q.has_answer,0)=1 and trim(coalesce(q.answer,''))<>''
   and replace(replace(replace(replace(replace(upper(trim(q.answer)),'A',''),'B',''),'C',''),'D',''),'E','')<>''
   then 'B7 选择题答案非字母'
 when q.qtype='judge' and coalesce(q.has_answer,0)=1
   and upper(trim(coalesce(q.answer,''))) not in ('对','错','正确','错误','√','×','T','F','TRUE','FALSE','是','否')
   then 'B8 判断题答案非对错'
 when q.stem like '%见解析%' or q.stem like '%综上所述%' or q.stem like '%故答案为%'
   or q.stem like '%解析：%' then 'B9 题干含解析话术'
 when (length(q.stem)-length(replace(q.stem,'【IMG:','')))/6
    + (length(q.stem)-length(replace(q.stem,'【FIG:','')))/6 > 6 then 'B10 挂图超过6张'
 when length(q.stem)>case
   when q.qtype in ('solve','proof','解答','计算') then 2500
   when q.qtype='fill' then 800
   when q.qtype in ('judge','multi') then 600
   when r.subject='数学' then 320 else 800 end then 'B11 题干超长'
 when q.stem like '%【详解】%' or q.stem like '%【解答】%' or q.stem like '%【分析】%'
   or q.stem like '%【点睛】%' or q.stem like '原式=%' or q.stem like '【答案】%'
   then 'B12 题干是解答/解析'
 when q.stem like '%参考答案%' or q.stem like '%[参考答案]%' or q.stem like '%【参考答案】%'
   or q.stem like '%答案与解析%' or q.stem like '%【解析】%' then 'B13 题干含答案区标记'
 when q.stem like '%【答案】%' or q.stem like '%【考点】%' or q.stem like '%【点评】%'
   or q.stem like '%【小题详解】%' or q.stem like '答案：%' or q.stem like '答案:%'
   or q.stem like '解析：%' or q.stem like '解析:%' then 'B14 题干中段挂答案/考点'
 when q.stem like '测试范围：%' or q.stem like '考试范围：%' or q.stem like '难度系数：%'
   or q.stem like '命题人：%' or q.stem like '审核人：%' or q.stem like '满分：%'
   or q.stem like '考试时间：%' or q.stem like '答题时间：%' or q.stem like '注意事项：%'
   or q.stem like '试卷说明：%' then 'B15 卷首元信息当题'
 when q.stem like '%★例题%' or q.stem like '%★分析%' or q.stem like '%★练习%'
   or q.stem like '%例题精讲%' then 'B16 讲义例题符号版'
 when q.qtype='choice' and length(trim(coalesce(q.answer,'')))>2 then 'B17 选择题答案串过长'
 when q.stem like '%考试结束后%' or q.stem like '%考试期间%' or q.stem like '%命题范围%'
   or q.stem like '%本试卷%' or q.stem like '%考生%' then 'B18 卷首说明句'
 when length(q.stem)<40 and q.stem not like '%？%' and q.stem not like '%?%'
   and (q.stem like '选择性必修%' or q.stem like '必修%' or q.stem like '第_册%'
        or q.stem like '人教%' or q.stem like '北师大%' or q.stem like '苏教%'
        or q.stem like '沪教%' or q.stem like '粤教%' or q.stem like '鲁教%'
        or q.stem like '湘教%') then 'B19 教材/版本元信息独行'
 when q.stem like '%不得分%' or q.stem like '%错别字%' then 'B20 评分标准当题面'
 when q.stem like '本卷共%' then 'B21 卷首说明(本卷共)'
 when q.stem glob '[0-9]*' and length(q.stem)>10
   and substr(q.stem,1,12) like '%. %. %.%' then 'B22 题号刷屏乱码'
 when exists (select 1 from manual_block mb where mb.qid=q.id) then 'B23 人工判废名单'
 when instr(q.stem, char(65533))>0 then 'B24 题干含替换符(FFF D)'
 when instr(q.stem,'- + -')>0 then 'B25 运算符塌陷'
 else 'C0 其他(需回查)'
end"""
rows = con.execute("""
select %s as reason, count(*) n from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s and q.pickable=0 group by reason order by n desc""" % (CASE, NONSTEM)).fetchall()
sum0 = sum(r['n'] for r in rows)
print("  pickable=0 合计 %d" % sum0)
for r in rows:
    print("  %-46s %7d  %5.1f%%" % (r['reason'][:46], r['n'], 100.0 * r['n'] / max(sum0, 1)))

# ---------- 4. 学科 × 主归因 ----------
print("\n" + "=" * 78)
print("四、按学科拆分（每科 top 6 原因）")
print("=" * 78)
rows = con.execute("""
select coalesce(nullif(trim(r.subject),''),'(未标科目)') sj, %s as reason, count(*) n
from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s and q.pickable=0
group by sj, reason order by sj, n desc""" % (CASE, NONSTEM)).fetchall()
by = collections.OrderedDict()
for r in rows:
    by.setdefault(r['sj'], []).append((r['reason'], r['n']))
for sj, lst in by.items():
    t = sum(x[1] for x in lst)
    print("\n  【%s】不可组卷 %d 题" % (sj, t))
    for reason, n in lst[:6]:
        print("     %-44s %6d (%4.1f%%)" % (reason[:44], n, 100.0 * n / t))

con.close()
