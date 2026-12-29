import sys, re, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path,ext,size,subject from resources where parse_status='pending' and stage='初中'")
PAPER = re.compile(r'期末|期中|月考|单元|模拟|一模|二模|三模|中考|真题|联考|统考|质量监测|学业水平|测试|试卷|试题|调研|阶段|毕业')
JUNK = re.compile(r'讲义|学案|教案|知识|考点|总结|归纳|背诵|提纲|专题|专项|培优|压轴|举一反三|全解|答案册|参考答案|每日一练|天天练|课时|作业|同步|答题卡|听力|词汇|作文|教材|计划|课件|导学|复习|汇编|目录|说明|分析|讲解')
DOC={'.doc','.docx','.pdf'}
from collections import Counter
c=Counter(); cand=[]
for r in rows:
    ext=(r['ext'] or '').lower(); nm=r['name'] or ''
    if ext not in DOC: c['非文档']+=1; continue
    if re.search(r'答题卡|答题纸', nm): c['答题卡']+=1; continue
    if JUNK.search(nm): c['讲义类']+=1; continue
    if not PAPER.search(nm): c['无卷型词']+=1; continue
    cand.append(r); c['试卷']+=1
print('初中段 pending', len(rows), dict(c))
print('按科目:', dict(Counter(r['subject'] for r in cand)))
with open('data/待解析_初中段_试卷.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','name','path','ext','size'])
    for r in cand: w.writerow([r['id'],r['name'],r['path'],r['ext'],r['size']])
for r in cand[:12]: print('  ', r['subject'], (r['name'] or '')[:56])
