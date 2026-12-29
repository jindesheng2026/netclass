import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
for ed in ['通用','通用版','未标注版本']:
    print('==',ed)
    for r in cur.execute("select name,stage,grade,subject from resources where edition=? order by random() limit 8",(ed,)): print('  ',r)
