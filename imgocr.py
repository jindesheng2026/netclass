# -*- coding: utf-8 -*-
r"""imgocr.py —— 图片「文字块 / 图形块」判定（D249）

为什么只用它判类、不用它造字：
rapidocr 对印刷体汉字识别基本可用，但会出错字（实测把「电烙铁」认成「电焰铁」、
「线条轮廓」认成「线条轮摩」）。把 OCR 文本直接写回题干，等于把错字固化进题库，
违反「宁缺勿错」。所以这里只回答一个问题：**这张图里有没有成段的文字** ——
有就打标记请人工转写，没有就当图形保留。

用法：
    from imgocr import classify, ocr
    kind, text = classify(r'E:\jin\netclass\data\media\123\p123_1_1.png')
    # kind: 'text' | 'mixed' | 'figure'
"""
import hashlib
import json
import os
import re
import threading

CACHE = r'E:\jin\netclass\data\_ocr_cache.jsonl'
_eng = None
_lock = threading.Lock()
_mem = None

CJK = re.compile(r'[\u4e00-\u9fa5]')


def engine():
    global _eng
    if _eng is None:
        from rapidocr_onnxruntime import RapidOCR
        _eng = RapidOCR()
    return _eng


def _cache_load():
    global _mem
    if _mem is not None:
        return _mem
    _mem = {}
    if os.path.exists(CACHE):
        with open(CACHE, encoding='utf-8') as f:
            for line in f:
                try:
                    d = json.loads(line)
                    _mem[d['k']] = d
                except Exception:
                    pass
    return _mem


def cache_key(png):
    st = os.stat(png)
    return '%s|%d|%d' % (png, st.st_size, int(st.st_mtime))


def ocr(png, use_cache=True):
    """返回 {'text': str, 'n': 框数, 'conf': 平均置信度}"""
    if not png or not os.path.exists(png):
        return {'text': '', 'n': 0, 'conf': 0.0, 'err': 'no file'}
    k = cache_key(png)
    if use_cache:
        c = _cache_load().get(k)
        if c:
            return c
    try:
        res, _ = engine()(png)
    except Exception as e:
        return {'text': '', 'n': 0, 'conf': 0.0, 'err': str(e)[:60]}
    items = res or []
    text = ' '.join([(r[1] or '').strip() for r in items if r[1]])
    conf = (sum(float(r[2]) for r in items) / len(items)) if items else 0.0
    d = {'k': k, 'text': text, 'n': len(items), 'conf': round(conf, 3)}
    if use_cache:
        with _lock:
            _cache_load()[k] = d
            with open(CACHE, 'a', encoding='utf-8') as f:
                f.write(json.dumps(d, ensure_ascii=False) + '\n')
    return d


def classify(png):
    """'text' = 成段文字截图；'mixed' = 图里夹少量字（标签、数轴刻度）；'figure' = 纯图形"""
    d = ocr(png)
    t = d.get('text') or ''
    cjk = len(CJK.findall(t))
    if d.get('err'):
        return 'unknown', t
    if cjk >= 20:
        return 'text', t
    if cjk >= 4:
        return 'mixed', t
    return 'figure', t
