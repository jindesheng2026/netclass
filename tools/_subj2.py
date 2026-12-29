import sys, re, os, json
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path,ext,size from resources where parse_status='pending' and coalesce(subject,'')=''")
SUB = [('语文',['语文']),('英语',['英语']),('数学',['数学','奥数']),('物理',['物理']),('化学',['化学']),
       ('生物',['生物']),('历史',['历史']),('地理',['地理']),('道法',['道法','道德与法治']),('科学',['科学'])]
PAPER = re.compile(r'期末|期中|月考|单元|模拟|一模|二模|三模|中考|真题|联考|统考|质量监测|学业水平|测试|试卷|试题|调研|阶段|毕业')
JUNK = re.compile(r'讲义|学案|教案|知识|考点|总结|归纳|背诵|提纲|专题|专项|培优|压轴|举一反三|全解|答案册|参考答案|每日一练|天天练|课时|作业|同步|答题卡|听力|词汇|作文|教材|计划|课件|导学|复习|汇编|目录|说明|分析|讲解')
def stage(p):
    for k in ('小升初','小学','初中','中考','高中'):
        if k in p: return k
    return '其他'
def subject(r):
    p = r['path'] or ''; n = r['name'] or ''
    for sj, keys in SUB:
        if any(k in p for k in keys): return sj
    for sj, keys in SUB:
        if any(k in n for k in keys): return sj
    return '未识别'
from collections import Counter, defaultdict
st = Counter(); sj = Counter(); combo = Counter(); kind = Counter()
detail = defaultdict(int)
for r in rows:
    s = stage(r['path'] or ''); j = subject(r); ext=(r['ext'] or '').lower()
    nm = r['name'] or ''
    if ext in ('.jpg','.jpeg','.png','.gif','.bmp','.tif','.webp'): k='图片'
    elif ext in ('.mp3','.wav','.m4a','.mp4'): k='音视频'
    elif ext in ('.ppt','.pptx'): k='课件PPT'
    elif ext in ('.xls','.xlsx'): k='表格'
    elif ext in ('.zip','.rar','.7z'): k='压缩包'
    elif re.search(r'答题卡|答题纸', nm): k='答题卡'
    elif JUNK.search(nm): k='讲义/课件类'
    elif PAPER.search(nm): k='试卷'
    else: k='其他文档'
    st[s]+=1; sj[j]+=1; kind[k]+=1
    combo[(s,j)]+=1
print('=== 学段分布 ==='); 
for k,v in st.most_common(): print('  %-5s %d' % (k,v))
print('=== 科目分布（路径优先，其次卷名）===')
for k,v in sj.most_common(): print('  %-5s %d' % (k,v))
print('=== 文件类型分布 ===')
for k,v in kind.most_common(): print('  %-8s %d' % (k,v))
print('=== 学段 × 科目 ===')
for (s,j),v in sorted(combo.items(), key=lambda x:-x[1])[:16]: print('  %-5s %-5s %d' % (s,j,v))
