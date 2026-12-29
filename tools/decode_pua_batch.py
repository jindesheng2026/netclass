# -*- coding: utf-8 -*-
r"""decode_pua_batch.py —— 按 span 字体解码 Symbol 类 PUA
用法:
  python decode_pua_batch.py --dry          # 只出账与冲突表
  python decode_pua_batch.py --apply        # 写库（先备份到 CSV）
"""
import sys, os, csv, re, collections, json
sys.stderr = open('nul', 'w')
import fitz, sqlite3
from symbol_map import SYMBOL, MT_EXTRA

DB = r'E:\jin\netclass\data\app.db'
LIST = r'E:\jin\netclass\data\export\A级纯PUA卷_20261205.csv'
LOG = r'E:\jin\netclass\data\export\PUA解码_明细_20261205.csv'
SYMFONT = re.compile(r'symbol|mt-?extra|euclid|tiger', re.I)

def table_for(font):
    f = font.lower()
    if 'mt-extra' in f or 'mtextra' in f or 'mt extra' in f: return MT_EXTRA
    if 'euclid' in f or 'tiger' in f: return MT_EXTRA
    return SYMBOL

def main():
    apply = '--apply' in sys.argv
    c = sqlite3.connect(DB, timeout=180); c.text_factory = str; cur = c.cursor()
    vols = [r for r in csv.reader(open(LIST, encoding='utf-8-sig'))][1:]
    print('待处理卷 %d' % len(vols))
    log_new = not os.path.exists(LOG)
    lf = open(LOG, 'a', newline='', encoding='utf-8-sig'); lw = csv.writer(lf)
    if log_new: lw.writerow(['卷id', '卷名', '码位数', '冲突码位', '库内可替换字符', '替换后仍残留', '问题'])
    tot_ch = tot_ok = tot_conf = 0
    for rid, name, grade, subj, nq, pua in vols:
        rid = int(rid)
        path = cur.execute("select path from resources where id=?", (rid,)).fetchone()
        if not path or not path[0] or not os.path.exists(path[0]):
            lw.writerow([rid, name, 0, 0, 0, 0, 'PDF不在']); continue
        try: d = fitz.open(path[0])
        except Exception as e:
            lw.writerow([rid, name, 0, 0, 0, 0, '打不开']); continue
        seen = collections.defaultdict(collections.Counter)  # cp -> {char: count}
        for i in range(d.page_count):
            try: dd = d[i].get_text('dict')
            except Exception: continue
            for b in dd.get('blocks', []):
                for l in b.get('lines', []):
                    for sp in l.get('spans', []):
                        fn = sp.get('font', '')
                        if not SYMFONT.search(fn): continue
                        tab = table_for(fn)
                        for ch in sp.get('text', ''):
                            cp = ord(ch)
                            if 0xF020 <= cp <= 0xF0FF:
                                r = tab.get(cp - 0xF000)
                                if r: seen[cp][r] += 1
        d.close()
        mp = {}; conf = []
        for cp, cc in seen.items():
            if len(cc) == 1: mp[cp] = list(cc)[0]
            else:
                conf.append(cp); mp[cp] = cc.most_common(1)[0][0]
        # 库内替换
        qs = cur.execute("select id,stem,options,answer,analysis from questions where resource_id=?", (rid,)).fetchall()
        nch = nok = 0; left = 0
        newrows = []
        for qid, s, o, a, an in qs:
            chg = False; out = []
            for fld in (s, o, a, an):
                t = fld or ''; buf = []
                for ch in t:
                    cp = ord(ch)
                    if 0xF020 <= cp <= 0xF0FF:
                        nch += 1
                        if cp in mp: buf.append(mp[cp]); nok += 1
                        else: buf.append(ch); left += 1
                    else: buf.append(ch)
                if ''.join(buf) != t: chg = True
                out.append(''.join(buf))
            if chg: newrows.append((qid, out[0], out[1], out[2], out[3]))
        tot_ch += nch; tot_ok += nok; tot_conf += len(conf)
        lw.writerow([rid, name, len(mp), len(conf), nch, left,
                     ('冲突:%s' % ','.join('U+%04X' % x for x in conf[:6])) if conf else ''])
        if apply and newrows:
            for qid, s, o, a, an in newrows:
                cur.execute("update questions set stem=?,options=?,answer=?,analysis=? where id=?",
                            (s, o, a, an, qid))
            c.commit()
    lf.close()
    print('库内 PUA 字符 %d，可替换 %d (%.1f%%)，残留 %d' % (tot_ch, tot_ok, 100*tot_ok/max(tot_ch,1), tot_ch-tot_ok))
    print('冲突码位合计 %d' % tot_conf)
    print('明细 ->', LOG, '| apply =', apply)

if __name__ == '__main__':
    main()
