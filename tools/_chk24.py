import csv, json, sqlite3, re
rows=[r for r in csv.DictReader(open(r'E:\jin\netclass\data\_标坏_选项串行_留档.csv',encoding='utf-8-sig')) if r['原因'].startswith('单选项')]
c=sqlite3.connect(r'E:\jin\netclass\data\app.db')
MARK=re.compile(r'[①②③④⑤]')
for r in rows:
    i=int(r['id'])
    op=c.execute('select options from questions where id=?',(i,)).fetchone()[0]
    ol=json.loads(op or '[]')
    bad=[(len(x),len(MARK.findall(x))) for x in ol if len(MARK.findall(x))>=2 and len(x)>40]
    print(i, '选项数%d'%len(ol), '可疑项:', bad, '|', [str(x)[:26] for x in ol])
