import sys; sys.stderr=open('nul','w')
import fitz,sqlite3,os
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str
p=c.execute("select path from resources where id=732244").fetchone()[0]
d=fitz.open(p); print('页数',d.page_count)
FF=chr(0xFFFD)
found=[]
for i in range(min(d.page_count,4)):
    rd=d[i].get_text('rawdict')
    for b in rd.get('blocks',[]):
        for l in b.get('lines',[]):
            for sp in l.get('spans',[]):
                txt=''.join(ch['c'] for ch in sp.get('chars',[]))
                if FF in txt:
                    for ch in sp['chars']:
                        if ch['c']==FF: found.append((i,ch['bbox'],sp.get('font',''),ch['origin']))
print('前4页 FFFD 数',len(found))
for f in found[:10]: print('  页%d bbox=%s font=%s'%(f[0]+1,[round(x,1) for x in f[1]],f[2]))
# 截前10个：整行加宽，便于看上下文
os.makedirs(r'E:\jin\netclass\data\export\fffd',exist_ok=True)
for k,(pi,bbox,font,org) in enumerate(found[:10]):
    pg=d[pi]
    r=fitz.Rect(bbox[0]-60,bbox[1]-4,bbox[2]+60,bbox[3]+4)
    pg.get_pixmap(clip=r,dpi=600).save(r'E:\jin\netclass\data\export\fffd\c%02d.png'%(k+1))
print('已截 10 张 -> data\\export\\fffd\\')
