# -*- coding: utf-8 -*-
"""化简求值题答案自洽校验：答案形如「化简式，数值」，把题干给的 x、y 代入化简式，
看算出来是否等于答案给的数值。不等 → 答案串位或算错。只读题，不写库。"""
import sys, os, re, json, csv, ast
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import db

SUP = {'⁰':'**0','¹':'**1','²':'**2','³':'**3','⁴':'**4','⁵':'**5','⁶':'**6','⁷':'**7','⁸':'**8','⁹':'**9'}
def norm(e):
    e = e.replace('【IMG:', ' ')
    e = re.sub(r'【IMG:[^】]*】', '', e)
    for k, v in SUP.items():
        e = e.replace(k, v)
    e = (e.replace('×','*').replace('·','*').replace('÷','/').replace('−','-')
           .replace('－','-').replace('＋','+').replace('（','(').replace('）',')')
           .replace('　',' ').replace('＝','='))
    e = re.sub(r'\s+', '', e)
    e = e.rstrip('．。.;；,，')
    return e

ALLOW = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Num, ast.Constant, ast.Name,
         ast.Load, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.USub, ast.UAdd, ast.Mod)
def ev(expr, env):
    t = ast.parse(expr, mode='eval')
    for n in ast.walk(t):
        if not isinstance(n, ALLOW): raise ValueError('bad node %s' % type(n).__name__)
        if isinstance(n, ast.Name) and n.id not in env: raise ValueError('unknown var ' + n.id)
    return eval(compile(t, '<x>', 'eval'), {'__builtins__': {}}, env)

def frac(s):
    s = s.strip()
    m = re.fullmatch(r'(-?\d+)\s*/\s*(\d+)', s)
    if m: return int(m.group(1)) / float(m.group(2))
    return float(s)

VAR = re.compile(r'([a-zA-Z])\s*[=＝]\s*(-?\d+(?:\.\d+)?(?:/\d+)?)')
def env_of(stem):
    txt = re.sub(r'【IMG:[^】]*】', ' ', stem or '')
    d = {}
    for k, v in VAR.findall(txt):
        try: d[k] = frac(v)
        except Exception: pass
    return d

def parse_ans(ans):
    """返回 [(expr, num)]"""
    out = []
    a = norm(ans)
    a = re.sub(r'^[（(]\d+[）)]', '', a)
    for seg in re.split(r'[；;]', a):
        seg = seg.strip().strip('，,')
        if not seg: continue
        parts = re.split(r'[，,]', seg)
        if len(parts) < 2: continue
        num = parts[-1]
        expr = ','.join(parts[:-1])
        try:
            frac(num)
        except Exception:
            continue
        expr = re.sub(r'^[（(]\d+[）)]', '', expr)
        if not re.search(r'[a-zA-Z]', expr): continue
        out.append((expr, num))
    return out

rows = db.qall("""SELECT id, resource_id, stem, answer FROM questions
                  WHERE qtype IN ('solve','calc') AND answer LIKE '%，%'
                    AND (stem LIKE '%其中%' OR stem LIKE '%当%时%')""")
print('候选', len(rows), flush=True)
ok = bad = unparsed = 0
bad_list, samples = [], []
for r in rows:
    env = env_of(r['stem'])
    if not env or len(env) > 3: continue
    pairs = parse_ans(r['answer'])
    if not pairs: 
        unparsed += 1; continue
    for expr, num in pairs:
        if re.search(r'[a-zA-Z]', expr) and not set(re.findall(r'[a-zA-Z]', expr)) <= set(env):
            continue
        try:
            got = ev(norm(expr), env)
            want = frac(num)
        except Exception:
            unparsed += 1; break
        if abs(got - want) <= 1e-6 * max(1, abs(want)):
            ok += 1
        else:
            bad += 1
            bad_list.append({'qid': r['id'], 'rid': r['resource_id'],
                             '代入': json.dumps(env, ensure_ascii=False),
                             '答案式': expr, '算得': round(got, 6),
                             '答案值': num, '题干': re.sub(r'\s+',' ',(r['stem'] or ''))[:60]})
        break
print('自洽 %d，不自洽 %d，解析不了 %d' % (ok, bad, unparsed))
for b in bad_list[:15]:
    print('  #%d %s | %s 代入%s=%s，答案%s' % (b['qid'], b['题干'][:40], b['答案式'], b['代入'], b['算得'], b['答案值']))
json.dump(bad_list, open('data/_ans_value_bad.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('清单 data/_ans_value_bad.json')
