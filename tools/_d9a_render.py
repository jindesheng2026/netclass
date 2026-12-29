import sys, os, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
os.chdir(r'E:\jin\netclass')
import app as A
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
q = c.execute('SELECT q.*, r.name rname FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=13577').fetchone()
with A.app.test_request_context():
    stem = str(A.render_q(q['stem'], q['resource_id']))
    ans = str(A.render_q(q['answer'] or '（无答案）', q['resource_id']))
html = """<!doctype html><meta charset=utf-8>
<style>body{font:16px/1.9 'Times New Roman',serif;margin:24px;max-width:820px}
.q-img{vertical-align:middle;} h4{color:#666;font-size:13px}</style>
<h4>卷 %s ｜ 第 %s 题 ｜ %s</h4><div>%s</div><hr><h4>答案</h4><div>%s</div>""" % (
    q['rname'], q['src_seq'], q['qtype'], stem, ans)
open(r'E:\jin\netclass\data\export\d9a_13577_render.html', 'w', encoding='utf-8').write(html)
print('html 写入，长度', len(html))
print('img 数:', stem.count('<img'))
