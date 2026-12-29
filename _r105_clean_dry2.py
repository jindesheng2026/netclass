# -*- coding: utf-8 -*-
"""P1 纯剥离 dry-run v2：行内抠引流片段（保留同行题干/图），栏目行整行删。不改库。"""
import sqlite3, os, csv, re, datetime
ROOT = r'E:\jin\netclass'; DB = os.path.join(ROOT,'data','app.db')
EXP = os.path.join(ROOT,'data','export'); TODAY = datetime.date.today().strftime('%Y%m%d')
DET = os.path.join(EXP, f'_r105_G7病害明细_{TODAY}.csv')

# 引流片段（行内替换，不删整行）；“微信”必须带号码或资料/课程/资讯/联系上下文
TRAIL = [
    re.compile(r'更多小学初中资料联系微信[:：]?\s*\d*'),
    re.compile(r'小学初中同步课程联系微信[:：]?\s*\d*'),
    re.compile(r'初中同步资料请加微信[:：]?\s*\d*'),
    re.compile(r'初中同步课程联系微信[:：]?\s*\d*'),
    re.compile(r'更多深圳中考升学资讯[^\n。；;]*?微信[:：]?\s*[A-Za-z0-9]+'),
    re.compile(r'加微信[:：]?\s*\d*'),
    re.compile(r'微信[:：]?\s*\d{5,}'),
    re.compile(r'QQ[:：]?\s*\d{5,}'),
    re.compile(r'第\s*\d+\s*页\s*[，,]\s*共\s*\d+\s*页[^\n。；;]*'),
    re.compile(r'密封线|装订线'),
]
# 打散后残留引流锚点；行内命中即截断其后
TRAIL_LOOSE = re.compile(r'同步课程|资料联系|升学资讯|加微|扫码')
PAGE_LOOSE = re.compile(r'第\s*\d+\s*页\s*[，,]\s*共\s*\d+\s*页')
# 栏目行（行首整行删）
SECTION = re.compile(
    r'^\s*[一二三四五六七八九十百]+\s*[、．.]\s*'
    r'(解答题|选择题|填空题|计算题|综合题|阅读题|实验题|探究题|创新作业|'
    r'计算能力每日一练|综合创新作业|基础演练|能力提升|应用题|证明题)[^\n]*$')
SECTION2 = re.compile(
    r'^\s*[一二三四五六七八九十]+\s*[、．.]\s*(选择|填空|计算|解答|判断|作图|操作|应用|阅读|实验|简答|综合|分析|探究)'
    r'[^\n]*(小题|题|分)[^\n]*$')
SCORE = re.compile(r'^\s*\d+\s*分[。.]?\s*$')

def strip_traffic_line(line):
    for p in TRAIL:
        line = p.sub('', line)
    return line

IMG_TAG = re.compile(r'【IMG:[^】]*】')
# 剥离后残留即判不干净：页码残片 / 引流锚点
RESIDUAL = re.compile(r'第\s*\d+\s*页\s*[，,]\s*共\s*\d+\s*页|同步课程|同步资料|资料联系|升学资讯|加微|扫码|微信[:：]?\s*\d')

def clean(text, drop_section):
    out, drops, hold = [], [], []
    for line in (text or '').split('\n'):
        if drop_section and (SECTION.match(line) or SECTION2.match(line)):
            drops.append(('栏目行', line.strip())); continue
        nl = line
        for p in TRAIL:
            nl = p.sub(' ', nl)
        nl = re.sub(r'[ \t]{2,}', ' ', nl).strip(' ，,、；;')
        if RESIDUAL.search(nl):
            # 剥离不干净，整行保留，转人工
            hold.append(line.strip()[:60]); out.append(line); continue
        if nl == '':
            drops.append(('空行', '')); continue
        if drop_section and SCORE.match(nl):
            drops.append(('分值残行', nl)); continue
        if nl != line: drops.append(('引流片段', line.strip()[:60]))
        out.append(nl)
    res = '\n'.join(out)
    res = re.sub(r'\n{3,}', '\n\n', res)
    return res, drops, hold

rows = {}
with open(DET, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['在池'] != '是' and True: pass
        if r['在池'] != '是': continue
        if r['桶码'] in ('B05_页脚卷名','B04b_解析引流尾行','B13_题干串下一大题'):
            rows.setdefault(int(r['题目id']), r)

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
out = os.path.join(EXP, f'_r105_P1剥离dryrun_v6_{TODAY}.csv')
hold_out = os.path.join(EXP, f'_r105_P1转回源剥离不干净_{TODAY}.csv')
n=0; per={}; empty=[]; hold_rows=[]
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题目id','桶码','字段','删除项','旧文','新文'])
    for qid,r in sorted(rows.items()):
        q=c.execute("SELECT stem,analysis FROM questions WHERE id=?",(qid,)).fetchone()
        if not q: continue
        b=r['桶码']
        if b in ('B05_页脚卷名','B13_题干串下一大题'):
            ns,ds,hh=clean(q['stem'], b=='B13_题干串下一大题')
            if hh: hold_rows.append((qid,b,'stem',' || '.join(hh)))
            if ds:
                w.writerow([qid,b,'stem',' | '.join(f'{k}:{v}' for k,v in ds),(q['stem'] or '').replace('\n',' ⏎ '),ns.replace('\n',' ⏎ ')])
                n+=1; per[b]=per.get(b,0)+1
                if len(re.sub(r'\s|【IMG:[^】]*】','',ns))<6: empty.append((qid,'stem',ns[:40]))
        if b=='B04b_解析引流尾行':
            na,da,hh=clean(q['analysis'], False)
            if hh: hold_rows.append((qid,b,'analysis',' || '.join(hh)))
            if da:
                w.writerow([qid,b,'analysis',' | '.join(f'{k}:{v}' for k,v in da),(q['analysis'] or '').replace('\n',' ⏎ '),na.replace('\n',' ⏎ ')])
                n+=1; per[b]=per.get(b,0)+1
c.close()
with open(hold_out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题目id','桶码','字段','剥离不干净行(转回源)'])
    for x in hold_rows: w.writerow(x)
print('改动行',n,per,'删空题干',empty,'转回源',len(hold_rows))
print(out); print(hold_out)
