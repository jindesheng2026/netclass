# -*- coding: utf-8 -*-
"""纯符号残片：按题块取原卷该区域文字，自动判「原卷本身残」还是「抽取丢了题面」。"""
import os, sys, json, re, sqlite3

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import review_kit as rk

STATE = os.path.join(BASE, 'data', 'export', '_sym_frag_state.json')


def block_text(q, box):
    """返回该题块矩形内的原卷文本（按行拼接）"""
    try:
        import pymupdf
    except Exception:
        import fitz as pymupdf
    pdf = rk.to_pdf(q['resource_id'])
    if not pdf:
        return ''
    doc = pymupdf.open(pdf)
    try:
        page = doc[box['page'] - 1]
        r = pymupdf.Rect(*box['rect'])
        txt = page.get_text('text', clip=r)
    finally:
        doc.close()
    return txt or ''


def main():
    st = json.load(open(STATE, encoding='utf-8'))
    c = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'), timeout=60)
    c.row_factory = sqlite3.Row
    for k, v in st.items():
        if not v.get('ok'):
            v['han'] = None
            v['verdict'] = u'定位失败'
            continue
        q = dict(c.execute("SELECT * FROM questions WHERE id=?", (v['id'],)).fetchone())
        box = rk.locate_box(q)
        if not box:
            v['han'] = None
            v['verdict'] = u'定位失败'
            continue
        t = block_text(q, box)
        flat_t = re.sub(u'[\s\u3000]', u'', t)
        han = len(re.findall(u'[\u4e00-\u9fff]', flat_t))
        v['block_text'] = t[:120].replace('\n', u' / ')
        v['han'] = han
        v['verdict'] = u'原卷有题面(抽取丢失)' if han >= 8 else u'原卷本身是符号/空栏'
    c.close()
    json.dump(st, open(STATE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    from collections import Counter
    cnt = Counter(v['verdict'] for v in st.values())
    print(cnt)
    for v in st.values():
        if v['verdict'].startswith(u'原卷有题面'):
            print(u'  可救 q%s 卷%s han=%s %r' % (v['id'], v['rid'], v['han'], v['stem'][:30]))


if __name__ == '__main__':
    main()
