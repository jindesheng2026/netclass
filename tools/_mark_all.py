import sys, re, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path,ext,subject,stage from resources where parse_status='pending'")
PAPER = re.compile(r'期末|期中|月考|单元|模拟|一模|二模|三模|中考|真题|联考|统考|质量监测|学业水平|测试|试卷|试题|调研|阶段|毕业')
JUNK = re.compile(r'讲义|学案|教案|知识|考点|总结|归纳|背诵|提纲|专题|专项|培优|压轴|举一反三|全解|答案册|参考答案|每日一练|天天练|课时|作业|同步|答题卡|听力|词汇|作文|教材|计划|课件|导学|复习|汇编|目录|说明|分析|讲解')
IMG={'.jpg','.jpeg','.png','.gif','.bmp','.tif','.webp'}
from collections import Counter
n=Counter(); real_paper=[]
for r in rows:
    g=r['stage'] or ''; nm=r['name'] or ''; ext=(r['ext'] or '').lower()
    if g in ('小学',) or '小升初' in (r['path'] or ''):
        msg='小学/小升初，不纳入初中题库'; n['小学段']+=1
    elif g=='高中':
        msg='高中段，不纳入初中题库'; n['高中段']+=1
    else:
        if ext in IMG: msg='图片扫描件，按严格口径不入库'; n['图片']+=1
        elif ext in ('.mp3','.wav','.m4a','.mp4'): msg='音视频，非试卷'; n['音视频']+=1
        elif ext in ('.ppt','.pptx'): msg='课件PPT，不是试卷'; n['课件PPT']+=1
        elif ext in ('.xls','.xlsx'): msg='表格文件，不是试卷'; n['表格']+=1
        elif ext in ('.zip','.rar','.7z'): msg='压缩包，需解包再入库'; n['压缩包']+=1
        elif re.search(r'答题卡|答题纸', nm): msg='答题卡，不是试卷'; n['答题卡']+=1
        elif re.search(r'例题精讲|知识串讲|素材|例题', nm): msg='例题精讲/素材，不是整卷'; n['例题素材']+=1
        elif re.search(r'[（(]\d[）)]\s*\.(docx?|pdf)$', nm): msg='重复副本（正本已入库）'; n['重复副本']+=1
        elif JUNK.search(nm): msg='讲义/教辅，不是整卷'; n['讲义教辅']+=1
        elif PAPER.search(nm): msg='__KEEP__'; n['真试卷']+=1
        else: msg='无卷型标记的文档，非试卷'; n['其他文档']+=1
    if msg=='__KEEP__':
        real_paper.append(r); continue
    db.execute("update resources set parse_status='skipped', parse_msg=?, internal_only=1 where id=?", (msg, r['id']))
print('标记结果:', dict(n))
print('保留下来的真试卷:', len(real_paper))
for r in real_paper: print('   ', r['subject'], (r['name'] or '')[:56])
print('全库 pending 剩余:', db.q1("select count(*) n from resources where parse_status='pending'")['n'])
