import sys, csv, re, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
rows = list(csv.DictReader(open(r'E:\jin\netclass\data\待解析_语文英语_文档.csv', encoding='utf-8-sig')))
DOC = {'.doc','.docx','.pdf'}
PAPER = re.compile(r'期末|期中|月考|单元|模拟|一模|二模|三模|中考|真题|联考|统考|质量监测|学业水平|测试|试卷|试题|调研|阶段|适应性|毕业')
JUNK = re.compile(r'讲义|学案|教案|知识清单|知识点|考点|总结|归纳|背诵|提纲|专题|专项|培优|压轴|举一反三|全解|答案册|参考答案|每日一练|天天练|课时|作业|同步|答题卡|听力|词汇|作文|教材|计划|课件|导学|复习资料|汇编|目录|说明|分析|简报|作文本|教师用书|教学设计|命题|双向细目|评分标准|word版|使用说明')
keep, drop_junk, drop_ext = [], [], []
for r in rows:
    ext = (r['ext'] or '').lower()
    if ext not in DOC:
        drop_ext.append(r); continue
    nm = r['name'] or ''
    if JUNK.search(nm) or not PAPER.search(nm):
        drop_junk.append(r); continue
    keep.append(r)
from collections import Counter
print('原始 593 → 文档类', len(keep)+len(drop_junk), '，其中试卷口径', len(keep))
print('  非文档（ppt/表格/zip）', len(drop_ext), dict(Counter((x['subject'],(x['ext'] or '').lower()) for x in drop_ext)))
print('  试卷口径按科目/扩展:', dict(Counter((x['subject'],(x['ext'] or '').lower()) for x in keep)))
print('  被剔文档按科目:', dict(Counter(x['subject'] for x in drop_junk)))
out = r'E:\jin\netclass\data\待解析_语文英语_严格.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['id','name','path','ext','size','subject'])
    for r in keep: w.writerow([r['id'],r['name'],r['path'],r['ext'],r['size'],r['subject']])
with open(r'E:\jin\netclass\data\待解析_语文英语_剔除明细.csv','w',newline='',encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['id','name','reason'])
    for r in drop_junk: w.writerow([r['id'],r['name'],'教辅/非试卷'])
    for r in drop_ext: w.writerow([r['id'],r['name'],'非文档:'+(r['ext'] or '')])
print('清单 ->', out)
print('样例:')
for r in keep[:8]: print('  ', r['subject'], r['name'][:60])
