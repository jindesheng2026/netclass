import sys, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name from resources where parse_msg='无卷型标记的文档，非试卷' and stage='初中'")
jj=[r for r in rows if '解析版' in (r['name'] or '') or 'word' in (r['name'] or '')]
print('其中“解析版/word”类', len(jj))
for r in jj: print('   ', (r['name'] or '')[:50])
