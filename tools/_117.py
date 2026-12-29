import sys, re, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path,ext from resources where parse_status='pending' and stage='初中'")
JUNK = re.compile(r'讲义|学案|教案|知识|考点|总结|归纳|背诵|提纲|专题|专项|培优|压轴|举一反三|全解|答案册|参考答案|每日一练|天天练|课时|作业|同步|答题卡|听力|词汇|作文|教材|计划|课件|导学|复习|汇编|目录|说明|分析|讲解')
PAPER = re.compile(r'期末|期中|月考|单元|模拟|一模|二模|三模|中考|真题|联考|统考|质量监测|学业水平|测试|试卷|试题|调研|阶段|毕业')
oth=[r for r in rows if (r['ext'] or '').lower() in ('.doc','.docx','.pdf') and not JUNK.search(r['name'] or '') and not PAPER.search(r['name'] or '')]
print('初中段无卷型词文档', len(oth))
for r in oth[:20]: print('  ', (r['name'] or '')[:56], '|', (r['path'] or '')[-34:])
