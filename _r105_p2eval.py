# -*- coding: utf-8 -*-
"""批次2 高频卷评估：抽 PDF 文本测 cmap 坏密度，分处置路径。不改库。"""
import sqlite3, os, re, csv, datetime, warnings
warnings.filterwarnings('ignore')
import fitz
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
rows=list(csv.DictReader(open(os.path.join(EXP,f'_r105_P2高频卷分片_{TODAY}.csv'),encoding='utf-8-sig')))
BAD=re.compile(r'[íìîïïîïï]|�|Ä|£|þ|ý|||（[A-Za-z0-9 ]*）\s*$')
def baddensity(p):
    if not os.path.exists(p): return None,'源文件缺失'
    try:
        d=fitz.open(p); n=d.page_count
        t=d[min(5,n-1)].get_text()+d[min(n//2,n-1)].get_text()
        if not t.strip(): return 0,'纯图卷(无文本层)'
        bad=len(BAD.findall(t)); return bad/len(t),f'{n}页'
    except Exception as e:
        return None,f'打开失败 {e}'

out=[]
for r in rows:
    rid=int(r['rid']); n=int(r['病害题数']); bd=r['桶分布']
    res=con.execute("SELECT path FROM resources WHERE id=?",(rid,)).fetchone()
    dens,note=baddensity(res['path']) if res else (None,'无资源')
    b06=sum(int(x.split(':')[1]) for x in bd.split(';') if x.startswith('B06'))
    lead='B06乱码族' if b06/n>=0.5 else '引流/页脚'
    if dens is None: route='回源核文件'
    elif lead=='B06乱码族' and dens>0.02: route='文本层cmap坏：整卷重抽不救，列页图还原原型卷或评估出池'
    elif lead=='引流/页脚': route='规则剥离引流/页脚，剩余散落符号页图核'
    else: route='混合：引流规则剥 + 乱码题页图还原'
    out.append([rid,n,lead,bd,round(dens,3) if dens is not None else '',note,route,r['源卷名']])
fp=os.path.join(EXP,f'_r105_P2高频卷评估_{TODAY}.csv')
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['rid','病害题数','主导类型','桶分布','坏字符密度','源卷状态','处置路径','源卷名']); w.writerows(out)
import collections
c=collections.Counter(x[6].split('：')[0] for x in out)
print('高频卷',len(out)); [print(k,v) for k,v in c.items()]
print('->',fp)
con.close()
