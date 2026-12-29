# -*- coding: utf-8 -*-
"""代值验算 v2：只吃「代值干净」的题，宁缺勿滥。
严格条件：x=-1 / y=2 这种整数或小数，前面不能是 √，后面不能紧跟数字、+ - / ^ √ \\ 等碎片字符。
"""
import sys, os, re, json, ast
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import db

SUP = {'⁰':'**0','¹':'**1','²':'**2','³':'**3','⁴':'**4','⁵':'**5','⁶':'**6','⁷':'**7','⁸':'**8','⁹':'**9'}
BAD_TAIL = set('0123456789+-−*/^√\\．.°x)' )
def clean(t):
    t = re.sub(r'【IMG:[^】]*】', ' ', t or '')
    return t

VAR = re.compile(r'([a-zA-Z])\s*[=＝]\s*(-?\d+(?:\.\d+)?)')
def env_strict(stem):
    t = clean(stem)
    d, good = {}, True
    for m in VAR.finditer(t):
        k, v = m.group(1), m.group(2)
        pre = t[max(0, m.start()-3):None] if False else t[max(0,m.start()-3):m.start()]
        post = t[m.end():m.end()+3]
        if '√' in pre or '\\' in pre or '^' in pre: good = False; break
        if post and post[0] in BAD_TAIL: good = False; break
        d[k] = float(v)
    return d if good else {}

SUPALL = '⁰¹²³⁴⁵⁶⁷⁸⁹'
def norm(e):
    e = clean(e)
    for k, v in SUP.items(): e = e.replace(k, v)
    e = (e.replace('×','*').replace('·','*').replace('÷','/').replace('−','-').replace('－','-')
           .replace('＋','+').replace('（','(').replace('）',')').replace('　','').replace('＝','='))
    return re.sub(r'\s+', '', e)

ALLOW = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Load,
         ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.USub, ast.UAdd)
def ev(expr, env):
    t = ast.parse(expr, mode='eval')
    for n in ast.walk(t):
        if not isinstance(n, ALLOW): raise ValueError('node')
        if isinstance(n, ast.Name) and n.id not in env: raise ValueError('var')
    return eval(compile(t, '<x>', 'eval'), {'__builtins__': {}}, env)

def num(s):
    s = s.strip()
    m = re.fullmatch(r'(-?\d+)\s*/\s*(\d+)', s)
    return int(m.group(1))/float(m.group(2)) if m else float(s)

def parse_ans(ans):
    a = norm(ans)
    out = []
    for seg in re.split(r'[；;]', a):
        seg = seg.strip('，,').strip()
        seg = re.sub(r'^[（(]\d+[）)]', '', seg)
        if not seg: continue
        parts = re.split(r'[，,]', seg)
        if len(parts) < 2: continue
        try: num(parts[-1])
        except Exception: continue
        expr = ','.join(parts[:-1]).lstrip('=').strip()
        if not re.search(r'[a-zA-Z]', expr): continue
        if not re.fullmatch(r'[0-9a-zA-Z+\-*/^().]+', expr): continue
        out.append((expr, parts[-1]))
    return out

rows = db.qall("""SELECT id, resource_id, stem, answer FROM questions
                  WHERE qtype IN ('solve','calc') AND answer LIKE '%，%'
                    AND (stem LIKE '%其中%' OR stem LIKE '%当%时%')""")
print('候选', len(rows))
stat = {'env空':0,'答案不成对':0,'变量越界':0,'求值失败':0,'自洽':0,'不自洽':0}
bad = []
for r in rows:
    env = env_strict(r['stem'])
    if not env or len(env) > 3:
        stat['env空'] += 1; continue
    pairs = parse_ans(r['answer'])
    if not pairs:
        stat['答案不成对'] += 1; continue
    expr, w = pairs[0]
    if not set(re.findall(r'[a-zA-Z]', expr)) <= set(env):
        stat['变量越界'] += 1; continue
    try:
        got, want = ev(norm(expr), env), num(w)
    except Exception:
        stat['求值失败'] += 1; continue
    if abs(got-want) <= 1e-6*max(1, abs(want)):
        stat['自洽'] += 1
    else:
        stat['不自洽'] += 1
        bad.append({'qid': r['id'], 'rid': r['resource_id'], 'esc': expr, 'var': env,
                    'got': round(got,4), 'ans': w, 'stem': re.sub(r'\s+',' ',clean(r['stem']))[:70]})
print(stat)
for b in bad[:20]:
    print('  #%d %s | 式:%s 代%s 算%s 答%s' % (b['qid'], b['stem'][:38], b['esc'], b['var'], b['got'], b['ans']))
json.dump(bad, open('data/_ans_value_bad2.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('存 data/_ans_value_bad2.json')
