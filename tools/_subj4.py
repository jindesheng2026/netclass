import sys, re, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path,ext,size from resources where parse_status='pending' and coalesce(subject,'')=''")
PAPER = re.compile(r'期末|期中|月考|单元|模拟|一模|二模|三模|中考|真题|联考|统考|质量监测|学业水平|测试|试卷|试题|调研|阶段|毕业')
JUNK = re.compile(r'讲义|学案|教案|知识|考点|总结|归纳|背诵|提纲|专题|专项|培优|压轴|举一反三|全解|答案册|参考答案|每日一练|天天练|课时|作业|同步|答题卡|听力|词汇|作文|教材|计划|课件|导学|复习|汇编|目录|说明|分析|讲解')
oth=[]; pap=[]
for r in rows:
    p=r['path'] or ''; nm=r['name'] or ''
    if not ('初中' in p or '中考' in p): continue
    if JUNK.search(nm) or re.search(r'答题卡', nm): continue
    if PAPER.search(nm): pap.append(r)
    else: oth.append(r)
print('初中/中考 无卷型关键词的文档', len(oth))
for r in oth[:30]: print('  %-52s | %s' % ((r['name'] or '')[:50], (r['path'] or '')[-52:]))
print('全库空科目中带卷型关键词的 试卷', len(pap))
