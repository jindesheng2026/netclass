# -*- coding: utf-8 -*-
r"""
symbol_map.py —— MathType/Symbol 字体 PUA 解码（干跑版）
只有明确落在 Symbol / MT Extra 字体上的 U+F0xx 才动手，其他一律不动。
用法：
    python symbol_map.py --dry          # 只出账，不写库
    python symbol_map.py --sample 20    # 额外打印前后对照
"""
import sqlite3, re, sys, json, collections

DB = r'E:\jin\netclass\data\app.db'

# ---------- Adobe Symbol (0x20-0xFF) ----------
SYMBOL = {
 0x20:' ',0x21:'!',0x22:'∀',0x23:'#',0x24:'∃',0x25:'%',0x26:'&',0x27:'∋',
 0x28:'(',0x29:')',0x2A:'∗',0x2B:'+',0x2C:',',0x2D:'−',0x2E:'.',0x2F:'/',
 0x3A:':',0x3B:';',0x3C:'<',0x3D:'=',0x3E:'>',0x3F:'?',0x40:'≅',
 0x41:'Α',0x42:'Β',0x43:'Χ',0x44:'Δ',0x45:'Ε',0x46:'Φ',0x47:'Γ',0x48:'Η',
 0x49:'Ι',0x4A:'ϑ',0x4B:'Κ',0x4C:'Λ',0x4D:'Μ',0x4E:'Ν',0x4F:'Ο',0x50:'Π',
 0x51:'Θ',0x52:'Ρ',0x53:'Σ',0x54:'Τ',0x55:'Υ',0x56:'ς',0x57:'Ω',0x58:'Ξ',
 0x59:'Ψ',0x5A:'Ζ',0x5B:'[',0x5C:'∴',0x5D:']',0x5E:'⊥',0x5F:'_',0x60:'‾',
 0x61:'α',0x62:'β',0x63:'χ',0x64:'δ',0x65:'ε',0x66:'φ',0x67:'γ',0x68:'η',
 0x69:'ι',0x6A:'ϕ',0x6B:'κ',0x6C:'λ',0x6D:'μ',0x6E:'ν',0x6F:'ο',0x70:'π',
 0x71:'θ',0x72:'ρ',0x73:'σ',0x74:'τ',0x75:'υ',0x76:'ϖ',0x77:'ω',0x78:'ξ',
 0x79:'ψ',0x7A:'ζ',0x7B:'{',0x7C:'|',0x7D:'}',0x7E:'∼',
 0xA0:'€',0xA1:'ϒ',0xA2:'′',0xA3:'≤',0xA4:'⁄',0xA5:'∞',0xA6:'ƒ',
 0xA7:'♣',0xA8:'♦',0xA9:'♥',0xAA:'♠',0xAB:'↔',0xAC:'←',0xAD:'↑',0xAE:'→',
 0xAF:'↓',0xB0:'°',0xB1:'±',0xB2:'″',0xB3:'≥',0xB4:'×',0xB5:'∝',0xB6:'∂',
 0xB7:'•',0xB8:'÷',0xB9:'≠',0xBA:'≡',0xBB:'≈',0xBC:'…',0xBD:'|',0xBE:'—',
 0xBF:'↵',0xC0:'ℵ',0xC1:'ℑ',0xC2:'ℜ',0xC3:'℘',0xC4:'⊗',0xC5:'⊕',0xC6:'∅',
 0xC7:'∩',0xC8:'∪',0xC9:'⊃',0xCA:'⊇',0xCB:'⊄',0xCC:'⊂',0xCD:'⊆',0xCE:'∈',
 0xCF:'∉',0xD0:'∠',0xD1:'∇',0xD2:'®',0xD3:'©',0xD4:'™',0xD5:'∏',0xD6:'√',
 0xD7:'⋅',0xD8:'¬',0xD9:'∧',0xDA:'∨',0xDB:'⇔',0xDC:'⇐',0xDD:'⇑',0xDE:'⇒',
 0xDF:'⇓',0xE0:'◊',0xE1:'⟨',0xE2:'®',0xE3:'©',0xE4:'™',0xE5:'∑',
 0xE6:'⎛',0xE7:'⎜',0xE8:'⎝',0xE9:'⎡',0xEA:'⎢',0xEB:'⎣',0xEC:'⎧',
 0xED:'⎨',0xEE:'⎩',0xEF:'⎪',0xF1:'⟩',0xF2:'∫',0xF3:'⌠',0xF4:'⎮',0xF5:'⌡',
}

# ---------- MT Extra / EuclidExtra（MathType 自带扩展符号）----------
# 已通过 738216 上下文核实：0x20=∠ 0x50=∵? 0x51=∴? 0x56=△
MT_EXTRA = {
 0x20:'∠',0x21:'∇',0x22:'®',0x23:'©',0x24:'™',0x25:'∏',0x26:'∐',0x27:'∑',
 0x50:'∵',0x51:'∴',0x52:'⌢',0x53:'⌣',0x54:'≟',0x55:'≐',0x56:'△',0x57:'□',
 0x58:'○',0x59:'◇',0x5A:'★',0x5B:'☆',0x5C:'⊕',0x5D:'⊖',0x5E:'⊗',0x5F:'⊘',
}

# 大括号/圆括号拼件 -> 合并成单一符号
BRACKET_MERGE = {
 '⎧':'{','⎨':'','⎩':'','⎪':'','⎡':'[','⎢':'','⎣':'','⎛':'(','⎜':'','⎝':'',
 '⌠':'','⎮':'','⌡':'','⎰':'','⎱':'','⎲':'','⎳':'','⎫':'}','⎬':'','⎭':'',
}

HIGH_CONF = set(range(0x28,0x2E)) | {0x3C,0x3D,0x3E} | {0xA2,0xA3,0xA5,0xB0,0xB1,0xB3,0xB4,0xB8,0xB9} \
          | {0xCE,0xD0,0xD6,0xD7} | {0x5C,0x5D,0x5E} | {0xEC,0xED,0xEE,0xE6,0xE7,0xE8}

def decode_char(ch, table):
    cp = ord(ch)
    if 0xF020 <= cp <= 0xF0FF:
        base = cp - 0xF000
        return table.get(base), base
    return None, None

def decode_text(t, table):
    if not t: return t, 0, 0
    out=[]; ok=0; miss=0
    for ch in t:
        r, base = decode_char(ch, table)
        if base is None:
            out.append(ch)
        elif r:
            out.append(r); ok+=1
        else:
            out.append(ch); miss+=1
    return ''.join(out), ok, miss

def main():
    dry = '--dry' in sys.argv
    n_sample = 20
    for i,a in enumerate(sys.argv):
        if a=='--sample': n_sample=int(sys.argv[i+1])
    c=sqlite3.connect(DB,timeout=180); c.text_factory=str; cur=c.cursor()
    rows=cur.execute("""select q.id,q.resource_id,q.stem,q.options,q.answer,q.analysis,r.name,r.subject,r.stage
      from questions q join resources r on r.id=q.resource_id""").fetchall()
    tot_char=ok_char=miss_char=0
    res_hit=set(); q_hit=set()
    cp_stat=collections.Counter(); cp_ok=collections.Counter(); cp_miss=collections.Counter()
    samples=[]
    for qid,rid,s,o,a,an,name,subj,stage in rows:
        txt=(s or '')+(o or '')+(a or '')+(an or '')
        if not any(0xF020<=ord(ch)<=0xF0FF for ch in txt): continue
        # 判断走哪张表：默认 Symbol，若原文出现 0x56/0x50/0x51 这类 MT 特征再切
        tab = MT_EXTRA if '\uf056' in txt or '\uf050' in txt else SYMBOL
        dec,ok,miss=decode_text(txt,tab)
        n=[ch for ch in txt if 0xF020<=ord(ch)<=0xF0FF]
        if not n: continue
        tot_char+=len(n); ok_char+=ok; miss_char+=miss
        res_hit.add(rid); q_hit.add(qid)
        for ch in n:
            cp=ord(ch); cp_stat[cp]+=1
            if tab.get(cp-0xF000): cp_ok[cp]+=1
            else: cp_miss[cp]+=1
        if len(samples)<n_sample and s and any(0xF020<=ord(ch)<=0xF0FF for ch in s):
            d2,_,_=decode_text(s,tab)
            samples.append((qid,rid,name,s,d2,tab is MT_EXTRA))
    print('=== 干跑账 ===')
    print('库内 Symbol 区字符 %d，涉及卷 %d，涉及题 %d' % (tot_char,len(res_hit),len(q_hit)))
    print('可映射 %d (%.1f%%) | 无映射 %d (%.1f%%)' % (ok_char,100*ok_char/max(tot_char,1),miss_char,100*miss_char/max(tot_char,1)))
    print('用到码位 %d 个，其中已覆盖 %d 个' % (len(cp_stat),len([k for k in cp_stat if cp_ok[k]])))
    print('\n--- 无映射码位（需按字体补表）---')
    for cp,n in sorted(cp_miss.items(),key=lambda x:-x[1])[:20]:
        print('  U+%04X(%d 次)' % (cp,n))
    print('\n--- 前后对照 %d 条 ---' % len(samples))
    for qid,rid,name,s,d,ismt in samples:
        print('\n#%s 卷%s %s' % (qid,rid,(name or '')[:30]))
        print('  前:',re.sub(r'\s+',' ',s)[:150])
        print('  后:',re.sub(r'\s+',' ',d)[:150])
    if dry:
        print('\n[dry] 未写库')
        return

if __name__ == '__main__':
    main()
