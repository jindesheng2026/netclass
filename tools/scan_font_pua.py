# -*- coding: utf-8 -*-
r"""scan_font_pua.py —— 按字体名过滤，统计 Symbol 类字体里的 PUA 字符
用法: python scan_font_pua.py [起始序号] [条数]
输出: data\export\字体PUA_扫描.csv（追加）
"""
import sys, os, csv, collections, time
sys.stderr = open('nul', 'w')
import fitz, sqlite3, re

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\字体PUA_扫描.csv'
SYMFONT = re.compile(r'symbol|mt-?extra|euclid|tiger|mtextra|mt extra', re.I)

def pua(s):
    return [ch for ch in s if 0xE000 <= ord(ch) <= 0xF8FF]

def main():
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    c = sqlite3.connect(DB, timeout=180); c.text_factory = str
    rows = c.execute("""select distinct r.id,r.path from resources r
      where r.subject in ('数学','物理') and r.path is not null and r.path!=''
      order by r.id""").fetchall()
    # 只留含 PUA 的卷
    q = c.execute("""select distinct resource_id from questions
      where instr(stem,char(0xF03D))>0 or instr(stem,char(0xF02D))>0 or instr(stem,char(0xF0D0))>0
         or instr(stem,char(0xF056))>0 or instr(stem,char(0xF0B0))>0 or instr(analysis,char(0xF03D))>0""").fetchall()
    has = {x[0] for x in q}
    targets = [(rid, p) for rid, p in rows if rid in has]
    chunk = targets[start:start + n]
    print('候选卷 %d，本轮 %d（%d~%d）' % (len(targets), len(chunk), start, start + len(chunk)))
    t0 = time.time()
    fontcnt = collections.Counter()
    new = not os.path.exists(OUT)
    f = open(OUT, 'a', newline='', encoding='utf-8-sig')
    w = csv.writer(f)
    if new: w.writerow(['卷id', '字体名', '码位', '次数'])
    done = 0
    for rid, path in chunk:
        if not os.path.exists(path): continue
        try:
            d = fitz.open(path)
        except Exception:
            continue
        agg = collections.Counter()
        for i in range(d.page_count):
            try:
                dd = d[i].get_text('dict')
            except Exception:
                continue
            for b in dd.get('blocks', []):
                for l in b.get('lines', []):
                    for sp in l.get('spans', []):
                        chs = pua(sp.get('text', ''))
                        if not chs: continue
                        fn = sp.get('font', '')
                        fontcnt[fn] += len(chs)
                        if SYMFONT.search(fn):
                            for ch in chs: agg[(fn, ord(ch))] += 1
        d.close()
        for (fn, cp), k in agg.items():
            w.writerow([rid, fn, 'U+%04X' % cp, k])
        done += 1
    f.close()
    print('处理 %d 卷，用时 %.0fs' % (done, time.time() - t0))
    print('全部字体（PUA 字符数 top12）:')
    for fn, k in fontcnt.most_common(12): print('  %-40s %d' % (fn[:40], k))

main()
