# -*- coding: utf-8 -*-
import sys, re, json
sys.path.insert(0,r'E:\jin\netclass')
import db
SKIP=re.compile(u'x³|x⁴|x⁵|xn|x5|x6|x7|x8')
LEAD=u'[，,；;（(）)【】＝=＋+﹣－−–\\-×\\*＞＜≥≤≠|\\s]'
def fix(s):
    if not s: return s
    # x1/x2/x3：后面不接字母数字即可（＝、＜、≠、逗号、结尾都行）
    s=re.sub(u'(?<![0-9A-Za-z])x1(?![0-9A-Za-z])', u'x₁', s)
    s=re.sub(u'(?<![0-9A-Za-z])x2(?![0-9A-Za-z])', u'x₂', s)
    s=re.sub(u'(?<![0-9A-Za-z])x3(?![0-9A-Za-z])', u'x₃', s)
    # x² 当 x₂：前面是标点/括号/运算符或行首，且后面不是字母数字
    s=re.sub(u'(?:(?<=^)|(?<=' + LEAD + u'))x²(?![0-9A-Za-z＝=])', u'x₂', s)
    s=re.sub(u'(?:(?<=^)|(?<=' + LEAD + u'))x²(?=[＝=][' + u'0-9√【﹣－−–\\-' + u'])', u'x₂', s)
    return s
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select id,options from questions where pickable=1
        and (options like '%x1＝%' or options like '%x1=%' or options like '%x1＞%' or options like '%x1＜%'
             or options like '%x1≠%' or options like '%x1﹣%' or options like '%x1-%' or options like '%x1+%'
             or options like '%x1＋%' or options like '%x1×%' or options like '%x1•%')""").fetchall()
    chg=[];skip=[]
    for qid,op in rows:
        try: arr=json.loads(op) if op else []
        except Exception: continue
        if not isinstance(arr,list): continue
        if SKIP.search(op): skip.append(qid); continue
        new=[fix(x) if isinstance(x,str) else x for x in arr]
        if new!=arr: chg.append((qid,arr,new))
    print('候选',len(rows),'跳过',len(skip),'将改',len(chg))
    # 检查改后是否仍残留裸 x1/x2/x²（不一致）
    bad=[]
    for qid,a,b in chg:
        for x,y in zip(a,b):
            if re.search(u'(?<![0-9A-Za-z₀-₉])x[12²]', y):
                bad.append((qid,y)); break
    print('改后仍残留裸 x 的题',len(bad))
    for qid,y in bad[:10]: print(' !',qid,y[:100])
    print('--- 前 12 条差异 ---')
    for qid,a,b in chg[:12]:
        print('==',qid)
        for x,y in zip(a,b):
            if x!=y: print('  -',x[:90]); print('  +',y[:90])
