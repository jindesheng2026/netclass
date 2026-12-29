import sys,sqlite3,re
sys.path.insert(0,'E:\\jin\\netclass')
import app as A
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
ids=[1295224,1228204,1243253,1246982,1210428,1261491,1273582]
with A.app.test_request_context('/'):
    for i in ids:
        r=c.execute("select resource_id,stem from questions where id=?",(i,)).fetchone()
        if not r: print(i,'缺失'); continue
        html=A.render_q(r[1] or '',r[0])
        styles=re.findall(r'style="([^"]*)"',html)
        print("#%d 卷%d 图%d -> %s"%(i,r[0],html.count('<img'),styles[:4]))
