import sys; sys.stderr=open('nul','w')
import fitz,sqlite3,os,re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str
p=c.execute("select path from resources where id=732244").fetchone()[0]
d=fitz.open(p); FF=chr(0xFFFD)
found=[]
for i in range(d.page_count):
    rd=d[i].get_text('rawdict')
    for b in rd.get('blocks',[]):
        for l in b.get('lines',[]):
            for sp in l.get('spans',[]):
                for ch in sp.get('chars',[]):
                    if ch['c']==FF:
                        found.append((i,ch['bbox'],sp.get('font',''),sp.get('size',0)))
print('全卷 FFFD',len(found),'分布页:',sorted(set(f[0]+1 for f in found))[:20])
for f in found[:10]: print('  页%d bbox=%s font=%s %.1fpt'%(f[0]+1,[round(x,1) for x in f[1]],f[2],f[3]))
os.makedirs(r'E:\jin\netclass\data\export\fffd',exist_ok=True)
for k,(pi,bbox,font,size) in enumerate(found[:10]):
    pg=d[pi]; w=max(bbox[2]-bbox[0],2)
    r=fitz.Rect(bbox[0]-w*4,bbox[1]-size*0.3,bbox[2]+w*4,bbox[3]+size*0.3)
    pg.get_pixmap(clip=r,dpi=700).save(r'E:\jin\netclass\data\export\fffd\c%02d.png'%(k+1))
print('截 10 张 ok')
print('=== 库内 732244 含 FFFD 的题')
for qid,s in c.execute("select id,stem from questions where resource_id=732244"):
    if FF in (s or ''): print(' #%s %s'%(qid,re.sub(r'\s+',' ',s)[:120]))
