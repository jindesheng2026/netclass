# -*- coding: utf-8 -*-
"""生成 D264 入库结果总表（修正：日志解析 + 目标 rid 映射 + 入库白名单）"""
import sys, os, re, csv, json, glob, sqlite3, time
sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'E:\jin\netclass'
EXP = os.path.join(ROOT, 'data', 'export')
DB = os.path.join(ROOT, 'data', 'app.db')
rep = sorted(glob.glob(os.path.join(EXP, 'D264_20卷报告_*.csv')))[-1]
log = os.path.join(EXP, '_d264_apply_run.txt')
bak = sorted(glob.glob(os.path.join(ROOT, 'data', 'backup', 'D264_入库_*.json')))[-1]
b = json.load(open(bak, encoding='utf-8'))

# 入库白名单（从 apply 脚本读）
src = open(os.path.join(ROOT, 'tools', '_d264_apply.py'), encoding='utf-8').read()
APPLY_RIDS = [int(x) for x in re.findall(r'\d{4,6}', re.search(r'APPLY_RIDS\s*=\s*\[([^\]]*)\]', src).group(1))]
print('APPLY_RIDS %s' % APPLY_RIDS)

# 卷 → 实际写入 rid（答案卷配到原卷）
MAP = {}
for ln in open(log, encoding='utf-8', errors='ignore'):
    m = re.match(r'^(\d{4,6})\s+→(\d{4,6})', ln)
    if m:
        MAP[int(m.group(1))] = int(m.group(2))

per_log = {}
for ln in open(log, encoding='utf-8', errors='ignore'):
    m = re.match(r'^(\d{4,6})\s+→(\d{4,6})', ln)
    if not m:
        continue
    tgt = int(m.group(2))
    g = lambda k: int(re.search(k + r'(\d+)', ln).group(1)) if re.search(k + r'(\d+)', ln) else 0
    per_log[tgt] = dict(kind=(re.search(r'→\d+\s+(\w+)', ln) or [None, ''])[1],
                        seq=(re.search(r'序号(\S+)', ln) or [None, ''])[1],
                        cov=g('对照'), lib=g('库里'), matched=g('匹配'),
                        add=g('新增'), skip=g('重复跳过'), fill=g('补答案'), img=g('图'))

newc, fillc = {}, {}
for x in b['new']:
    newc[x['rid']] = newc.get(x['rid'], 0) + 1
for x in b['answer_filled']:
    fillc[x['rid']] = fillc.get(x['rid'], 0) + 1

ROLLBACK = {7458: 5, 56788: 5}
rows = list(csv.DictReader(open(rep, encoding='utf-8-sig')))
con = sqlite3.connect(DB, timeout=120)
con.row_factory = sqlite3.Row
out = []
for r in rows:
    rid0 = int(r['rid'])
    tgt = MAP.get(rid0, rid0)
    ing = '是' if rid0 in APPLY_RIDS else '否'
    L = per_log.get(tgt, {})
    q = con.execute('SELECT COUNT(*) c, SUM(has_answer) a, SUM(pickable) p FROM questions WHERE resource_id=?',
                    (tgt,)).fetchone()
    name = r['卷名']
    if tgt != rid0:
        r0 = con.execute('SELECT name FROM resources WHERE id=?', (tgt,)).fetchone()
        name = '%s →%d %s' % (name, tgt, (r0['name'] if r0 else ''))
    out.append(dict(
        rid=rid0, 卷名=name, 卷型=r['卷型'], 判定=r['判定'], 结论=r['结论'], 入库=ing,
        新增题=L.get('add', 0), 补答案有效=max(0, fillc.get(tgt, 0) - ROLLBACK.get(tgt, 0)),
        补答案回滚=ROLLBACK.get(tgt, 0), 重复跳过=L.get('skip', 0), 搬图=L.get('img', 0),
        库内题数=int(q['c'] or 0), 有答案=int(q['a'] or 0), 可抽=int(q['p'] or 0),
        备注=(r['备注'] or '')[:70]))

ts = time.strftime('%Y%m%d_%H%M%S')
p = os.path.join(EXP, 'D264_入库结果_%s.csv' % ts)
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    for o in out:
        w.writerow(o)

print(p)
print('%-7s %-6s %-9s %-4s %-5s %-5s %-5s %-5s %-5s %-5s %-5s' %
      ('rid', '卷型', '判定', '入', '新增', '补有效', '回滚', '跳过', '搬图', '库内', '可抽'))
for o in out:
    print('%-7d %-6s %-9s %-4s %-5d %-5d %-5d %-5d %-5d %-5d %-5d' %
          (o['rid'], o['卷型'], o['判定'], o['入库'], o['新增题'], o['补答案有效'],
           o['补答案回滚'], o['重复跳过'], o['搬图'], o['库内题数'], o['可抽']))
tot = {k: sum(o[k] for o in out) for k in ('新增题', '补答案有效', '补答案回滚', '重复跳过', '搬图')}
print('\n合计：入库 %d 卷｜新增 %d 题｜补答案有效 %d｜回滚 %d｜重复跳过 %d｜搬图 %d'
      % (sum(1 for o in out if o['入库'] == '是'), tot['新增题'], tot['补答案有效'],
         tot['补答案回滚'], tot['重复跳过'], tot['搬图']))
