import sys, os, sqlite3, re
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
os.chdir(r'E:\jin\netclass')
import app as A
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
q = c.execute('SELECT q.*, r.name rname FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=13577').fetchone()
with A.app.test_request_context():
    stem = str(A.render_q(q['stem'], q['resource_id']))
stem = re.sub(r'src="/media/(\d+)/([^"]+)"', lambda m: 'src="file:///E:/jin/netclass/data/media/%s/%s"' % (m.group(1), m.group(2)), stem)
html = """<!doctype html><meta charset=utf-8>
<style>body{font:17px/2.0 'Times New Roman',serif;margin:24px;max-width:840px}
.q-img{vertical-align:middle;}</style>
<div>%s</div>""" % stem
open(r'E:\jin\netclass\data\export\d9a_13577_local.html', 'w', encoding='utf-8').write(html)
print('ok', len(html))
