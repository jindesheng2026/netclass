import sys, re, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path,ext,subject,stage from resources where parse_status='pending'")
PAPER = re.compile(r'期末|期中|月考|单元|模拟|一模|二模|三模|中考|真题|联考|统考|质量监测|学业水平|测试|试卷|试题|调研|阶段|毕业')
JUNK = re.compile(r'讲义|学案|教案|知识|考点|总结|归纳|背诵|提纲|专题|专项|培优|压轴|举一反三|全解|答案册|参考答案|每日一练|天天练|课时|作业|同步|答题卡|听力|词汇|作文|教材|计划|课件|导学|复习|汇编|目录|说明|分析|讲解')
IMG={'.jpg','.jpeg','.png','.gif','.bmp','.tif','.webp'}
from collections import Counter, defaultdict
agg=defaultdict(Counter)
for r in rows:
    g=r['stage'] or '空'; nm=r['name'] or ''; ext=(r['ext'] or '').lower()
    if ext in IMG: k='图片'
    elif ext in ('.mp3','.wav','.m4a','.mp4'): k='音视频'
    elif ext in ('.ppt','.pptx'): k='课件PPT'
    elif ext in ('.xls','.xlsx'): k='表格'
    elif ext in ('.zip','.rar','.7z'): k='压缩包'
    elif ext in ('.doc','.docx','.pdf'):
        if re.search(r'答题卡|答题纸', nm): k='答题卡'
        elif JUNK.search(nm): k='讲义/教辅类'
        elif PAPER.search(nm): k='真试卷'
        else: k='无卷型词文档'
    else: k='其他'
    agg[g][k]+=1
for g in ('小学','初中','高中','空'):
    if g in agg:
        t=sum(agg[g].values())
        print('%s 合计 %d：%s' % (g, t, dict(agg[g].most_common())))
