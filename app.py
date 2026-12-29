# -*- coding: utf-8 -*-
"""金老师网校 —— 本地网络培训网站（Flask + SQLite）"""
import os
import re
import io
import struct
import csv
import json
import math
import random
import secrets
import time
import datetime
from functools import lru_cache

# D175：中等图（位图宽 ≤300px）上屏宽度倍数。
# 默认 1.4 = 放到 1.4 倍再封顶 320px（原图偏小，放大收益大于轻微软化）；
# 想回到原始像素 1:1 就设环境变量 MID_SCALE=1.0。
MID_SCALE = float(os.environ.get("MID_SCALE", "1.4"))

# D447：分式公式图按 wmf 外框 pt 换算行内高度（关掉设 D447=0 回到旧版）
D447_ON = os.environ.get("D447", "1") != "0"


def _mid_w(w):
    try:
        return int(round(min(320, max(w, w * MID_SCALE))))
    except Exception:
        return int(w)

from flask import (Flask, render_template, request, redirect, url_for, session,
                   jsonify, send_file, abort, flash, Response)
from markupsafe import Markup, escape
from werkzeug.security import generate_password_hash, check_password_hash

import config
import db
import mathfmt
import ingest
import parser
import grader
import analyzer
import answer_fill
import pick_rules
import pool_gate
import paper_consistency
import paper_specs
import diffscore
import billing
import review_kit
import review_fixers

app = Flask(__name__)
app.secret_key = config.get_secret()
# 生产默认不热重载模板；开发时设 TEMPLATES_AUTO_RELOAD=1 即可恢复即时生效
app.jinja_env.auto_reload = bool(int(os.environ.get('TEMPLATES_AUTO_RELOAD', '0')))
app.config['TEMPLATES_AUTO_RELOAD'] = app.jinja_env.auto_reload
# 静态资源 URL 带 mtime 指纹，可安全长缓存；指纹见 static_url()
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 31536000
# 会话 cookie：Lax 让跨站表单提交带不上 cookie，是 CSRF 的第一道拦；HttpOnly 由 Flask 默认给
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_HTTPONLY'] = True

# ---------------- CSRF 防护（每会话一令牌，表单与 AJAX 双通道） ----------------
CSRF_FIELD = 'csrf_token'


def csrf_token():
    """取当前会话的 CSRF 令牌，没有就生成一个（存在 session 里，随 cookie 签名）。"""
    tok = session.get(CSRF_FIELD)
    if not tok:
        tok = secrets.token_urlsafe(32)
        session[CSRF_FIELD] = tok
    return tok


@app.context_processor
def _csrf_ctx():
    """让所有模板都能用 {{ csrf_token() }}。"""
    return {'csrf_token': csrf_token}


@app.before_request
def _csrf_protect():
    """所有改状态的请求都要校验令牌。GET/HEAD/OPTIONS 放行。

    令牌来源优先级：请求头 X-CSRF-Token（fetch）→ 表单隐藏域 → JSON body。
    """
    # 每个请求都确保令牌存在：页面渲染和表单注入都要用到它
    csrf_token()
    if request.method in ('GET', 'HEAD', 'OPTIONS'):
        return None
    expected = session.get(CSRF_FIELD)
    supplied = (request.headers.get('X-CSRF-Token')
                or request.form.get(CSRF_FIELD)
                or (request.is_json and (request.get_json(silent=True) or {}).get(CSRF_FIELD)))
    if expected and supplied and secrets.compare_digest(str(expected), str(supplied)):
        return None
    # 题库搜题等内部 GET 接口不受影响；这里只拦写操作
    desc = 'CSRF 校验失败：请在页面刷新后重试（表单长时间未提交会过期）。'
    if request.headers.get('X-Requested-With') == 'fetch' or request.is_json:
        return jsonify(ok=False, msg=desc), 400
    abort(400, description=desc)


_FORM_POST_RE = re.compile(r'(<form\b[^>]*\bmethod\s*=\s*[\'\"]?post[\'\"]?[^>]*>)', re.I)


@app.after_request
def _csrf_inject(resp):
    """在每一个 method=post 的表单里自动塞入隐藏令牌，免得改 93 处模板。

    只处理成功返回的 HTML 页面；静态文件、下载、JSON、重定向一律跳过。
    """
    if resp.status_code != 200 or not (resp.mimetype or '').startswith('text/html'):
        return resp
    if getattr(resp, 'direct_passthrough', False) or request.path.startswith('/home/'):
        return resp
    tok = session.get(CSRF_FIELD)
    if not tok:
        return resp
    body = resp.get_data(as_text=True)
    if '<form' not in body.lower() or 'name="%s"' % CSRF_FIELD in body:
        return resp
    field = '<input type="hidden" name="%s" value="%s">' % (CSRF_FIELD, tok)
    new = _FORM_POST_RE.sub(lambda m: m.group(0) + field, body)
    if new != body:
        resp.set_data(new)
    return resp

# ---------------- 访问日志（按天留存，重启不清空） ----------------
import logging
from logging.handlers import TimedRotatingFileHandler

LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'logs')


def _init_access_log():
    """一天一个文件：access.log 当天，午夜切成 access.log.YYYY-MM-DD，留 30 天"""
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        lg = logging.getLogger('access')
        if lg.handlers:
            return lg
        h = TimedRotatingFileHandler(os.path.join(LOG_DIR, 'access.log'), when='midnight',
                                     backupCount=30, encoding='utf-8', delay=True)
        h.suffix = '%Y-%m-%d'
        h.setFormatter(logging.Formatter('%(message)s'))
        lg.addHandler(h)
        lg.setLevel(logging.INFO)
        lg.propagate = False
        return lg
    except Exception:
        return logging.getLogger('access')


ACCESS_LOG = _init_access_log()


def client_ip():
    """取真实客户端 IP。
    只有请求来自本机/内网（cloudflared 通常就跑在本机）时才信任 CF/XFF 头；
    公网直连一律用 TCP 源地址，避免伪造头绕过登录限流。"""
    ra = (request.remote_addr or '-').strip()
    if _ip_is_private(ra):
        ip = (request.headers.get('CF-Connecting-IP') or '').strip()
        if not ip:
            xff = request.headers.get('X-Forwarded-For') or ''
            ip = xff.split(',')[0].strip()
        if ip:
            return ip
    return ra


def _ip_is_private(ip):
    try:
        import ipaddress
        a = ipaddress.ip_address(ip)
        return a.is_loopback or a.is_private
    except Exception:
        return False


@app.after_request
def _log_access_line(resp):
    """一行一条：时间 IP 用户号 方法 路径 状态 字节；静态资源不记"""
    try:
        p = request.path or ''
        if not p.startswith('/static/'):
            ACCESS_LOG.info('%s\t%s\t%s\t%s\t%s\t%s\t%s' % (
                now_str(), client_ip(), session.get('uid') or 0, request.method,
                p[:160], resp.status_code, resp.content_length or 0))
    except Exception:
        pass
    return resp


IMG_RE = re.compile(r'【IMG:([^】]+)】')
# D260 下标数字（U+2080-2089）：库里存 Unicode 便于搜索，渲染转 <sub>。
# 微软雅黑/宋体/Arial 都没有这些字形，桌面靠浏览器回退字体拼出来，手机端可能出方框。
SUBDIG_MAP = {0x2080: '0', 0x2081: '1', 0x2082: '2', 0x2083: '3', 0x2084: '4',
              0x2085: '5', 0x2086: '6', 0x2087: '7', 0x2088: '8', 0x2089: '9'}
SUB_RUN_RE = re.compile('[\u2080-\u2089]+')


def _subtags(s):
    """把连续的下标数字合成为一个 <sub>1</sub>、<sub>12</sub>"""
    if not s:
        return s
    return SUB_RUN_RE.sub(lambda m: '<sub>%s</sub>' % ''.join(SUBDIG_MAP[ord(c)] for c in m.group()), s)


# D261 多字符指数：库里写成 ^(2019)、^(|5﹣n|)，渲染转 <sup>
CARET_SUP_RE = re.compile(r'\^\(([^()]{1,40})\)')


def _caret_sup(s):
    if not s:
        return s
    return CARET_SUP_RE.sub(lambda m: '<sup>%s</sup>' % m.group(1), s)


# D438 多字符 Unicode 上标（库里的 ²⁰²² / ²⁰¹⁹ 是 24z 口径下的正确写法）：
# ⁰⁴⁵⁶⁷⁸⁹ 在微软雅黑、宋体里同样没有字形，手机端可能出方框，
# 所以连续两位以上的上标数字合成一个 <sup>2022</sup>；单个 ² ³（面积、单位）不动。
SUPDIG_MAP = {0x2070: '0', 0xB9: '1', 0xB2: '2', 0xB3: '3', 0x2074: '4',
              0x2075: '5', 0x2076: '6', 0x2077: '7', 0x2078: '8', 0x2079: '9',
              0x207A: '+', 0x207B: '-'}
SUP_RUN_RE = re.compile('[\u2070\u00b9\u00b2\u00b3\u2074-\u207b]{2,}')


def _suprun(s):
    if not s:
        return s
    return SUP_RUN_RE.sub(lambda m: '<sup>%s</sup>' % ''.join(SUPDIG_MAP[ord(c)] for c in m.group()), s)


FIG_RE = re.compile(r'【FIG:([^】]+)】')   # 明确标成“插图”，不参与公式字号对齐
# 连着排的插图（中间只有空格）——按一组横向并排，避免每张独占一行叠成竖长条
FIGROW_RE = re.compile(r'((?:<img class="q-img fig"[^>]*>\s*){2,})')
# 被污染过的图片标记：冒号前混进了下标/空格等杂字符
IMGBAD_RE = re.compile(r'【IMG[^:：】]{1,8}[:：]')


# ---------------- 工具 ----------------
def _int(v, default=0, lo=None, hi=None):
    """把请求参数安全转成整数：非法输入回落到默认值，不让 500 冒出来"""
    try:
        n = int(str(v).strip())
    except (TypeError, ValueError):
        n = default
    if lo is not None and n < lo:
        n = lo
    if hi is not None and n > hi:
        n = hi
    return n


def now_str():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def current_user():
    uid = session.get('uid')
    if not uid:
        return None
    return db.q1('SELECT * FROM users WHERE id=?', (uid,))


def _session_blocked():
    """账号被停用（或已删除）就当场清掉登录态；返回 True 表示该踢出去。
    每个受保护请求多一次主键查询，代价可以忽略。"""
    uid = session.get('uid')
    if not uid:
        return False
    row = db.q1('SELECT id, disabled FROM users WHERE id=?', (uid,))
    if row is None:
        session.clear()
        return True
    if row['disabled']:
        session.clear()
        return True
    return False


def login_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*a, **kw):
        if not session.get('uid'):
            return redirect(url_for('login', next=request.path))
        if _session_blocked():
            flash('账号已被老师停用，如需恢复请联系老师')
            return redirect(url_for('login'))
        return fn(*a, **kw)
    return wrapper


def teacher_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*a, **kw):
        if _session_blocked():
            flash('账号已被老师停用，如需恢复请联系老师')
            return redirect(url_for('login'))
        u = current_user()
        if not u:
            return redirect(url_for('login'))
        if u['role'] != 'teacher':
            abort(403)
        return fn(*a, **kw)
    return wrapper


def _media_name(fn):
    """浏览器不支持 wmf/emf，优先用同名 png"""
    root, ext = os.path.splitext(fn)
    if ext.lower() in ('.wmf', '.emf'):
        return root + '.png'
    return fn


@lru_cache(maxsize=40000)
def _img_kind(rid, fn):
    """图片分级交给 imgkind，网页和 Word 导出共用一套判定"""
    import imgkind
    path = os.path.join(config.MEDIA_DIR, str(rid), _media_name(fn))
    return imgkind.kind(path, office=os.path.splitext(fn)[1].lower() in ('.wmf', '.emf'))


@lru_cache(maxsize=40000)
def _wmf_size(rid, fn):
    """Word 公式/绘图对象（.wmf/.emf）在卷面上到底多大：读文件头里的外框，换算成 96dpi 像素。
    同名 png 是按 300dpi 渲染的，像素高有 20 多倍，拿它判断会把一行公式当插图。
    没有 wmf/emf 或读不出外框时返回 None。"""
    import struct
    root, ext = os.path.splitext(fn)
    d = os.path.join(config.MEDIA_DIR, str(rid))
    for e in ('.wmf', '.emf'):
        p = os.path.join(d, root + e)
        if not os.path.exists(p):
            continue
        try:
            b = open(p, 'rb').read(64)
            if e == '.wmf':
                if len(b) < 22 or struct.unpack('<I', b[:4])[0] != 0x9AC6CDD7:
                    continue
                l, t, r, bo, inch = struct.unpack('<hhhhh', b[6:16])
                if inch <= 0:
                    continue
                w, h = (r - l) * 96 // inch, (bo - t) * 96 // inch
            else:
                if len(b) < 40 or struct.unpack('<I', b[:4])[0] != 1:
                    continue
                l, t, r, bo = struct.unpack('<iiii', b[24:40])
                w, h = int((r - l) * 96 / 2540.0), int((bo - t) * 96 / 2540.0)
            if w >= 4 and h >= 4:
                return (w, h)
        except Exception:
            continue
    return None


_SIZE = {}


@lru_cache(maxsize=40000)
def _ink_ratio(rid, fn):
    """图片里真正有墨迹的高度占比：公式截图上下常带大片空白，按原图高度缩放会显得过大"""
    path = os.path.join(config.MEDIA_DIR, str(rid), _media_name(fn))
    try:
        from PIL import Image, ImageOps
        with Image.open(path) as im:
            g = im.convert('L')
        bb = ImageOps.invert(g).getbbox()
        if bb and g.size[1]:
            return max(0.35, (bb[3] - bb[1]) / float(g.size[1]))
    except Exception:
        pass
    return 0.78


FIG_HINTS = ('如图', '图1', '图2', '图3', '图中', '阴影', '示意', '坐标系', '平面直角',
             '抛物线', '统计图', '扇形', '频数分布', '电路', '光路',
             '数轴', '刻度', '装置', '天平', '量筒', '小车', '斜面', '滑轮', '透镜',
             '光线', '折射', '反射', '框图', '时间轴', '体温计', '压强计', '测力计', '木块', '物块')

# D37 人工看图确认的「真几何/示意」单图白名单：图内是多子图示意（非单行公式条），
# 被 D613 宽扁档误压成 0.85em 看不清，定点按插图块显示。全库自动放行另需图内结构检测
# （箭头/贯穿轴线/等距刻度/多边形轮廓），在此不要放开 sg/asp 等任何通用条件。
# D665（#1889835/#1901479）：已知角+线段作图题与纸杯实物+示意图，均为多对象宽幅插图，
# 被 D613 宽扁档按 0.85~1.01em 压成指甲盖，定点放行到插图块。
_FIG_FORCE = {
    ('31777', 'p31777_579.jpeg'), ('737644', 'p737644_p1_1.png'),
    ('734414', 'p734414_x4_3_54.png'), ('734803', 'p734803_p12_2.png'),
}


def _figure_hint(text):
    """题干里有没有“这是张图”的语义线索"""
    for kw in FIG_HINTS:
        if kw in text:
            return True
    return False


def _eq_style(rid, fn):
    """行内公式的显示高度：让字形净高约 0.8em，跟正文一致，不再比字大一圈"""
    em = min(1.9, max(0.85, 0.8 / _ink_ratio(rid, fn)))
    return ' style="max-height:%.2fem"' % em


def _img_px(rid, fn):
    """图片位图自身的像素尺寸（不看 wmf 外框）。

    wmf/emf 外框是 Word 公式对象的紧凑边界，跟实际渲染出来的位图经常差十几倍
    （#1261491 的选项方程组：wmf 外框约 50×44，同名 png 是 1952×1664），
    选项图这种「按图像本身排版」的地方必须看位图。"""
    path = os.path.join(config.MEDIA_DIR, str(rid), _media_name(fn))
    if path in _SIZE:
        return _SIZE[path]
    try:
        from PIL import Image
        with Image.open(path) as im:
            wh = im.size
    except Exception:
        wh = (0, 0)
    _SIZE[path] = wh
    return wh


def _img_size(rid, fn):
    """图上屏时的合理尺寸：Word 公式对象用它在卷面上的真实大小（wmf/emf 外框），
    其余用图片自身像素，用于小图适当放大显示"""
    box = _wmf_size(rid, fn)
    if box:
        return box
    path = os.path.join(config.MEDIA_DIR, str(rid), _media_name(fn))
    if path in _SIZE:
        return _SIZE[path]
    try:
        from PIL import Image
        with Image.open(path) as im:
            wh = im.size
    except Exception:
        wh = (0, 0)
    _SIZE[path] = wh
    return wh


@lru_cache(maxsize=20000)
def _res_line_h(rid):
    """这一卷里“一行字”大概是多高的图：取该卷图片自然高度的中位数。
    行内图按它换算成 em，公式图就不会跟正文大小对不上。"""
    try:
        rows = db.qall("select images from questions where resource_id=? and images<>'[]' limit 300", (rid,))
    except Exception:
        return 0
    hs = []
    for r in rows:
        try:
            names = json.loads(r['images'] if hasattr(r, 'keys') else r[0]) or []
        except Exception:
            continue
        for fn in names:
            w, h = _img_size(rid, fn)
            # 只统计“像一行字/一行公式”的图，大插图会把中位数带偏
            if 20 <= h <= 110:
                hs.append(h)
        if len(hs) >= 500:
            break
    if not hs:
        return 60          # 全是插图/全是超高公式的卷，按一行字约 60px 兜底
    hs.sort()
    return hs[len(hs) // 2]


@lru_cache(maxsize=40000)
def _img_ink(rid, fn):
    """看图被切成几段墨迹、墨迹占图高的比例。
    只有一段墨迹、且上下留白多（占比 <=0.8）的，才是「一行公式/文字被 300dpi 裁成大图」，
    这类只能按行内公式高度显示；坐标系、几何图墨迹基本占满整幅，仍按插图显示。"""
    try:
        import os
        import numpy as np
        from PIL import Image
        path = os.path.join(config.MEDIA_DIR, str(rid), _media_name(fn))
        with Image.open(path) as im:
            a = np.array(im.convert('L'))
        if a.shape[0] < 10 or a.shape[1] < 10:
            return (1, 1.0)
        dark = (a < 200).sum(axis=1)
        rows = dark > max(1, a.shape[1] * 0.004)
        segs, run = 0, False
        for v in rows:
            if v and not run:
                segs += 1
                run = True
            elif not v:
                run = False
        return (segs, float(rows.mean()))
    except Exception:
        return (1, 1.0)


@lru_cache(maxsize=40000)
def _img_textlines(rid, fn):
    """按「宽墨迹行」投影数文本行数：阈值取宽度 12%，忽略方程组左括号/竖线这类细连通笔画，
    使 {x=3,y=-2} 判 2 行、单字符判 1 行（_img_ink 的 0.4% 阈值会把括号连通算 1 段）。"""
    try:
        import os
        import numpy as np
        from PIL import Image
        path = os.path.join(config.MEDIA_DIR, str(rid), _media_name(fn))
        with Image.open(path) as im:
            a = np.array(im.convert('L'))
        if a.shape[0] < 8 or a.shape[1] < 8:
            return 1
        dark = (a < 200).sum(axis=1)
        rows = dark > max(2, a.shape[1] * 0.12)
        segs, run = 0, False
        for v in rows:
            if v and not run:
                segs += 1; run = True
            elif not v:
                run = False
        return max(1, segs)
    except Exception:
        return 1


@lru_cache(maxsize=40000)
def _img_color(rid, fn):
    """彩色像素占比：判断这张图是不是「彩底徽标/站标」（「题型」「压轴题型」这类）。
    线稿、灰度照片、表格截图都接近 0，只有整块色底 + 彩色字的徽标才 >0.2。"""
    try:
        import os
        import numpy as np
        from PIL import Image
        path = os.path.join(config.MEDIA_DIR, str(rid), _media_name(fn))
        with Image.open(path) as im:
            a = np.array(im.convert('RGB')).astype(np.int16)
        mx = a.max(axis=2)
        mn = a.min(axis=2)
        sat = (mx - mn) >= 60
        return float(sat.mean())
    except Exception:
        return 0.0


def _wmf_text_only(p):
    """读一张 wmf，判断它是不是「纯公式」：有文字输出、几乎没线条。"""
    try:
        with open(p, 'rb') as f:
            b = f.read(40000)
    except Exception:
        return False
    off = 22 if b[:4] == b'\xd7\xcd\xc6\x9a' else 0
    off += 18
    txt = line = 0
    while off + 6 <= len(b):
        try:
            size, func = struct.unpack_from('<IH', b, off)
        except Exception:
            return False
        if size < 3:
            return False
        if func == 0x0A32:
            txt += 1
        elif func in (0x0324, 0x0325, 0x0418, 0x0213, 0x041B, 0x061C):
            line += 1
        off += size * 2
        if func == 0:
            break
    # 有文字且几乎没有线条才算公式。带多线条的是几何/坐标系插图（里面也常有 "x"、"y"、"0"
    # 之类坐标标签，光看「有文字」会误判）；实测公式图线条记录 0~1 条，几何图 8 条以上。
    return txt > 0 and line <= 3


@lru_cache(maxsize=20000)
def _vol_formula(rid):
    """整卷是不是 MathType 公式卷：抽样 6 张 wmf，其中至少 4 张是纯公式就认。
    逐张判要给一页几百张图都读一遍文件（首屏 0.7~1.3s），按卷抽样把 IO 摊到卷上，
    同一页同一卷只算一次；判定结果按 rid 缓存。"""
    d = os.path.join(config.MEDIA_DIR, str(rid))
    try:
        fs = os.listdir(d)
    except Exception:
        return False
    wm = [f for f in fs if f.lower().endswith('.wmf')]
    if not wm:
        return False
    step = max(1, len(wm) // 6)
    picks = wm[::step][:6]
    ok = sum(1 for f in picks if _wmf_text_only(os.path.join(d, f)))
    return ok >= max(1, len(picks) - 2)


def _wmf_rec_counts(p):
    """(文字记录数, 线条记录数)：wmf 里的 TextOut 与 Line/Polyline 计数"""
    try:
        with open(p, 'rb') as f:
            b = f.read(40000)
    except Exception:
        return (0, 0)
    off = 22 if b[:4] == b'\xd7\xcd\xc6\x9a' else 0
    off += 18
    txt = line = 0
    while off + 6 <= len(b):
        try:
            size, func = struct.unpack_from('<IH', b, off)
        except Exception:
            return (txt, line)
        if size < 3:
            return (txt, line)
        if func == 0x0A32:
            txt += 1
        elif func in (0x0324, 0x0325, 0x0418, 0x0213, 0x041B, 0x061C):
            line += 1
        off += size * 2
        if func == 0:
            break
    return (txt, line)


def _wmf_formulaish(p):
    """D447 用：比 _wmf_text_only 宽松一档——带根号的公式（√3、√6PD）会把根号画成
    4~6 条线，_wmf_text_only 的「线条≤3」会把它判成插图；这里放宽到 ≤6 条。
    几何插图（坐标轴 + 网格 + 辅助线）一般 8 条以上，仍拦得住。"""
    txt, line = _wmf_rec_counts(p)
    return txt > 0 and line <= 6


@lru_cache(maxsize=60000)
def _d447_text(rid, base):
    """单张判定（D447 用）：同名 .wmf 是 MathType 公式对象（有文字、几乎没有线条）。
    卷级 flag 会把「卷里公式多」当成「每张都是公式」，几何图如果也存成了 wmf 绘图对象
    就会被误压成一行高；这里逐张看 wmf 里的记录，一个字一个字地判。"""
    for e in ('.wmf', '.emf'):
        p = os.path.join(config.MEDIA_DIR, str(rid), base + e)
        if not os.path.exists(p):
            continue
        if e == '.wmf':
            return _wmf_formulaish(p)
        return _wmf_is_formula(rid, base + '.png')
    return False


@lru_cache(maxsize=200000)
def _wmf_is_formula(rid, name):
    """这张 png 是不是 MathType 公式对象导出的：同名 .wmf 在盘上，且整卷判为公式卷。
    docx 里的公式是 MathType OLE 对象，解析时每个对象导出一张 png，一整题会挂几十上百张
    （#13577 挂 99 张）。这些 png 按插图档放大到 280px，一题就撑成十几屏；按行内公式高度
    显示才是卷面原样。几何/坐标系图是插入的位图，没有同名 wmf。
    卷级结论落成标记文件（data/flag_formula/<rid>），日常渲染只查标记，不读 wmf。"""
    base = os.path.splitext(name)[0]
    d = os.path.join(config.MEDIA_DIR, str(rid))
    if not os.path.exists(os.path.join(d, base + '.wmf')):
        return False
    flag = os.path.join(config.DATA_DIR, 'flag_formula', str(rid))
    try:
        with open(flag, 'r', encoding='utf-8') as f:
            return f.read(1) == '1'
    except Exception:
        pass
    v = _vol_formula(rid)
    try:
        os.makedirs(os.path.dirname(flag), exist_ok=True)
        with open(flag, 'w', encoding='utf-8') as f:
            f.write('1' if v else '0')
    except Exception:
        pass
    return v


def _render_q_impl(text, rid, opt=False):
    """题干中的图片标记转 html。opt=True 时按「选项图」渲染（小图，别把 A/B/C/D 撑成大图）"""
    if not text:
        return ''
    # 解析时偶尔把下标/符号混进标记（如「【IMG₅:xxx.png】」），先归一化，否则整条标记原样露在题干里
    text = IMGBAD_RE.sub('【IMG:', text)
    s = (text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))
    # 下标数字 U+2080-2089 在本机字体里几乎没有字形：微软雅黑、宋体、Arial 都不含，
    # 只有 Segoe UI Symbol 有；手机端字体链更不可控，会显示成方框（#1255674 批）。
    # 库里保留 Unicode 便于搜索，渲染时转 <sub> 交给浏览器排版，字号和基线才跟着正文字体走。
    s = _subtags(s)
    s = _caret_sup(s)   # D261
    s = _suprun(s)      # D438 多字符上标 ²⁰²² → <sup>2022</sup>

    # 选项里所有图共用一个缩放比。同一题的不同选项必须同一基准：
    # √3 外框 21×21（0.7 行）、7/4 外框 15×41（1.4 行），各自封顶同一高度时
    # 前者字号就是后者的两倍（#1260766）；统一 scale 后两者比例回到卷面原样。
    # 选项里的图统一按 Word 排版单位换算：wmf 外框 29 单位 ≈ 一行字，一行给 26px，
    # 于是「图高(px) = 外框高 × 0.897」。不能用该卷的行高中位数——整卷都是分式时
    # 中位数被拉到 41 单位，分式会被压成 26px，分子分母各只剩 10px（#101 这类卷）。
    # 也不能每个选项各自归一：render_q 一次只拿到一个选项，A 里只有 √3、B 里只有 7/4，
    # 各自封顶会把 0.7 行的根号和 1.4 行的分数顶成同一高度，字号差一倍（#1260766）。
    opt_scale = 26.0 / 29.0 if opt else 0.0

    def _img(m):
        fn = m.group(1)
        name = _media_name(fn)
        # 图实体不在盘上：不要再输出 <img>（浏览器会显示裂图，看不出是「缺图」还是「加载中」），
        # 统一换成灰底占位，页面和 Word 导出都能一眼认出这里缺图。
        if not os.path.exists(os.path.join(config.MEDIA_DIR, str(rid), name)):
            return ('<span class="img-miss" title="缺图 %s">〔缺图〕</span>' % name)
        # D37 人工示意白名单：定点按插图块给足宽度，不走下面 D613 宽扁压档
        if not opt and (str(rid), fn) in _FIG_FORCE:
            return ('<img class="q-img fig" src="%s" '
                    'style="display:block;width:min(100%%,760px);height:auto;max-height:none;margin:6px 0">'
                    % url_for('media', rid=rid, fn=name))
        # D514 水印彩条横幅：极扁高饱的站标/版权条（「来自学科网(ZXXK.COM)」「中学学科网」），
        # 无教学内容；位图 h≤40、宽高比≥7、彩色占比≥0.20，直接不上屏（不渲染、不残留标记）。
        if not opt:
            _bw, _bh = _img_px(rid, fn)
            if _bh and _bh <= 40 and _bw / float(_bh) >= 7 and _img_color(rid, fn) >= 0.20:
                return ''
        # MathType 公式对象（同名 wmf 里有文字）→ 一律按行内公式高度，别走下面的插图档。
        # 一题几十张公式图时，任何一张被当插图放大到 280px，整题就撑成十几屏（#13577）。
        # D252（#1696739）：单张/少量图的题里，300dpi 抽出来的多行公式位图（≥1500×400、
        # 宽高比 ≤0.70，如 2560×992 的分式方程）wmf 外框只有 106×41，会被后面「h<=60 且
        # w<=220 的窄条」档压成 1.15em≈17px，整条公式糊成一条线。这类也走 pt 换算高度。
        _pW, _pH = _img_px(rid, fn)
        _big_formula = (_pW >= 1500 and _pH >= 400 and _pH / float(_pW) <= 0.70
                        and len(IMG_RE.findall(s)) <= 3 and not _figure_hint(s))
        # D612（#1258484）：紧裁单行公式/单字符高分图（墨迹占比≈0.9、位图高≤340、
        # wmf 外框≤24px、单段墨迹），旧档按外框×1.33 或固定 2.2em 上屏，字形比正文大一圈。
        # 改按字形净高 0.8em 换算（与选项档单字 1.1em 同思路），与正文齐平；
        # 分式/方程组位图更高（>340）或外框更高，不走此档，仍由堆叠档给足高度。
        # D612（#1258484 及同类）：wmf 公式图统一按外框高度等比换算上屏字高。
        # _wmf_size 外框已是 96dpi 屏幕 px（见函数头），直接 /15px(正文) 折 em，
        # 不再叠 ×1.33（pt→px 重复换算，是旧档偏大根因），也不再压 1/20.7（单行式被压到 13px 框、
        # 字形约 9px 低于正文，踩中 #1284611「图太小」旧问题，#1731168 复报偏小）。
        # 标定：外框 15px 单行式 →1.00em 与正文齐平；18px→1.20em；分式/两行框 37–45 →2.5–3.0em；
        # 堆叠/插图外框更高给到 3.2em 上限。下限 0.95em 兜住单字符小框，防止压成一条线。
        if (not opt) and _wmf_is_formula(rid, fn):
            _bx612 = _wmf_size(rid, fn)
            if _bx612 and _bx612[1] > 0:
                _em612 = min(3.2, max(0.95, _bx612[1] / 15.0))
                return ('<img class="q-img eq" src="%s" '
                        'style="max-height:%.2fem;max-width:100%%;width:auto;vertical-align:middle">'
                        % (url_for('media', rid=rid, fn=name), _em612))
        # D613：无 wmf 兄弟的单色小公式/字符裁图（PDF/截图来源），旧档把 14×36 之类放到 5–7em。
        # 仅单色（彩色占比<0.05，排除彩色插图/徽标）且 小尺寸(h<=120) 或 宽扁(asp>=3) 才按字高等比；
        # 灰度几何线稿(h>120 且 asp<3)与彩色插图不走此档，保留原插图尺寸。
        if (not opt) and _pH and _pH <= 350 and (_pH <= 120 or (_pW / float(_pH)) >= 3.0) \
                and not _wmf_size(rid, fn):
            _sg613, _rk613 = _img_ink(rid, fn)
            _asp613 = _pW / float(_pH)
            # 宽扁且多段墨迹＝照片条/卡片条/表格条等多对象插图（#1890790 四文化卡片），按插图块给足宽度
            if _asp613 >= 3.0 and _sg613 >= 2:
                return ('<img class="q-img fig" src="%s" '
                        'style="display:block;width:min(100%%,760px);height:auto;max-height:none;margin:6px 0">'
                        % url_for('media', rid=rid, fn=name))
            # D33（#1727070）：近方几何/示意线稿（宽≥150、高50–130、asp0.30–1.05、单色）
            # 不是单行公式/字符裁图，放行到 D437/fig 插图档给足宽度，避免被压成 0.85em 指甲盖。
            _geo613 = (_asp613 < 3.0 and _pW >= 150 and 50 <= _pH <= 130
                       and 0.95 <= _asp613 <= 3.0)
            # D666（#1697674）：D33 门槛宽≥150、asp≥0.95 漏掉的小几何示意图。
            # 140×114、118×109 这类「正方形+对角线+点」线稿，宽/宽高比都差一档，落到下面单色
            # 公式档被压成 1.94em/3.20em。判别：非 wmf 公式对象、单色线稿、墨迹占比≥0.80（字符/
            # 分式裁图仅 0.60~0.65）、宽 110~340、高 80~130、近方形；题干「如图」或解析末尾孤图。
            _geo666 = (110 <= _pW <= 340 and 80 <= _pH <= 130
                       and 0.35 <= _asp613 <= 2.85 and _rk613 >= 0.80
                       and _img_color(rid, fn) < 0.20)
            if _geo666:
                _sw666 = int(min(360, max(240, round(_pW * 2.0))))
                return ('<img class="q-img fig" src="%s" '
                        'style="display:block;width:%dpx;height:auto;max-height:none;'
                        'max-width:100%%;margin:6px 0">'
                        % (url_for('media', rid=rid, fn=name), _sw666))
            elif _geo613:
                pass
            elif _img_color(rid, fn) < 0.05:
                if _asp613 >= 3.0:
                    _em613 = max(0.85, _pH * 0.0031) if _rk613 >= 0.8 else 2.5
                else:
                    _ln613 = max(1, min(4, _img_textlines(rid, fn)))
                    _em613 = (0.87 * _ln613 + 0.2 * (_ln613 - 1)) if _ln613 >= 2 \
                        else max(0.85, _pH * 0.0031)
                _em613 = min(3.2, _em613)
                return ('<img class="q-img eq" src="%s" '
                        'style="max-height:%.2fem;max-width:100%%;width:auto;vertical-align:middle">'
                        % (url_for('media', rid=rid, fn=name), _em613))
        # D258（#1679135）：一条整式被 MathType 切成 3~5 段图（题干的「3m²−12=」、
        # 解析里的「=3(m²−4)」「=3(m+2)(m−2)」）。wmf 外框只有一两行字高，各段按外框
        # 换算就给出 1.86em / 2.57em / 44px 三种尺寸，同一题里式子大小不一、题干那段
        # 还被压成一条。位图 ≥1400 宽、≥450 高、宽高比 ≥2.5（真·一行大式子）且字段内
        # 图 ≤8 张时一律按 60px 高显示，同题各段回到同一字高。
        # 必须在 D254 之前判：wl 兄弟图（2880×640）走的是「≥2000 宽长条」档给 44px，
        # 099/590/591 走 wmf 档给 1.86em，两档给不出同一个字号。
        if (not opt) and len(IMG_RE.findall(s)) <= 8 and not _figure_hint(s):
            _pw2, _ph2 = _img_px(rid, fn)
            if _pw2 >= 1400 and 450 <= _ph2 <= 750 and _pw2 / float(_ph2) >= 2.5:
                return ('<img class="q-img eq" src="%s" '
                        'style="height:60px;max-height:none;width:auto;max-width:100%%;vertical-align:middle">'
                        % url_for('media', rid=rid, fn=name))
        # D254（#1253397）：题干写着「如图」、公式图又只有 1~3 张时（「（m，3√3）」里的 3√3、
        # 「y=k/x」），旧条件只认 ≥6 张或 _big_formula，于是这些公式图落进 standalone 插图档，
        # 被撑成 min(9em,240px)——一个 3√3 顶 240px 高，整行行高垮掉。公式图一律按 wmf
        # 外框 pt 换算行内高度即可；位图 ≥2000 宽的整段材料截图仍留给 D253 与插图档。
        if (not opt) and _wmf_is_formula(rid, name) and _pW < 2000 and (
                len(IMG_RE.findall(s)) >= 6 or _big_formula
                or len(IMG_RE.findall(s)) <= 5):
            wpw, wph = _pW, _pH
            # 高度按 wmf 外框的原图 pt 高换算成屏幕上应有的 px，再折算 em：
            # 1pt ≈ 1.33px、正文 15px，故 em = pt × 1.33 / 15。
            # 旧式 pt/16（1 行字 16pt 只给 1.0em）实测偏小 25%~40%，20 张图的题上屏
            # 图内字高只剩 10~12px，比正文小一圈，是「图太小」的主因（#1284611）。
            # 下限 1.25em 兜住单字符图，上限 3.2em 防一道题撑成十几屏。
            _sw, _sh = _img_size(rid, fn)
            _em = min(3.2, max(1.25, (_sh or 21) * 1.33 / 15.0))
            hh = '%.2fem' % _em
            return ('<img class="q-img eq" src="%s" '
                    'style="max-height:%s;max-width:100%%;width:auto;vertical-align:middle">'
                    % (url_for('media', rid=rid, fn=name), hh))
        # D253（#1737078）：整段材料/教材原题被整页截成图（≥2000×1350、接近整页比例）。
        # 这类图在题干里会被插图档封成 min(9em,240px) 高：原图 2488 宽缩到 362px，
        # 图内正文只剩 5~6px，整段读不了。按整幅宽度给到 760px，图内字高回到 10px 以上。
        if (not opt) and _pW >= 2000 and _pH >= 1350 \
                and 0.55 <= _pH / float(_pW) <= 1.05 \
                and len(IMG_RE.findall(s)) <= 3:
            return ('<img class="q-img fig" src="%s" '
                    'style="display:block;width:min(100%%,760px);height:auto;'
                    'max-height:none;margin:6px 0">'
                    % url_for('media', rid=rid, fn=name))
        kind = _img_kind(rid, fn)
        if kind == 'hide':
            return ''
        # D437（#1736492）：docx 里本来就贴得小的插图（110~340px 宽）在题干里独占一行、
        # 题干又写着「如图」时，会落到下面「窄图 → 行内公式」档，按 1.5em≈22px 上屏——
        # 一道四边形判定的图缩成指甲盖大，字全糊。这类按 2 倍宽上屏（240~360px）。
        # 只认「非公式对象 + 独占一行 + 墨迹占满 + 没有彩块」：彩色徽标/站标（「题型」「压轴题型」）
        # 和贴成图的公式条不动，宁可少放大也不误放大。
        _s1w, _s1h = _img_px(rid, fn)
        if (not opt) and 110 <= _s1w <= 340 and 50 <= _s1h <= 130 \
                and 0.30 <= _s1h / float(_s1w) <= 1.05 \
                and len(IMG_RE.findall(s)) <= 3 and _figure_hint(s) \
                and not re.match(r'^f\d+_\d+_\d+\.png$', fn) \
                and not _wmf_is_formula(rid, name):
            _sb = IMG_RE.sub('', s[:m.start()])
            _sa = IMG_RE.sub('', s[m.end():])
            _s1alone = (not _sb.strip()) or (not _sa.strip()) \
                or re.search(r'\n[ \t]*$', _sb) is not None \
                or re.match(r'^[ \t]*\n', _sa) is not None
            if _s1alone and _img_ink(rid, fn)[1] >= 0.75 and _img_color(rid, fn) < 0.20:
                _sw1 = int(min(360, max(240, round(_s1w * 2.0))))
                return ('<img class="q-img fig" src="%s" '
                        'style="display:block;width:%dpx;height:auto;max-height:none;'
                        'max-width:100%%;margin:6px 0">'
                        % (url_for('media', rid=rid, fn=name), _sw1))
        # PDF 公式区裁图（f{卷id}_{题序}_{序号}.png，由 tools\pdf_rebuild.py 生成）：
        # 这类图本身就是「一行/两行公式」，按图排版档会被放大到整栏宽、顶成半屏
        # （732732 第 60 题 320×208 的花括号不等式组被拉到 1000px 宽）。
        # 统一封到 26em 宽 / 7em 高，既看得清又不破版。
        if re.match(r'^f\d+_\d+_\d+\.png$', fn):
            return ('<img class="q-img eq" src="%s" '
                    'style="max-height:7em;max-width:26em;width:auto;vertical-align:middle">'
                    % url_for('media', rid=rid, fn=name))
        # 高分辨率宽扁公式图（位图 ≥2000×250、宽高比 ≥3.3）统一按 2.2em 行高显示。
        # 这类图是公式对象在 300dpi 下抽出来的单行式子，外框只有几十单位，
        # 落到下面「h<=60 且 w<=220 的窄条」档会被压成 1.65em≈26px；而同题兄弟图
        # 位图略宽一点就跳到 wide 档给 300px 宽，一道四小题计算题里 (2) 比 (1)(3)(4)
        # 大三倍，小的那个糊得看不清（#1239951 的 p8998_072~075）。
        _pwx, _phx = _img_px(rid, fn)
        if (_pwx >= 2000 and _phx >= 250 and _phx / float(_pwx) <= 0.30
                and not _figure_hint(s)):
            # 按原图 pt 尺寸等比缩放（1pt≈1.33px），同一题里各小题的字符大小才一致。
            # 只按「位图高度」对齐会把内容多的那道压扁：072 原图 238×49pt 被压到 33px 高、
            # 只剩 160px 宽，同题 073 反而 290px 宽，一眼看去一个清晰一个糊（#1239951）。
            _sw, _sh = _img_size(rid, fn)
            # 下限从 30px 提到 44px：30px 高的 2500px 宽公式上屏字高只剩 12px，
            # 与正文 15px 不成比例（#1254155 的 p16681_139）。这里不改成撑满——
            # 实测同批图里有「12≤x&lt;24」这种 5 个字符的短公式，撑满会放大到整行。
            _px = int(round(min(96, max(44, (_sh or 26) * 1.33))))
            return ('<img class="q-img eq" src="%s" '
                    'style="height:%dpx;max-height:none;width:auto;max-width:100%%;vertical-align:middle">'
                    % (url_for('media', rid=rid, fn=name), _px))
        # D447（#1696682）：300dpi 抽出来的公式图，位图 2000×1000 上下、宽高比 0.30~0.75
        # （分式、两个字母、一行式子都在这区间），高度不是一行字高，既过不了 D254 的
        # pW<2000，也不满足上面宽扁档的 ≤0.30，最后落到插图档给 280px 高——
        # 一个「sin∠CMN=3/5」顶掉半屏、一个「OC」放大成 300px 宽的大字（#1777652）。
        # 逐张判成 MathType 公式对象（wmf 里有文字、几乎没有线条）的，一律按 wmf 外框
        # pt 换算行内高度（1pt≈1.33px、正文 15px），上限 3.2em 与 D254 同一口径。
        if (not opt) and D447_ON and _pwx >= 2000 and _phx >= 300 \
                and 0.30 < _phx / float(_pwx) <= 0.75:
            _box447 = _wmf_size(rid, fn)
            if _box447 and _box447[1] <= 60 and _d447_text(rid, os.path.splitext(fn)[0]):
                _em447 = min(3.2, max(1.25, _box447[1] * 1.33 / 15.0))
                return ('<img class="q-img eq" src="%s" '
                        'style="max-height:%.2fem;max-width:100%%;width:auto;vertical-align:middle">'
                        % (url_for('media', rid=rid, fn=name), _em447))
        # 块状公式图（位图 ≥700×700、宽高比 0.35~3.0、题干不含「如图」）：
        # 方程组/分式堆叠这类多行结构，不管是不是独占一行都要给足高度。
        # 原判据只在 standalone 分支里，`（1） 【IMG】 ；` 这种前后都有字的不算独占一行，
        # 会落到「h<=60 且 w<=220 的窄条」档压成 1.75em≈26px；而同题兄弟图恰好在行尾
        # 就被判成 standalone、按 6em 显示，一道两小题的解方程组题里一个 42×26、
        # 一个 118×90，差三倍（#1288762 的 p27268_088/089）。
        if (not opt) and 700 <= _pwx <= 1200 and _phx >= 700 and 0.35 <= _phx / float(_pwx) <= 3.0 \
                and not _figure_hint(s):
            # 上界 1200px（D234）：2592×1152、1792×1152 这类是整页坐标系/几何插图，不是堆叠公式，
            # 按 320px 宽给出去字高只剩 10px（#1254155 的 p16681_135/136）；放宽到下面的插图档。
            return ('<img class="q-img fig" src="%s" '
                    'style="max-height:min(6em,160px);max-width:min(100%%,320px);width:auto;display:inline-block;vertical-align:middle">'
                    % url_for('media', rid=rid, fn=name))
        # 独占一行/行首行尾的图，多半是几何图或装置图，按插图大小显示
        before = s[:m.start()].rstrip()
        after = s[m.end():].lstrip()
        # 判断“是否独占一行”时要把相邻的图片标记剔掉，否则连着两个图会被当成行内公式。
        # 必须用未 rstrip/lstrip 的原文判断换行，否则“图片单独成段”永远判不出来（#1186276 的配图
        # 前后都有换行，却被当成夹在字中间的行内图，297×378 的坐标图压成 9em=135px）
        before_c = IMG_RE.sub('', s[:m.start()])
        after_c = IMG_RE.sub('', s[m.end():])
        standalone = (not before_c.strip() or not after_c.strip()
                      or re.search(r'\n[ \t]*$', before_c) is not None
                      or re.match(r'^[ \t]*\n', after_c) is not None)
        w, h = _img_size(rid, fn)
        line = _res_line_h(rid)
        style = ''
        # 「宽扁 + 墨迹只有一段」会被下面几档判成一行公式压到 1.65em。但流程图、几何示意图
        # 的箭头/边把各个方框连成一片，连通域天然只有 1 段，也会被误判：`#1210428` 的
        # 数据运算程序图 809×264（宽高比 0.326）被判公式，上屏只剩 25px 高，整张图糊成一条线。
        # 题干写着「如图」、整题图不超过 3 张、图又明显比一行字高（≥2.5 倍行高）的，
        # 一律留给插图档，不走长条公式判据。
        _pw, _ph = _img_px(rid, fn)
        # D171：不用“行高倍数”做门槛。这批 docx 卷整卷图多，_res_line_h 的中位数被
        # 图片高度带偏（735459 整卷算成 104px/行），199×104 的几何图永远够不到 2.5 倍行高，
        # 于是被压成 1.5em≈23px（#1740362/#1754879）。改用绝对像素 + 宽高比：
        # 图高 ≥80px、宽 ≥120px、不是长条（h/w≥0.35）就按插图显示。
        # 解析/答案区末尾独占一张大图但没有「如图」字样的（几何证明题的辅助图），同样放行。
        _tail_only = (not IMG_RE.sub('', s[m.end():]).strip()
                      and bool(IMG_RE.sub('', s[:m.start()]).strip()))
        _tall_fig = bool((_figure_hint(s) or _tail_only) and len(IMG_RE.findall(s)) <= 3
                         and _ph >= 80 and _pw >= 120
                         and _ph / float(_pw or 1) >= 0.35)

        if len(IMG_RE.findall(s)) > 6:
            # D259（#1681444 等 5 题）：一题挂 7 张以上图时，整段逻辑是为了防「每张都顶成
            # 半屏」，但 kind=='fig' 那一档把「AB」「∠A=60°」这种一行符号也当插图，
            # 撑到 220~280px——比正文大十几倍，是「图片太大」的真实来源。
            # 这些 docx 卷的 MathType 公式图从任一一版式抽取，位图高度恰好是
            # 416/448/480/512/544/576/608/640（一行字高，32 的整数倍），宽度是字宽的整数倍；
            # 真插图的高度是 923、1088 这类。按「高度在公式行高集合内 + 宽 ≥ 高」判公式。
            _pw3, _ph3 = _img_px(rid, fn)
            if _ph3 in (416, 448, 480, 512, 544, 576, 608, 640, 672) \
                    and _pw3 and _pw3 / float(_ph3) >= 1.2:
                return ('<img class="q-img eq" src="%s" '
                        'style="max-height:1.6em;max-width:100%%;width:auto;vertical-align:middle">'
                        % url_for('media', rid=rid, fn=name))
            # 一题挂 7 张以上图：多数是打散题，所有图按行内公式高度显示，避免每张都顶成半屏。
            # 但几何题常把 AB、CD、∠CDF=54° 这些符号都拆成独立公式对象，图多不等于打散，
            # 所以判为插图且够大的（几何图/统计图）仍按插图显示，别把整幅图压成 24px（#1077116）
            if kind == 'fig' and h >= 120 and w >= 120:
                return '<img class="q-img fig" src="%s" style="max-height:min(16em,220px);max-width:100%%;width:auto">' % (
                    url_for('media', rid=rid, fn=name))
            # D234：图多不代表每张都是一行符号。原先把整段公式（1687×287 的「12≤x&lt;24」、
            # 4596×372 的「w=400(x−2−10)+y(x−10)」）和整页坐标系图（2592×1152）一并压到
            # 1.6em≈26px，上屏字高只剩十几像素，报「图片太小」（#1254155、#1260369）。
            # 按位图尺寸分三档，判据都来自实测：撑满只给"极扁横条"（表格、单行数据图，
            # 高 ≤120px 且宽高比 ≥8 才撑满——短公式如「12≤x&lt;24」宽虽 1687 但高 287，
            # 撑满会把 5 个字符放大到整行，比正文大九倍，反而难看）。
            if _pw >= 500 and _ph <= 120 and _pw / float(_ph or 1) >= 8:
                return ('<img class="q-img wide" src="%s" '
                        'style="display:block;width:100%%;max-width:760px;height:auto;'
                        'max-height:none;margin:3px 0">'
                        % url_for('media', rid=rid, fn=name))
            # D447（#1696682）：300dpi 抽出来的分式公式（sin∠CMN=3/5，位图 2400×992、
            # 宽高比 2.4、wmf 外框 99×41）高度不在上面的「一行字高集合」里，落到下面
            # 「宽≥400、高≥300、宽高比<3」那档被当插图，给 280px 高、677px 宽——
            # 一个单行式子顶掉半屏。MathType 公式对象一律按 wmf 外框 pt 换算行内高度
            # （1pt≈1.33px、正文 15px），上限 3.2em 与 D254 同一口径。
            if _pw >= 400 and _ph >= 300 and _pw / float(_ph or 1) < 3.0:
                # 宽高比必须小于 3：300dpi 抽出的一行公式（4672×832、4896×704）位图同样
                # 满足「宽≥400 且高≥300」，却会按整幅插图给到 280px 高，一行式子顶掉大半屏
                # （#1294143 该题 11 张公式图里有 5 张被撑到 280px）
                return '<img class="q-img fig" src="%s" style="max-height:min(18em,280px);max-width:100%%;width:auto">' % (
                    url_for('media', rid=rid, fn=name))
            # D251 碎片图自适应：同一题里公式碎片按自身宽高比给高度，不再一律压 2.2em。
            # 固定 2.2em 对「单行公式」够用，但分式/方程组这类接近方块的堆叠公式
            # （比例 1~2.6）被压成一行高，字糊成一条线，是「图太小」投诉的主因。
            _pw2, _ph2 = _img_px(rid, fn)
            _ratio = (_pw2 / float(_ph2 or 1)) if _ph2 else 0.0
            if _ph2 and _ratio <= 2.6:
                # 6/比例：方块图给 6em，接近 2.6 的给 2.3em；上限 7em 防整题撑爆
                _em2 = min(7.0, max(2.2, 6.0 / _ratio))
                return ('<img class="q-img eq" src="%s" '
                        'style="max-height:%.1fem;max-width:100%%;width:auto;vertical-align:middle">'
                        % (url_for('media', rid=rid, fn=name), _em2))
            # 其余宽扁公式按 2.2em（≈35px）行高，比 1.6em 大 35%，字高与正文接近又不破版。
            return '<img class="q-img eq" src="%s" style="max-height:2.2em">' % (
                url_for('media', rid=rid, fn=name))

        if opt:
            # D614：选项公式图与题干同口径等比（wmf 外框×0.0483 / 无wmf单色小裁图×0.0031），
            # 避免选项单行式/小字符被旧档放到 140px 或 1.7em 与选项文字不协调；几何插图仍走下面插图档。
            _ow, _oh = _img_px(rid, fn)
            if _wmf_is_formula(rid, fn):
                _obx = _wmf_size(rid, fn)
                if _obx and _obx[1] > 0:
                    _oem = min(3.2, max(0.85, _obx[1] * 0.0483))
                    return ('<img class="q-img eq" src="%s" '
                            'style="max-height:%.2fem;max-width:100%%;width:auto;vertical-align:middle">'
                            % (url_for('media', rid=rid, fn=name), _oem))
            if _oh and _oh <= 350 and (_oh <= 120 or (_ow / float(_oh)) >= 3.0) \
                    and not _wmf_size(rid, fn):
                _osg, _ork = _img_ink(rid, fn)
                if (_ow / float(_oh)) >= 3.0 and _osg >= 2:
                    return ('<img class="q-img fig" src="%s" '
                            'style="max-height:150px;max-width:240px;height:auto;vertical-align:middle">'
                            % url_for('media', rid=rid, fn=name))
                if _img_color(rid, fn) < 0.05:
                    if (_ow / float(_oh)) >= 3.0:
                        _oem = max(0.85, _oh * 0.0031) if _ork >= 0.8 else 2.5
                    else:
                        _oln = max(1, min(4, _img_textlines(rid, fn)))
                        _oem = (0.87 * _oln + 0.2 * (_oln - 1)) if _oln >= 2 \
                            else max(0.85, _oh * 0.0031)
                    _oem = min(3.2, _oem)
                    return ('<img class="q-img eq" src="%s" '
                            'style="max-height:%.2fem;max-width:100%%;width:auto;vertical-align:middle">'
                            % (url_for('media', rid=rid, fn=name), _oem))
            # 选项里的图：四个选项并排看，但方程组/分式堆叠这类多行结构必须给足高度，
            # 否则整组式子被压成一行大小（#1261491 的四个方程组选项只有 24px 高，看不清）。
            # 判据用位图自身宽高比，不用 wmf 外框——外框和真实位图不是一个量级。
            w0, h0 = _img_px(rid, fn)
            asp = (h0 / float(w0)) if (w0 and h0) else 0.0
            # 单个汉字/字母被抽成图（「的」「α」这类，120×120 左右）：跟文字同高就够了，
            # 按下面的插图档会给到 150px，页面上就是一个巨大的「的」，选项被切成三行（#1260784）
            ew, eh = _img_size(rid, fn)
            # 单个汉字/字母被抽成图（「的」「α」这类，外框 22 单位以内）：跟文字同高就够了。
            # 必须同时卡外框尺寸——只看位图边长会把 59×59 外框的几何图形也判成单字，
            # 四个图形选项被压成 16px、只剩一个撑满 140px（#103）
            lone = False
            if ew and eh and ew <= 22 and eh <= 22 and 0.55 <= asp <= 1.8:
                _s, _r = _img_ink(rid, fn)
                lone = (_s <= 1 and _r >= 0.12)
            if lone:
                kind = 'eq'
                style = ' style="max-height:1.1em;vertical-align:middle"'
            elif opt_scale and eh:
                px = min(140.0, max(14.0, eh * opt_scale))
                kind = 'eq' if px <= 90 else 'fig'
                style = (' style="height:%dpx;width:auto;max-height:none;vertical-align:middle"'
                         % int(round(px)))
            elif asp >= 0.60 and w0 >= 80:
                # 外框读不出来（png 兜底）时退回旧档：成块内容
                kind = 'fig'
                style = ' style="max-height:150px;max-width:240px;height:auto"'
            elif asp >= 0.30 and w0 >= 80:
                kind = 'fig'
                style = ' style="max-height:96px;max-width:190px;height:auto"'
            else:
                # 单行算式（分数、根式、坐标式），按行内公式高度；太窄的小图放大只会糊
                kind = 'eq'
                style = ' style="max-height:1.7em"'
        elif standalone:
            # 题干写着「如图」、整题图不超过 3 张、图又明显高过一行字的：一律按插图。
            # 流程图/几何图的线条把方框连成一片，墨迹只有一段，会被下面各档当成一行公式。
            if _tall_fig:
                # 数轴/时间轴这类横条（位图又扁又长）：按 9em 会给到 140px，数字比正文大
                # 三倍、顶满整行（#1295224 的 1252×163 数轴）。横条封到 2.5em，跟正文同量级。
                _tw5, _th5 = _img_px(rid, fn)
                if _tw5 and _th5 and _th5 <= 250 and _tw5 / float(_th5) >= 5:
                    return ('<img class="q-img fig" src="%s" style="max-height:2.5em;max-width:100%%;width:auto">'
                            % url_for('media', rid=rid, fn=name))
                # D175：宽 120–299px 的中等插图，按原始像素 1:1 上屏。
                # 原来一律封 9em=144px，250×230 的几何图形被压回一半、字看不清；
                # 1:1 显示既最大又不糊（不重采样），换图放大反而会引入插值虚边。
                if 0 < _tw5 <= 300 and _th5 and _th5 <= int(_tw5 * 1.6) and _th5 <= 420:
                    return ('<img class="q-img fig" src="%s" style="width:%dpx;max-width:100%%;height:auto;max-height:none">'
                            % (url_for('media', rid=rid, fn=name), _mid_w(_tw5)))
                return ('<img class="q-img fig" src="%s" style="max-height:min(9em,240px);max-width:100%%;width:auto">'
                        % url_for('media', rid=rid, fn=name))
                # 数轴/时间轴这类横条（位图又扁又长）：按 9em 会给到 140px，数字比正文大
                # 三倍、顶满整行（#1295224 的 1252×163 数轴）。横条封到 2.5em，跟正文同量级。
                _tw5, _th5 = _img_px(rid, fn)
                if _tw5 and _th5 and _th5 <= 250 and _tw5 / float(_th5) >= 5:
                    return ('<img class="q-img fig" src="%s" style="max-height:2.5em;max-width:100%%;width:auto">'
                            % url_for('media', rid=rid, fn=name))
                # D175：宽 120–299px 的中等插图，按原始像素 1:1 上屏。
                # 原来一律封 9em=144px，250×230 的几何图形被压回一半、字看不清；
                # 1:1 显示既最大又不糊（不重采样），换图放大反而会引入插值虚边。
                if 0 < _tw5 <= 300 and _th5 and _th5 <= int(_tw5 * 1.6) and _th5 <= 420:
                    return ('<img class="q-img fig" src="%s" style="width:%dpx;max-width:100%%;height:auto;max-height:none">'
                            % (url_for('media', rid=rid, fn=name), _mid_w(_tw5)))
                return ('<img class="q-img fig" src="%s" style="max-height:min(9em,240px);max-width:100%%;width:auto">'
                        % url_for('media', rid=rid, fn=name))
            # D509（#1745492）：扁条示意图（数轴/刻度尺/装置/几何/测量条）被后面的外框宽扁档
            # （_long/913 条）当成长条公式压到 1.65~1.7em（≈25px），图内标注字糊。题干带图提示、
            # 整题图≤3、位图扁长占满、非 MathType 公式对象/公式裁图、非高饱和彩条（水印/站标/标题框）
            # 的，前置按插图宽档展开，高度等比，绕开后面所有行内压缩档。留白长条公式（ink<0.75）、
            # wmf 公式对象、f 前缀裁图、彩条（color≥0.20）不命中，仍走下面公式/隐藏档。
            if (not opt and _figure_hint(s) and len(IMG_RE.findall(s)) <= 3
                    and not _wmf_is_formula(rid, name)
                    and not re.match(r'^f\d+_\d+_\d+\.png$', fn)
                    and _img_color(rid, fn) < 0.20
                    and 150 <= _pw < 1000 and _ph < 80 and _pw / float(_ph or 1) >= 2.5
                    and _img_ink(rid, fn)[1] >= 0.75):
                return ('<img class="q-img fig" src="%s" '
                        'style="display:block;width:%dpx;max-width:100%%;height:auto;'
                        'max-height:none;margin:6px 0">'
                        % (url_for('media', rid=rid, fn=name), min(360, _mid_w(_pw))))
            # 墨迹判据只在「够宽的大图」或「明显扁的小图」上跑：
            # 近方的小图（统计图、几何图）墨迹也常是一整段，交给尺寸档，别按公式压小
            _segs, _ink = _img_ink(rid, fn) if (
                (w >= 480 and h >= 100) or (w >= 150 and h >= 60 and h < w * 0.5)) else (1, 1.0)
            # 300dpi 抽出来的长条公式图：wmf 外框往往只有几十像素（本题 2286×349 的式子
            # 外框被读成指甲盖大小），后面所有尺寸档都按外框走，结果整条式子压到 0.85em、
            # 12px 高，跟边上文字完全不匹配（#1243253）。位图够宽又够扁、墨迹只有一段的，
            # 直接按行内公式高度显示。
            _w2, _h2 = _img_px(rid, fn)
            _long = False
            if _w2 >= 800 and _h2 and _h2 / float(_w2) < 0.35 and not _tall_fig:
                _s2, _i2 = _img_ink(rid, fn)
                _long = (_s2 <= 1)          # 只有一段墨迹：一行公式；两段以上是并排子图
            if _long:
                kind = 'eq'
                style = ' style="max-height:1.65em"'
            elif (_ph >= 700 and _pw >= 700 and 0.35 <= _ph / float(_pw) <= 3.0
                  and not _figure_hint(s)):
                # 位图是块状大图（≥700×700）、外框却只有几十单位：分式堆叠的公式对象。
                # 下面还有「h<=60 且 w<=220 的窄条一律不放大」那一档，会把这类图
                # 当成被捏碎的符号压到 1.15em=18px —— 位图里字号本来是整屏大，
                # 缩到 18px 后分子分母只剩 2px（#1650672 的 (1)~(4) 四道计算题）。
                # 题干不带「如图」的才是公式；几何图走上面的插图档。
                kind = 'fig'
                style = ' style="max-height:min(6em,120px);max-width:100%%;width:auto"'
            elif _segs <= 1 and _ink <= 0.8:
                # 一整条只有一行墨迹、上下大片留白：一行公式被放大裁成大图，
                # 按行内公式高度显示，否则那行字会顶成半屏
                kind = 'eq'
                style = ' style="max-height:1.7em"'
            elif 0 < h <= 60 and 0 < w <= 220:
                # 高度不到 60px 的窄条，都是被捏碎的公式/符号，按行内显示，绝不能放大
                kind = 'eq'
            elif w >= 600 and h / float(w) < 0.35 and (h < 100 or (_segs <= 1 and _ink <= 0.8)):
                # 整栏宽、扁长（高不到宽的三分之一）的条图，几乎都是「一行公式在 300dpi 下
                # 裁成的长条」，按行内公式高度显示；给 300px 宽会把那行字顶成半屏巨字。
                # 但「两三个子图并排」也是扁长条（1061×273 的三联图），墨迹会分成 2 段以上，
                # 这种是插图不是公式，不能压成 1.65em（#1246982 的图1/图2/图3 被压成一条线）
                kind = 'eq'
                style = ' style="max-height:1.65em"'
            elif w >= 600 and h / float(w) < 0.5:
                # 稍扁的整栏图（多为带坐标系的宽幅插图、并排子图），按 300–460px 宽等比显示
                kind = 'wide'
                _tw = int(w * min(230, h) / float(h or 1))
                style = ' style="width:%dpx;height:auto;max-height:none;max-width:100%%"' % min(820, max(300, _tw))
            elif (0 < _w2 < 120 and 55 <= _h2 < 110
                  and 0.45 <= _h2 / float(_w2 or 1) <= 1.6
                  and (_figure_hint(s) or _tail_only)
                  and len(IMG_RE.findall(s)) <= 3
                  and not _wmf_is_formula(rid, name)):
                # D455：近方形小几何/示意/电路图（位图宽<120、高55–110、近方），题干带「如图」
                # 等图提示或独占一行、整题图不超过 3 张、又不是 MathType 公式对象的，按插图 1:1 显示。
                # 旧 923 档 h<110 一律压成行内公式（1.65em≈26px），这类 97×84 的示意图被压成指甲盖
                # （#1277581）。无图提示/夹在句中的单字符号图仍走下面公式档，不在此放行。
                kind = 'fig'
                style = ' style="width:%dpx;max-width:100%%;height:auto;max-height:none"' % min(300, _w2)
            elif 0 < w < 300 and (h < 110 or h / float(w) < 0.45):
                # 独占一行的窄图、又矮又扁的，是整行公式（如「AB∥CD」「∠DCB=∠CAB」），
                # 按行内公式高度显示，不许放大成插图。
                # 门槛从 h/w<0.9 收到 0.45：统计图/几何图常是 215×193 这种近方小图，
                # 按 0.9 会被压成 2.4em（38px）看不清（#1273585）
                kind = 'eq'
                line_h = float(line or 24)
                style = ' style="max-height:%.1fem"' % min(2.4, max(1.5, h / line_h))
            elif 0 < w < 300:
                # 又窄又高的（竖数轴、立体图），保持原尺寸，不再放大
                kind = 'fig'
                style = ' style="width:%dpx"' % min(300, int(w))
            elif kind in ('eq', 'sm'):
                kind = 'fig'
        else:
            # 夹在字中间的图：先分清它是“公式碎图”还是“真插图”
            n_img = len(IMG_RE.findall(s))
            hint = _figure_hint(s)
            # D176：夹在汉字中间的近方形小图，是 Word 把单个字母/符号抽成图片留下的
            # （「若设小道的宽为【x】米」，#1242868 的 x 是 202×196，按插图档顶成 240px
            # 的巨型字母）。判据：前后紧邻都是汉字（不留标点、空格先剥掉）、尺寸 ≤320、
            # 近方、墨迹不超过两段。真插图几乎不会插在「为…米」这种句子正中间。
            _wg, _hg = _img_px(rid, fn)
            if (0 < _wg <= 320 and 0 < _hg <= 320 and 0.6 <= _hg / float(_wg) <= 1.7):
                _bg = re.sub(r'\s+$', '', s[:m.start()])[-1:]
                _ag = re.sub(r'^\s+', '', s[m.end():])[:1]
                if (re.match(r'[\u4e00-\u9fff]', _bg or '') and re.match(r'[\u4e00-\u9fff]', _ag or '')
                        and _img_ink(rid, fn)[0] <= 2):
                    return ('<img class="q-img eq" src="%s" style="max-height:1.35em;vertical-align:middle">'
                            % url_for('media', rid=rid, fn=name))
            # 同上：题干带「如图」且图明显高过一行字的，即使贴在文字后面也按插图显示
            if _tall_fig:
                return ('<img class="q-img fig" src="%s" style="max-height:min(9em,240px);max-width:100%%;width:auto">'
                        % url_for('media', rid=rid, fn=name))
            # 夹在字中间的 300dpi 长条公式图（wmf 外框只有几十像素，按外框会被压到 12px，
            # 跟边上文字完全不匹配）：位图够宽够扁、只有一段墨迹，就按行内公式高度上屏
            _wl, _hl = _img_px(rid, fn)
            if _wl >= 800 and _hl and _hl / float(_wl) < 0.35 and not _tall_fig:
                _sl, _il = _img_ink(rid, fn)
                if _sl <= 1:
                    return ('<img class="q-img eq" src="%s" style="max-height:1.65em">'
                            % url_for('media', rid=rid, fn=name))
            # 夹在字中间的单个汉字/字母图（题干里「xx 【的】 xx」这种），跟文字同高显示；
            # 这类图宽高都小于 400、只有一行墨迹，是 Word 把中文/符号单独做成公式对象留下的
            _w1, _h1 = _img_px(rid, fn)
            if 0 < _w1 <= 400 and 0 < _h1 <= 400 and 0.55 <= (_h1 / float(_w1)) <= 1.8:
                _s1, _r1 = _img_ink(rid, fn)
                if _s1 <= 1 and _r1 >= 0.12:
                    return ('<img class="q-img eq" src="%s" style="max-height:1.2em;vertical-align:middle">'
                            % url_for('media', rid=rid, fn=name))
            ratio = (h / float(line)) if (line and h) else 0.0
            # 扁长条且很矮的，才是一段公式；长宽比大但很高的，其实是宽幅几何图
            strip = bool(w and h and w / float(h) > 1.6 and h <= 75)
            # 外框扁不等于内容是一行。3488×1664 的两行不等式组，Word 外框只有 145×69
            # （宽高比 2.1、外框高 69<80），落进 strip 后被压成 1.75em=27px，图上的式子
            # 只剩 7px，比正文小一半（#1295224）。位图又高又不够扁的（高≥800 且宽高比<3）
            # 是块状结构，不是单行长条，退出 strip 交给下面的插图档。
            if strip:
                _pw0, _ph0 = _img_px(rid, fn)
                if _ph0 >= 800 and _pw0 / float(_ph0) < 3.0:
                    strip = False
            if w >= 600 and h >= 100 and h / float(w) < 0.35:
                # 高不到宽 1/3 的整栏长条，是单行公式：按行内公式高度，别放大成巨字
                kind = 'eq'
                style = ' style="max-height:1.65em"'
            elif w >= 600 and h >= 100 and w / float(h) >= 2.0:
                # 整栏宽的长条（一行公式在 300dpi 下裁出来的），按 300–460px 宽等比显示
                kind = 'wide'
                style = ' style="width:%dpx;height:auto;max-height:none"' % min(460, max(300, int(w * 0.22)))
            elif hint and n_img <= 3 and h >= 80 and w >= 100:
                # 整题只挂一两张图、题干又写着“如图”，且够宽，才是几何/坐标系图，按插图显示；
                # 窄的多半是行内公式（如「k/x（k≠0）」），交给下面的公式档，别放大。
                # 宽度门槛从 180 收到 100：136×116 的小条形图曾被当公式压成 1.75em（#1273582）
                kind = 'fig'
                style = ' style="max-height:min(9em,240px)"'
            elif ratio >= 2.5 and not strip:
                # 比一行字高出两倍多、又不是扁条，是真图（坐标系/几何图），给个中等尺寸
                kind = 'fig'
                style = ' style="max-height:min(6em,160px)"'
            elif h >= 100 and w >= 100 and not strip:
                # 兜底：宽高都过百、且不是扁条的，按插图给它的自然尺寸，别再压成一行字
                # D175：120–299px 的中等图按原始像素 1:1 显示（封 240px 高会把它缩回一半）
                kind = 'fig'
                if w <= 300 and h <= int(w * 1.6) and h <= 420:
                    style = ' style="width:%dpx;max-width:100%%;height:auto;max-height:none"' % _mid_w(w)
                else:
                    style = ' style="max-height:%dpx;max-width:100%%;width:auto"' % min(240, h)
            else:
                kind = 'eq'
                # D257（#1696740/#1706434/#1706450）：位图是「横向排开的一整条式子」——
                # 84×35 的 x−3/(x−2)+1=3/(2−x)、2240×896 的 3/(x−1)+2=x/(x−1)。
                # wmf 外框都只有两三行字高，于是落进 1.05~1.15em≈18px，2240 宽的式子缩成
                # 45×18、84 宽的缩成 34×14，整条公式糊成一条线。宽高比 ≥1.8 且位图 ≥70px 宽的
                # 按位图高度给 50~90px（小图放大 2.5 倍、大图直接封到 90px）；
                # 单个符号（√5 20×18、10/3 21×35）宽高比不足 1.8，仍按行内高度。
                _pw5, _ph5 = _img_px(rid, fn)
                _few5 = len(IMG_RE.findall(s)) <= 3
                _hw5 = _pw5 / float(_ph5) if _ph5 else 0
                _wm5 = _wmf_size(rid, fn)
                # D482：wmf 公式对象同名 png 按 300dpi 渲染，位图宽高比虚高；外框高 <30 是
                # 单行行内公式（行内短标签/单值），不进放大档，交回下面的行内 em；
                # 外框高 ≥30（多行整式/不等式组）才按位图高度放大。无 wmf 的纯位图维持原判据。
                _ok5 = (_wm5 is None or _wm5[1] >= 30)
                if _few5 and _pw5 >= 70 and _ph5 >= 30 and _hw5 >= 1.8 and _ok5:
                    _hp5 = min(90, max(50, int(round(_ph5 * (2.5 if _ph5 < 60 else 1.0)))))
                    _wp5 = int(round(_hp5 * _hw5))
                    if _wp5 > 560:
                        # 极扁的长条（389×45 的「8.64」段、材料截图条）：按高给会撑到 780px 宽，
                        # 改按宽度封 560px，高度随比例（65px 上下）
                        style = (' style="width:560px;height:auto;max-height:none;'
                                 'max-width:100%%;vertical-align:middle"')
                    else:
                        style = (' style="height:%dpx;max-height:none;width:auto;'
                                 'max-width:100%%;vertical-align:middle"' % _hp5)
                else:
                    em = 1.05 if strip else 1.15
                    # 高清长条公式（300dpi 抽出来的 6816×896 这类）：wmf 外框只有 213×28，
                    # 落进 strip 档按 1.05em=16px 上屏，6816px 宽的式子压到 120px，糊成一团灰（#1228204）
                    _w3, _h3 = _img_px(rid, fn)
                    if strip and _w3 >= 1200 and _h3 and _h3 / float(_w3) < 0.25:
                        em = 1.65
                    if ratio:
                        em = min(1.75, max(0.9, em * ratio))
                    style = ' style="max-height:%.2fem"' % em

        if kind in ('eq', 'sm') and not style:
            # D255（#1724363）：214×45 的数轴图被判行内公式，按 0.95em≈14px 高上屏，
            # 整条轴缩成 67px 宽，刻度与 A/B/C/D 全糊成一条线。数轴/刻度尺/程序框这类
            # 「细长条 + 题干写着如图 + 全题就一两张图」是插图，不是公式，按位图 2 倍宽显示。
            _pw4, _ph4 = _img_px(rid, fn)
            _few4 = len(IMG_RE.findall(s)) <= 3
            _ratio4 = _pw4 / float(_ph4) if _ph4 else 0
            _wm4 = _wmf_size(rid, fn)
            _ok4 = (_wm4 is None or _wm4[1] >= 30)
            if (_figure_hint(s) and _pw4 >= 160 and 0 < _ph4 <= 80
                    and _ratio4 >= 2.0 and _few4):
                style = (' style="width:%dpx;max-width:100%%;height:auto;'
                         'vertical-align:middle"' % min(900, max(_pw4, _pw4 * 2)))
            elif (_few4 and _pw4 >= 70 and _ratio4 >= 1.8 and _ph4 >= 30 and _ok4):
                # D257（#1696740/#1706434/#1706450）：宽扁的**整式**公式图
                # （84×35 的「x−3/(x−2)+1=3/(2−x)」、2240×896 的「3/(x−1)+2=x/(x−1)」）
                # 被判 eq 走 _eq_style，按正文一行高（≈18px）上屏：2240 宽的式子缩成 45×18，
                # 84 宽的缩成 34×14，整条公式糊成一条线。这类是「横向排开的一整条式子」，
                # 不是单个符号，按位图高度给到 50~90px（小图放大 2.5 倍、大图直接压到 90px）。
                # 单个符号（√5 20×18、10/3 21×35）宽高比 <1.8，仍走原行内高度。
                _hp4 = min(90, max(50, int(round(_ph4 * (2.5 if _ph4 < 60 else 1.0)))))
                style = (' style="height:%dpx;max-height:none;width:auto;'
                         'max-width:100%%;vertical-align:middle"' % _hp4)
            else:
                style = _eq_style(rid, fn)
        if kind == 'fig' and not style and not opt:
            # 插图的自然尺寸就是它在卷面上的大小（wmf 读外框，png 用像素），
            # 按它封顶，别一律套 270px 把一张小示意图顶成半屏
            style = ' style="max-height:%dpx;max-width:100%%;width:auto"' % min(260, max(60, h))
        return '<img class="q-img %s" src="%s"%s>' % (
            kind, url_for('media', rid=rid, fn=name), style)

    def _figure(m):
        fn = m.group(1)
        w, h = _img_size(rid, fn)
        return ('<img class="q-img fig" src="%s" style="max-height:%dpx;max-width:100%%">'
                % (url_for('media', rid=rid, fn=_media_name(fn)), min(240, max(80, h or 200))))

    s = FIG_RE.sub(_figure, s)
    s = IMG_RE.sub(_img, s)
    # 连着排的一串插图（一张大图被切成几块，或一组教具图）横向并排，
    # 否则每张各占一行、叠起来一两米长。3 张以上按小图组压到 110px，
    # 两张的多是统计图/几何图，保留各自尺寸（220px 内），不然看不清
    def _figrow(m):
        inner = m.group(1)
        n = inner.count('<img')
        cls = 'fig-row tight' if n >= 3 else 'fig-row'
        return '<span class="%s">%s</span>' % (cls, inner)
    s = FIGROW_RE.sub(_figrow, s)
    s = _tableize(s)
    # 线性化的公式文本（√(18)、√((1)/(2))、√(5(1)/(3))、2√(3)-√(27)）排成
    # 根号带上划线、分数上下堆叠，否则满屏嵌套括号读不出原式（#1784621）
    s = mathfmt.mathify(s)
    s = s.replace('\n', '<br>')
    return Markup(s)


def render_q(text, rid, opt=False):
    """渲染入口：统一给题目图加懒加载/异步解码，减少一页几十张图对首屏的阻塞。
    包在 _render_q_impl 外层，不影响内部 FIGROW_RE 对 img 标记的识别。"""
    html = _render_q_impl(text, rid, opt)
    s = str(html).replace('<img class="q-img',
                          '<img loading="lazy" decoding="async" class="q-img')
    # 题目图对读屏用户不可见内容，至少给出图像角色说明；按渲染档位区分描述
    for kind, label in (('eq', '数学公式'), ('fig', '题目插图'), ('wide', '题目材料图')):
        s = s.replace('<img loading="lazy" decoding="async" class="q-img %s"' % kind,
                      '<img loading="lazy" decoding="async" class="q-img %s" alt="%s"' % (kind, label))
    return Markup(s)


def _tableize(html):
    """把「商品名 | 单价 | 数量」这种连续带竖线的行渲染成表格。

    解析器把表格拍平成一行行文本，页面上原本是一串「|」，尤其表格题根本没法读。
    只处理连续 2 行以上、每行至少 2 个竖线、且拆出来列数自洽的块，首行当表头。

    2026-12-01 修：绝对值符号不算表格。`|x-2|+|x-4|` 这类算式一行里有好几个竖线，
    连续几行就会被误拆成表格（#965393 的整段解析变成表格，代数全散架）。
    判据收紧为「竖线两侧要有空白，或行首/行尾就是竖线」，否则不转。

    2026-12-16 D451：待填表数据行以 `|` 结尾、尾部空列被 `strip('|')` 剥掉，
    比表头少一列，列数自洽检查不通过时表头行会被踢出表外、剩余行自成错表
    （#1252759）。改为 split 保留首尾空段、按列数补齐（头空表左补、其余右补）；
    列数差 >1 的双行合并表头表整块保留文本不转；判定失败整块跳过（i=j），
    不再只跳首行让余行自成错表。代数式误拆仍由 is_row 的空白判据负责，
    不做整块公式特征拦截——根号/△/≤≥ 在物理实验表、统计区间表、几何图形表
    里同样高频，整块护栏会误伤大量真实表。
    """
    if '|' not in html:
        return html
    sep = re.compile(r'\s\|\s|\s\||\|\s')

    def is_row(ln):
        s = (ln or '').strip()
        if s.count('|') < 2:
            return False
        if not (s.startswith('|') or s.endswith('|') or sep.search(s)):
            return False
        return True

    lines = html.split('\n')
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if is_row(ln):
            j, rows = i, []
            while j < len(lines) and is_row(lines[j]):
                rows.append([c.strip() for c in lines[j].split('|')])
                j += 1
            if (len(rows) >= 2 and min(len(r) for r in rows) >= 2
                    and max(len(r) for r in rows) <= 12):
                # D256（#1777822/#1262099）：原来只认「列数完全一致且 ≤8 列」，
                # 成绩统计表（表头+8 档分数=9 列、序号+9 档=10 列）一律不转，
                # 页面上就是一排竖线的长文本，用户报「图表错误」。
                # 放宽到 12 列，并允许「表头比数据行少一列」——晚宴式表头
                # `| 平均数 | 中位数 | 众数` 行首带竖线、左列留空，原来会被当成普通行丢掉，
                # 于是「敦煌」顶上去当表头（#1262099 的表头整行丢失）。
                widths = [len(r) for r in rows]
                n = max(widths)
                if len(set(widths)) > 1:
                    # D451：列数差 >1 的合并双行表头表，整块保留文本不转；
                    # 判定失败整块跳过（i=j），不再只跳首行让余行自成错表。
                    if n - min(widths) > 1:
                        out.extend(lines[i:j])
                        i = j
                        continue
                    head_empty = bool(rows[0]) and rows[0][0] == ''
                    if min(widths) == n - 1 and widths[0] == n - 1:
                        rows = [[''] + r if len(r) == n - 1 else r for r in rows]
                    elif head_empty:
                        rows = [[''] + r if len(r) < n else r for r in rows]
                    else:
                        rows = [r + [''] * (n - len(r)) for r in rows]
                t = ['<table class="q-table">']
                for k, r in enumerate(rows):
                    tag = 'th' if k == 0 else 'td'
                    t.append('<tr>' + ''.join('<%s>%s</%s>' % (tag, c, tag) for c in r) + '</tr>')
                t.append('</table>')
                out.append(''.join(t))
                i = j
                continue
        out.append(ln)
        i += 1
    return '\n'.join(out)


app.jinja_env.filters['render_q'] = render_q


@lru_cache(maxsize=128)
def _static_ver(filename):
    """静态文件 mtime 作为指纹：内容一改 URL 就变，浏览器可长缓存不担心旧文件。"""
    try:
        return int(os.path.getmtime(os.path.join(app.static_folder, filename)))
    except OSError:
        return 0


def static_url(filename):
    return url_for('static', filename=filename, v=_static_ver(filename))


app.jinja_env.globals['static_url'] = static_url

# 站点对外域名：多域名/测试环境用 SITE_BASE 覆盖，canonical、OG、sitemap 统一读取
SITE_BASE = os.environ.get('SITE_BASE', 'https://aijinlaoshi.com').rstrip('/')
app.jinja_env.globals['SITE_BASE'] = SITE_BASE


# ---------------- 待复核标记 + 一键报错（D22） ----------------
# 思路：可疑题不隐藏、不拦着用，只在题号旁挂一枚灰色「待复核」，
# 老师组卷/讲评时顺手点一下就能报错，报错落 q_report 表，自动进质检总览的「报错目录」。
# 这样发现问题的成本摊到日常动作里，不用另组织人扫库。
_RQ = {'ids': set(), 'at': 0.0}


def _role_of(u):
    try:
        return (u['role'] if u else '') or ''
    except Exception:
        return ''


def rq_ids(refresh=False):
    """可疑题 id 集合（quality_flags 里 active 的），10 分钟缓存一次"""
    import time as _t
    if refresh or not _RQ['ids'] or _t.time() - _RQ['at'] > 600:
        try:
            _RQ['ids'] = {r['qid'] for r in db.qall(
                'SELECT DISTINCT qid FROM quality_flags WHERE active=1')}
        except Exception:
            _RQ['ids'] = set()
        _RQ['at'] = _t.time()
    return _RQ['ids']


def rq_tag(qid, rid=None, u=None):
    """模板里用：{{ rq_tag(q.id, q.resource_id, u) }}，非老师或非可疑题返回空串"""
    if _role_of(u) not in ('teacher', 'admin'):
        return Markup('')
    try:
        qid = int(qid)
    except Exception:
        return Markup('')
    if qid not in rq_ids():
        return Markup('')
    return Markup(
        '<button type="button" class="rq-tag" data-qid="%d" data-rid="%s" '
        'onclick="rqOpen(this)" title="这道题有已知毛病，点一下报错，会自动进报错目录">待复核</button>'
        % (qid, rid if rid is not None else ''))


app.jinja_env.globals['rq_tag'] = rq_tag
app.jinja_env.globals['rq_has'] = lambda qid, u=None: (_role_of(u) in ('teacher', 'admin')
                                                       and int(qid or 0) in rq_ids())



def json_loads(s, default):
    try:
        return json.loads(s) if s else default
    except Exception:
        return default


def qcount(user_id=None):
    if user_id:
        return db.q1('SELECT COUNT(*) c FROM answers a JOIN exams e ON a.exam_id=e.id '
                     "WHERE e.user_id=? AND a.verdict IN ('right','wrong','partial','pending')", (user_id,))['c']
    return 0


# ---------------- 登录注册 ----------------
_LOCAL_HOSTS = ('127.0.0.1', 'localhost')


def _is_private_host(host):
    """本机/内网地址不做 https 跳转，否则本地调试会被踢到 https://127.0.0.1"""
    h = (host or '').split(':')[0].lower()
    if not h or h in _LOCAL_HOSTS or h.endswith('.local'):
        return True
    if h.startswith('192.168.') or h.startswith('10.') or h.startswith('127.'):
        return True
    if h.startswith('172.'):
        try:
            if 16 <= int(h.split('.')[1]) <= 31:
                return True
        except Exception:
            pass
    return False


@app.before_request
def _force_https_and_apex():
    """www 与 http 都 301 到 https://站点根域，避免卡密、账号密码走明文"""
    if request.method not in ('GET', 'HEAD'):
        return None
    host = (request.host or '').lower()
    if _is_private_host(host):
        return None
    bare = host.split(':')[0]
    proto = (request.headers.get('X-Forwarded-Proto') or request.scheme or '').lower()
    target = None
    if bare.startswith('www.'):
        target = 'https://' + bare[4:] + request.path
    elif proto == 'http':
        target = 'https://' + bare + request.path
    if target and request.query_string:
        target += '?' + request.query_string.decode('utf-8', 'ignore')
    if target:
        return redirect(target, code=301)
    return None


_LANDING_STAT = {'n': 0, 'ts': 0.0}


def public_bank_count():
    """落地页用的题库总数（与「道结构化题库」口径一致）：5 分钟缓存，失败回退上次值。"""
    now = time.time()
    if _LANDING_STAT['n'] and now - _LANDING_STAT['ts'] < 300:
        return _LANDING_STAT['n']
    try:
        n = db.q1('SELECT COUNT(*) c FROM questions')['c'] or 0
    except Exception:
        n = _LANDING_STAT['n']
    _LANDING_STAT.update(n=n, ts=now)
    return n


@app.route('/', methods=['GET'])
def index():
    if session.get('uid'):
        return redirect(url_for('study'))
    n = public_bank_count()
    return render_template('landing.html', bank_total=n, bank_wan=round(n / 10000.0, 1),
                           grade_count=len(config.GRADES), subject_count=len(config.SUBJECTS))


# ---------------- 房产站「深圳各小区最低单价房源」：/home ----------------
# 原来跑在 8021 独立端口（tools\home_site_server.py），现在并入本服务，
# 内网 http://192.168.3.12:8000/home、外网 https://aijinlaoshi.com/home 同一套代码。
# 网校的「学习台」原路由 /home 已改到 /study，避免路径冲突。
HOME_SITE_DIR = os.path.abspath(os.environ.get('HOME_SITE_DIR') or r'E:\jin\netclass\home')
_home_gz_cache = {}
_HOME_TEXT_EXT = ('.html', '.json', '.js', '.css', '.svg')
_HOME_IMG_EXT = ('.jpg', '.jpeg', '.png', '.webp', '.gif')
_HOME_MIME = {'.html': 'text/html; charset=utf-8', '.json': 'application/json',
              '.js': 'application/javascript; charset=utf-8',
              '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml'}


def _home_send(rel):
    base = HOME_SITE_DIR
    path = os.path.abspath(os.path.join(base, rel))
    if path != base and not path.startswith(base + os.sep):
        abort(404)
    if not os.path.isfile(path):
        abort(404)
    ext = os.path.splitext(path)[1].lower()
    size = os.path.getsize(path)
    mt = os.path.getmtime(path)
    ua = request.headers.get('Accept-Encoding') or ''
    # 文本资源现场 gzip：壳页 799 KB → 约 300 KB，6.2 MB 的 chunk 也压到 1/4，外网隧道省一大半等待
    if ext in _HOME_TEXT_EXT and size > 1024 and 'gzip' in ua:
        key = (path, mt, size)
        buf = _home_gz_cache.get(key)
        if buf is None:
            import gzip as _gz
            with open(path, 'rb') as f:
                buf = _gz.compress(f.read(), 6)
            if len(_home_gz_cache) > 300:
                _home_gz_cache.clear()
            _home_gz_cache[key] = buf
        resp = Response(buf)
        resp.headers['Content-Type'] = _HOME_MIME.get(ext, 'application/octet-stream')
        resp.headers['Content-Encoding'] = 'gzip'
        resp.headers['Content-Length'] = str(len(buf))
        resp.headers['Vary'] = 'Accept-Encoding'
    else:
        resp = send_file(path, conditional=True)
        if ext in _HOME_MIME:
            resp.headers['Content-Type'] = _HOME_MIME[ext]
    if ext in _HOME_IMG_EXT:
        resp.headers['Cache-Control'] = 'public, max-age=604800'
    elif ext == '.json':
        resp.headers['Cache-Control'] = 'public, max-age=300'
    else:
        resp.headers['Cache-Control'] = 'no-cache'
    return resp


@app.route('/home')
@app.route('/home/')
def home_site():
    return _home_send('index.html')


@app.route('/home/<path:rel>')
def home_site_file(rel):
    return _home_send(rel)


@app.route('/zujuan', methods=['GET'])
def zujuan():
    return render_template('zujuan.html')


# ---------------- 课程体系（对外公开，从题库真实聚合） ----------------
@app.route('/courses', methods=['GET'])
def courses():
    """把现有题库按 学段→学科→课程包 聚合，给访客一个可理解的课程体系。

    只取公开资源：排除内部卷、答案卷、重复卷、非试卷；不暴露任何学员数据。
    全部聚合在 resources 表（约 5 万行）上做，毫秒级。
    """
    pub = ("dup_of IS NULL AND COALESCE(internal_only,0)=0"
           " AND COALESCE(is_answer_key,0)=0"
           " AND COALESCE(parse_status,'')<>'notpaper'")
    rows = db.qall("""SELECT stage, subject,
        SUM(CASE WHEN category IN ('讲义','教辅整书') THEN 1 ELSE 0 END) lecture,
        SUM(CASE WHEN category IN ('单元测试','同步练') THEN 1 ELSE 0 END) unit,
        SUM(CASE WHEN category IN ('模拟卷','统考真题','校考真题','竞赛·选拔卷') THEN 1 ELSE 0 END) exam,
        SUM(CASE WHEN category IN ('专项训练','专题训练') THEN 1 ELSE 0 END) special,
        COUNT(*) total, COALESCE(SUM(question_count),0) q
        FROM resources WHERE """ + pub + """
        GROUP BY stage, subject""")
    order = {s: i for i, s in enumerate(config.STAGES)}
    cards = []
    for r in rows:
        st, sj = r['stage'] or '', r['subject'] or ''
        if st not in order or not sj:
            continue
        cards.append({
            'stage': st, 'subject': sj,
            'lecture': int(r['lecture'] or 0), 'unit': int(r['unit'] or 0),
            'exam': int(r['exam'] or 0), 'special': int(r['special'] or 0),
            'total': int(r['total'] or 0), 'q': int(r['q'] or 0),
        })
    cards.sort(key=lambda c: (order[c['stage']], -c['total'], c['subject']))
    by_stage = {s: [c for c in cards if c['stage'] == s] for s in config.STAGES}
    summary = {
        'materials': sum(c['total'] for c in cards),
        'questions': sum(c['q'] for c in cards),
        'subjects': len(set(c['subject'] for c in cards)),
        'stages': [s for s in config.STAGES if by_stage[s]],
    }
    return render_template('courses.html', u=current_user(), by_stage=by_stage,
                           summary=summary, stages=config.STAGES)


@app.route('/sitemap.xml', methods=['GET'])
def sitemap_xml():
    base = SITE_BASE
    pages = [
        (base + url_for('index'), '1.0', 'daily'),
        (base + url_for('courses'), '0.9', 'weekly'),
        (base + url_for('zujuan'), '0.8', 'weekly'),
        (base + url_for('rk.redeem'), '0.6', 'weekly'),
    ]
    today = datetime.date.today().isoformat()
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, prio, freq in pages:
        xml.append('  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>'
                   % (loc, today, freq, prio))
    xml.append('</urlset>')
    return Response('\n'.join(xml), mimetype='application/xml')


@app.route('/robots.txt', methods=['GET'])
def robots_txt():
    body = ('User-agent: *\n'
            'Allow: /\n'
            'Disallow: /teacher\n'
            'Disallow: /teacher/\n'
            'Disallow: /qc\n'
            'Disallow: /qc/\n'
            'Disallow: /account\n'
            'Disallow: /api/\n'
            'Sitemap: https://aijinlaoshi.com/sitemap.xml\n')
    return Response(body, mimetype='text/plain')


@app.route('/login', methods=['GET', 'POST'])
def login():
    ip = client_ip()
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        left = _login_lock_left(ip, username)
        if left > 0:
            mins = int(math.ceil(left / 60.0))
            flash('这个账号在同一网络下连续输错太多次，已临时锁定，%d 分钟后再试' % mins)
            return render_template('login.html', grades=config.GRADES, subjects=config.SUBJECTS), 429
        password = request.form.get('password') or ''
        u = db.q1('SELECT * FROM users WHERE username=?', (username,))
        if u and check_password_hash(u['password_hash'], password):
            # 密码对了才谈停用，避免拿登录页试探某个账号是否存在
            if u['disabled']:
                flash('这个账号已被老师停用，如需恢复请联系老师')
                return render_template('login.html', grades=config.GRADES, subjects=config.SUBJECTS)
            session['uid'] = u['id']
            db.execute('UPDATE users SET last_login=? WHERE id=?', (now_str(), u['id']))
            _note_login_ip(u['id'])
            db.execute('DELETE FROM login_fails WHERE ip=? AND username=?', (ip, _fail_key(username)))
            return redirect(request.args.get('next') or url_for('study'))
        _note_login_fail(ip, username)
        left = _login_lock_left(ip, username)
        if left > 0:
            flash('这个账号在同一网络下连续输错太多次，已临时锁定，%d 分钟后再试' % int(math.ceil(left / 60.0)))
            return render_template('login.html', grades=config.GRADES, subjects=config.SUBJECTS), 429
        flash('账号或密码不正确')
    return render_template('login.html', grades=config.GRADES, subjects=config.SUBJECTS)


LOGIN_FAIL_LIMIT = 10          # 同一「账号+IP」连续失败次数
LOGIN_FAIL_WINDOW = 15 * 60    # 只看最近 15 分钟内的失败
LOGIN_LOCK_SECONDS = 15 * 60   # 第 10 次失败后锁 15 分钟


def _fail_key(username):
    """失败计数的账号键：去空格、转小写，避免 Admin / admin 当两个账号绕过"""
    return (username or '').strip().lower()[:40]


def _login_lock_left(ip, username):
    """同一账号在同一 IP 下，最近 15 分钟失败达 10 次就锁定，返回剩余秒数；0 表示未锁"""
    since = (datetime.datetime.now() - datetime.timedelta(seconds=LOGIN_FAIL_WINDOW)).strftime('%Y-%m-%d %H:%M:%S')
    rows = db.qall('SELECT ts FROM login_fails WHERE ip=? AND username=? AND ts>=? ORDER BY ts DESC LIMIT ?',
                   (ip, _fail_key(username), since, LOGIN_FAIL_LIMIT))
    if len(rows) < LOGIN_FAIL_LIMIT:
        return 0
    try:
        t10 = datetime.datetime.strptime(rows[-1]['ts'], '%Y-%m-%d %H:%M:%S')
    except Exception:
        return 0
    left = (t10 + datetime.timedelta(seconds=LOGIN_LOCK_SECONDS) - datetime.datetime.now()).total_seconds()
    return max(0, int(left))


def _note_login_fail(ip, username):
    """记一次失败；锁定期间不再记录，否则窗口一直滑动会锁不完"""
    try:
        if not ip or ip == '-':
            return
        db.execute('INSERT INTO login_fails(ip,username,ts) VALUES(?,?,?)',
                   (ip, _fail_key(username), now_str()))
        old = (datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')
        db.execute('DELETE FROM login_fails WHERE ts<?', (old,))
    except Exception:
        pass


def _note_login_ip(uid):
    """这个账号第一次从某个 IP 登录时记一条，老师在首页看到提示；同一 IP 只记一次"""
    try:
        ip = client_ip()
        if not ip or ip == '-':
            return
        if db.q1('SELECT id FROM login_events WHERE user_id=? AND ip=? LIMIT 1', (uid, ip)):
            return
        db.execute('INSERT INTO login_events(user_id,ip,ua,ts,seen) VALUES(?,?,?,?,0)',
                   (uid, ip, (request.headers.get('User-Agent') or '')[:180], now_str()))
    except Exception:
        pass


@app.route('/register', methods=['POST'])
def register():
    username = (request.form.get('username') or '').strip()
    password = request.form.get('password') or ''
    name = (request.form.get('name') or '').strip() or username
    grade = request.form.get('grade') or ''
    subjects = request.form.getlist('subjects')
    role = request.form.get('role') or 'student'
    if len(username) < 3 or len(password) < 6:
        flash('账号至少3位、密码至少6位')
        return redirect(url_for('login'))
    if db.q1('SELECT id FROM users WHERE username=?', (username,)):
        flash('该账号已存在')
        return redirect(url_for('login'))
    if role == 'teacher' and request.form.get('teacher_code') != config.TEACHER_CODE:
        role = 'student'
    approved = 1 if role == 'teacher' else 0
    db.execute('INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved) VALUES(?,?,?,?,?,?,?,?)',
               (username, generate_password_hash(password), name, role, grade, ','.join(subjects), now_str(), approved))
    u = db.q1('SELECT * FROM users WHERE username=?', (username,))
    session['uid'] = u['id']
    if approved:
        flash('注册成功，已为你按年级和科目准备好资料')
    else:
        flash('注册成功。导出试卷和下载原卷需要老师确认账号，确认后即可下载 Word 和原卷；也可以直接用卡密进入组卷。')
    return redirect(url_for('study'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/account', methods=['GET', 'POST'])
@login_required
def account():
    """改密码：老师、学生都用这一页"""
    u = current_user()
    if request.method == 'POST':
        old = request.form.get('old_password') or ''
        new = (request.form.get('new_password') or '').strip()
        new2 = (request.form.get('new_password2') or '').strip()
        if not check_password_hash(u['password_hash'], old):
            flash('原密码不正确')
        elif len(new) < 6:
            flash('新密码至少 6 位')
        elif new != new2:
            flash('两次输入的新密码不一致')
        elif new == old:
            flash('新密码不能和原密码相同')
        else:
            db.execute('UPDATE users SET password_hash=? WHERE id=?', (generate_password_hash(new), u['id']))
            flash('密码已修改，下次登录请用新密码')
            return redirect(url_for('account'))
    students = []
    if u['role'] == 'teacher':
        students = db.qall("SELECT id, name, username, grade FROM users WHERE role='student' ORDER BY grade, name")
    return render_template('account.html', u=u, students=students)


@app.route('/account/reset/<int:uid>', methods=['POST'])
@login_required
def account_reset(uid):
    """老师给某个学生批量重设密码（学生忘密码时用）"""
    u = current_user()
    if u['role'] != 'teacher':
        flash('只有老师可以重设学生密码')
        return redirect(url_for('account'))
    stu = db.q1('SELECT * FROM users WHERE id=? AND role=?', (uid, 'student'))
    if not stu:
        flash('学员不存在')
        return redirect(url_for('account'))
    pwd = (request.form.get('password') or '').strip()
    if not pwd:
        flash('请填写新密码')
        return redirect(url_for('account'))
    if len(pwd) < 6:
        flash('密码至少 6 位')
        return redirect(url_for('account'))
    db.execute('UPDATE users SET password_hash=? WHERE id=?', (generate_password_hash(pwd), uid))
    flash('已把 %s（%s）的密码重设为：%s' % (stu['name'], stu['username'], pwd))
    return redirect(url_for('account'))


# ---------------- 首页 ----------------
@app.route('/study')
@login_required
def study():
    u = current_user()
    exams = db.qall('SELECT * FROM exams WHERE user_id=? ORDER BY id DESC LIMIT 5', (u['id'],))
    pairs = recent_pairs(u['id'], limit=120)
    tags = analyzer.tag_report(pairs)
    weak = [t for t in tags if t['level'] in ('薄弱', '需巩固')][:5]
    done = qcount(u['id'])
    avg = db.q1("SELECT AVG(score) a FROM exams WHERE user_id=? AND status='done' AND score IS NOT NULL", (u['id'],))['a']
    subs = [s for s in (u['subjects'] or '').split(',') if s]
    rec = []
    if subs and u['grade']:
        rec = db.qall(
            'SELECT id,name,category FROM resources WHERE dup_of IS NULL AND COALESCE(internal_only,0)=0 '
            'AND grade=? AND subject=? '
            'AND category IN ("讲义","专项训练","同步练","教辅整书") ORDER BY question_count DESC, mtime DESC LIMIT 6',
            (u['grade'], subs[0]))
    hw = db.qall("SELECT * FROM homework WHERE student_id=? AND status<>'done' "
                 "ORDER BY due_date='', due_date, id DESC LIMIT 4", (u['id'],))
    return render_template('home.html', u=u, exams=exams, weak=weak, done=done,
                           avg=round(avg, 1) if avg else 0, rec=rec, subjects=subs, hw=hw,
                           bank_q=db.q1('SELECT COUNT(*) c FROM questions WHERE has_answer=1')['c'])


def recent_pairs(user_id, limit=200):
    rows = db.qall(
        """SELECT q.*, a.verdict, a.final_score, a.auto_score, a.user_answer, e.subject AS e_subject
           FROM answers a JOIN exams e ON a.exam_id=e.id JOIN questions q ON a.question_id=q.id
           WHERE e.user_id=? AND a.verdict IN ('right','wrong','partial','pending','blank')
           ORDER BY a.id DESC LIMIT ?""", (user_id, limit))
    out = []
    for r in rows:
        r['tag_list'] = json_loads(r.get('points'), [])
        score = r['final_score'] if r['final_score'] is not None else (r['auto_score'] or 0)
        out.append((r, r['verdict'], score))
    return out


# ---------------- 搜索加速（FTS5 trigram，可选） ----------------
def _fts_ready(name):
    """索引表是否已建。由 tools/build_search_index.py 建立，未建时自动降级 LIKE。
    2026-12-29 C worker 建议：同时校验 3 个同步触发器（旧脚本曾把触发器列名写错），
    表在但触发器缺失时索引会陈旧，宁可降级 LIKE 也不读坏索引。
    不缓存：建索引后无需重启即可生效（sqlite_master 查询本身极快）。"""
    try:
        if not db.q1("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)):
            return False
        rows = db.qall("SELECT name FROM sqlite_master WHERE type='trigger' AND name IN (?,?,?)",
                       (name + '_ai', name + '_ad', name + '_au'))
        return len({r['name'] for r in rows}) == 3
    except Exception:
        return False


def _fts_term(kw):
    """把用户输入转成安全的 FTS 短语；trigram 只支持 >=3 字，短词返回 None 走 LIKE。"""
    t = ''.join(ch for ch in (kw or '') if ch.isalnum() or ch.isspace()).strip()
    return ('"' + t.replace('"', '""') + '"') if len(t) >= 3 else None


# ---------------- 资料库 ----------------
AID_CATEGORIES = ('教辅整书', '讲义')
AID_WHERE = ("dup_of IS NULL AND COALESCE(internal_only,0)=0"
             " AND COALESCE(parse_status,'')<>'notpaper'"
             " AND category IN ('教辅整书','讲义')")

# 深圳专卷：库里没有"地区/卷别"字段，按文件名关键词归集（互斥，先中考后各模）
# 注意：中文"期中考试"也含"中考"二字，必须显式排除，否则中医子的卷子会灌进来
SZ_COMMON = (
    "name LIKE '%深圳%'"
    " AND ext IN ('.pdf','.doc','.docx')"
    " AND COALESCE(category,'') NOT IN ('教辅整书','讲义','课件与音视频')"
    " AND name NOT LIKE '%高中%' AND name NOT LIKE '%高考%'"
    " AND name NOT LIKE '%知识点%' AND name NOT LIKE '%梳理表%'"
)
# 纯答案文件（"xx试卷答案.pdf"）不单独占一张卡，卷内已带答案；"含答案/解析版"保留
SZ_NOT_ONLY_KEY = (
    " AND NOT (name LIKE '%答案%' AND name NOT LIKE '%含答案%' AND name NOT LIKE '%含解析%'"
    " AND name NOT LIKE '%解析版%' AND name NOT LIKE '%原卷版%' AND name NOT LIKE '%精品解析%')"
)
SZ_SETS = [
    # 中考真题：只认真题目录（D:\资料库\01 教学资源\中考真题\历年深圳中考试卷），
    # 由 tools/build_sz_true.py 打成 sz_set='zhongkao'（含同卷副本的主卷），不按名字关键词收，避免各区质检混进来
    ('zhongkao', '深圳中考真题', '历年深圳中考试卷 · 2010–2025',
     "sz_set='zhongkao'"),
    ('yimo', '深圳一模', '初三适应性考试（一模）',
     "(name LIKE '%一模%' OR (name LIKE '%适应性%' AND name NOT LIKE '%第二次%'"
     " AND name NOT LIKE '%第三次%' AND name NOT LIKE '%二模%' AND name NOT LIKE '%三模%'))"
     + SZ_NOT_ONLY_KEY),
    ('ermo', '深圳二模', '初三二模（含第二次适应性）',
     "(name LIKE '%二模%' OR name LIKE '%第二次适应性%')" + SZ_NOT_ONLY_KEY),
    ('sanmo', '深圳三模', '初三三模（含第三次适应性）',
     "(name LIKE '%三模%' OR name LIKE '%第三次适应性%')" + SZ_NOT_ONLY_KEY),
]
SZ_KEYS = dict((k, (t, d, w)) for k, t, d, w in SZ_SETS)
# 这几档的条件本身已经完整（按 sz_set 打标），不再拼 SZ_COMMON 的"深圳"字样与目录排除条件
SZ_SELF_WHERE = ('zhongkao',)

# 学习资料默认排序：深圳本地优先（市卷先于各区卷）→ 近年优先 → 可判分 → 有题 → 新入库
SZ_DISTRICTS = ('福田', '南山', '罗湖', '宝安', '龙岗', '龙华', '光明', '坪山', '盐田', '大鹏')
LIB_ORDER_SZ_FIRST = (
    "CASE WHEN name LIKE '%深圳%' THEN 0 "
    "WHEN " + ' OR '.join("name LIKE '%%%s%%'" % d for d in SZ_DISTRICTS) + " THEN 1 "
    "ELSE 2 END, "
    "CASE WHEN COALESCE(year,'')='' THEN 1 ELSE 0 END, "
    "year DESC, "
    "(answer_count>=3) DESC, (question_count>0) DESC, mtime DESC"
)


def _aids_ctx():
    """教辅整书 / 讲义的筛选与统计（并进学习资料页的一个分区）"""
    stage = request.args.get('stage') or ''
    subject = request.args.get('subject') or ''
    category = request.args.get('category') or ''
    if category not in AID_CATEGORIES:
        category = ''
    kw = (request.args.get('q') or '').strip()
    page = max(1, _int(request.args.get('page'), 1))
    per = 40
    where = [AID_WHERE]
    args = []
    if stage:
        where.append('stage=?')
        args.append(stage)
    if subject:
        where.append('subject=?')
        args.append(subject)
    if category:
        where.append('category=?')
        args.append(category)
    if kw:
        where.append('(name LIKE ? OR unit LIKE ?)')
        args += ['%' + kw + '%', '%' + kw + '%']
    w = ' AND '.join(where)
    total = db.q1('SELECT COUNT(*) c FROM resources WHERE ' + w, tuple(args))['c']
    rows = db.qall('SELECT * FROM resources WHERE ' + w +
                   ' ORDER BY stage, subject, category, name LIMIT ? OFFSET ?',
                   tuple(args + [per, (page - 1) * per]))
    pages = max(1, int(math.ceil(total / float(per))))
    stat = db.qall("""SELECT stage, category, COUNT(*) n, SUM(question_count) q, SUM(answer_count) a
                      FROM resources WHERE """ + AID_WHERE + """
                      GROUP BY stage, category ORDER BY stage, category""")
    subj_stat = db.qall("""SELECT subject, category, COUNT(*) n FROM resources
                           WHERE """ + AID_WHERE + """
                           GROUP BY subject, category ORDER BY n DESC""")
    tot = db.q1("""SELECT COUNT(*) n, SUM(question_count) q FROM resources WHERE """ + AID_WHERE)
    return dict(rows=rows, total=total, page=page, pages=pages, stage=stage, subject=subject,
                category=category, kw=kw, stat=stat, subj_stat=subj_stat, tot=tot,
                subjects=config.SUBJECTS, stages=config.STAGES, aid_categories=AID_CATEGORIES)


@app.route('/library')
@login_required
def library():
    u = current_user()
    aid_total = db.q1('SELECT COUNT(*) c FROM resources WHERE ' + AID_WHERE)['c']
    if (request.args.get('tab') or '') == 'aids':
        # 教辅·讲义已经并进学习资料，tab=aids 就是原来的 /aids 页面
        return render_template('aids.html', u=u, tab='aids', aid_total=aid_total, **_aids_ctx())
    stage = request.args.get('stage') or ''
    grade = request.args.get('grade') or (u['grade'] if u['role'] == 'student' else '')
    kw = (request.args.get('q') or '').strip()
    # 关键词检索走全库：老师账号带 subjects 时默认学科会把别科卷子挡掉
    # （搜「文言文」却只搜数学，看起来像"库里没有"）
    subject = request.args.get('subject') or ''
    if not subject and not kw:
        subject = ((u['subjects'] or '').split(',')[0] if u['subjects'] else '')
    category = request.args.get('category') or ''
    page = max(1, _int(request.args.get('page'), 1))
    per = 24
    where = ['dup_of IS NULL', "COALESCE(parse_status,'')<>'notpaper'"]
    args = []
    # 版权内部卷：默认不展示；教师加 ?internal=1 才看（教研用，不外发）
    show_internal = (request.args.get('internal') or '') == '1' and u['role'] != 'student'
    if not show_internal:
        where.append('COALESCE(internal_only,0)=0')
    # 答案单独文件卷（is_answer_key=1）：默认不当试卷列出来，学生一律看不到；
    # 老师加 ?anskey=1 才看，用于对照答案（D262）
    show_anskey = (request.args.get('anskey') or '') == '1' and u['role'] != 'student'
    if not show_anskey:
        where.append('COALESCE(is_answer_key,0)=0')
    if stage:
        where.append('stage=?')
        args.append(stage)
    if grade:
        where.append('grade=?')
        args.append(grade)
    if subject:
        where.append('subject=?')
        args.append(subject)
    if category:
        where.append('category=?')
        args.append(category)
    if kw:
        term = _fts_term(kw) if _fts_ready('resources_fts') else None
        if term:
            # 索引命中用 rowid 子查询，仍可叠加学段/学科/类型等条件与排序
            where.append('id IN (SELECT rowid FROM resources_fts WHERE resources_fts MATCH ?)')
            args.append(term)
        else:
            where.append('(name LIKE ? OR unit LIKE ?)')
            args += ['%' + kw + '%', '%' + kw + '%']
    # 深圳专卷（中考真题 / 一模=适应性 / 二模 / 三模）
    sz = request.args.get('sz') or ''
    if sz not in SZ_KEYS:
        sz = ''
    if not category and sz not in SZ_SELF_WHERE:
        where.append("COALESCE(category,'') NOT IN ('教辅整书','讲义','课件与音视频')")
    if sz:
        where.append(('' if sz in SZ_SELF_WHERE else SZ_COMMON + ' AND ') + SZ_KEYS[sz][2])
    sql = 'SELECT * FROM resources WHERE ' + ' AND '.join(where)
    total = db.q1(sql.replace('SELECT *', 'SELECT COUNT(*) c'), tuple(args))['c']
    # 所有筛选组合（学段/年级/学科/类型/关键词/深圳专卷）统一排序：深圳优先 → 近年优先
    order = LIB_ORDER_SZ_FIRST
    if show_internal:
        order = 'COALESCE(internal_only,0) DESC, ' + order
    rows = db.qall(sql + ' ORDER BY ' + order + ' LIMIT ? OFFSET ?',
                   tuple(args + [per, (page - 1) * per]))
    pages = max(1, int(math.ceil(total / float(per))))
    # 四个入口的卷数（跟随已选的学段/学科，便于对照）
    sz_counts = {}
    for k, _t, _d, w in SZ_SETS:
        b = (['dup_of IS NULL', w] if k in SZ_SELF_WHERE
             else ['dup_of IS NULL', SZ_COMMON, w])
        if not show_internal:
            b.append('COALESCE(internal_only,0)=0')
        a = []
        if stage:
            b.append('stage=?'); a.append(stage)
        if grade:
            b.append('grade=?'); a.append(grade)
        if subject:
            b.append('subject=?'); a.append(subject)
        sz_counts[k] = db.q1('SELECT COUNT(*) c FROM resources WHERE ' + ' AND '.join(b), tuple(a))['c']
    return render_template('library.html', u=u, rows=rows, total=total, page=page, pages=pages,
                           stage=stage, grade=grade, subject=subject, category=category, kw=kw,
                           show_internal=show_internal,
                           sz=sz, sz_sets=SZ_SETS, sz_counts=sz_counts,
                           sz_cur_name=(SZ_KEYS[sz][0] if sz else ''),
                           grades=config.GRADES, subjects=config.SUBJECTS, categories=config.CATEGORIES,
                           stages=config.STAGES, tab='paper', aid_total=aid_total)


@app.route('/aids')
@login_required
def aids():
    """旧地址保留：教辅·讲义已合并到学习资料，跳到 /library?tab=aids"""
    args = {k: v for k, v in request.args.items() if k in ('stage', 'subject', 'category', 'q', 'page')}
    args['tab'] = 'aids'
    return redirect(url_for('library', **args))


@app.route('/aids.csv')
@login_required
def aids_csv():
    rows = db.qall("""SELECT id, stage, grade, subject, category, name, question_count, answer_count,
                             parse_status, path FROM resources
                      WHERE dup_of IS NULL AND category IN ('教辅整书','讲义')
                      ORDER BY stage, subject, category, name""")
    buf = io.StringIO()
    wr = csv.writer(buf)
    wr.writerow(['资源ID', '学段', '年级', '学科', '类型', '文件名', '题数', '答案数', '解析状态', '路径'])
    for r in rows:
        wr.writerow([r['id'], r['stage'], r['grade'], r['subject'], r['category'], r['name'],
                     r['question_count'], r['answer_count'], r['parse_status'], r['path']])
    data = '\ufeff' + buf.getvalue()
    return Response(data, mimetype='text/csv; charset=utf-8',
                    headers={'Content-Disposition': 'attachment; filename=aids.csv'})


@app.route('/paper/<int:rid>')
@login_required
def paper(rid):
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r:
        abort(404)
    if r['internal_only'] and current_user()['role'] == 'student':
        flash('这份卷子暂不对外提供，换一份同类型的试试。')
        return redirect(url_for('library'))
    qs = db.qall("SELECT * FROM questions WHERE resource_id=? ORDER BY seq", (rid,))
    for q in qs:
        q['options_list'] = json_loads(q.get('options') or '[]', [])
    live = [q for q in qs if _q_display_ok(q, r['subject'])]
    preview = live[:10]
    n_cond = sum(1 for q in qs if q.get('cond_bad'))
    return render_template('paper.html', u=current_user(), r=r, qs=qs, live=live, preview=preview, n_cond=n_cond)


def _stem_limit(qtype, subject=''):
    """题干长度上限：按题型给不同额度，避免把材料长的真题误杀

    - 解答/证明/压轴：2500 字（题干本身长）
    - 填空：800 字（常带实验装置、表格、多小问）
    - 判断/多选：600 字
    - 选择：数学 320 字（超长基本是选项/解析并进题干），其它学科材料题本来就长 → 800
    """
    qt = qtype or ''
    if qt in ('solve', 'proof', '解答', '计算'):
        return 2500
    if qt == 'fill':
        return 800
    if qt in ('judge', 'multi'):
        return 600
    return 320 if subject == '数学' else 800


def _q_display_ok(q, subject=''):
    """查题/组卷时是否值得展示：排除残题、讲义长段、如图无图的题"""
    s = (q['stem'] or '').strip()
    if not s or s.startswith('（题干缺失'):
        return False
    lim = _stem_limit(q['qtype'], subject or q.get('subject') or '')
    if len(s) > lim:
        return False
    if '如图' in s and '【IMG:' not in s:
        imgs = (q.get('images') or '').strip()
        if imgs in ('', '[]'):
            return False
    if q.get('opts_bad'):
        return False
    if q.get('cond_bad'):
        return False
    return True


def _hl_stem(stem, kw, width=260):
    """搜题结果里的题干片段：截到关键词附近并高亮。先转义再插 <mark>，题干里的尖括号不会被当 HTML。"""
    s = re.sub(r'\s+', ' ', stem or '')
    s = re.sub(r'【IMG:[^】]*】', '［图］', s)
    i = s.lower().find((kw or '').lower())
    if i < 0:
        i = 0
    a = max(0, i - width // 4)
    seg = s[a:a + width]
    esc = str(escape(seg))
    ekw = str(escape(kw))
    if ekw:
        esc = re.sub(re.escape(ekw), '<mark>%s</mark>' % ekw, esc, flags=re.I)
    return Markup(('…' if a > 0 else '') + esc + ('…' if a + width < len(s) else ''))


@app.route('/search')
@teacher_required
def q_search():
    """题库搜题：按题干关键词找题。老师专用——学员搜题等于开卷。
    装了 tools/build_search_index.py 的 FTS 索引后，>=3 字关键词走索引；
    未装索引或短词自动降级 LIKE，功能不变。"""
    u = current_user()
    kw = (request.args.get('kw') or '').strip()
    subject = (request.args.get('subject') or '').strip()
    grade = (request.args.get('grade') or '').strip()
    kind = (request.args.get('kind') or '').strip()
    sub = (request.args.get('sub') or '').strip()
    page = max(1, _int(request.args.get('page'), 1))
    per = 20
    hits, total, pages, took, err = [], 0, 1, 0.0, ''
    if kw and len(kw) < 2:
        err = '至少输入两个字，比如「摩擦力」「欧姆定律」。'
    elif kw:
        kw = kw[:30]
        term = _fts_term(kw) if _fts_ready('questions_fts') else None
        if term:
            where, args = ["q.id IN (SELECT rowid FROM questions_fts WHERE questions_fts MATCH ?)"], [term]
        else:
            like = '%' + kw.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_') + '%'
            where, args = ["q.stem LIKE ? ESCAPE '\\'"], [like]
        if subject:
            where.append('r.subject=?')
            args.append(subject)
        if grade:
            gcond, gargs = grade_cond(grade)
            if gcond:
                where.append(gcond)
                args += gargs
        if kind in KIND_WHERE:
            where.append(KIND_WHERE[kind])
        if sub in ('作图', '实验', '计算', '科普', '科普阅读', '实验探究', '工艺流程', '综合计算'):
            where.append('q.sub=?')
            args.append(sub)
        base = (' FROM questions q JOIN resources r ON r.id=q.resource_id WHERE '
                + ' AND '.join(where))
        t0 = time.time()
        total = db.q1('SELECT COUNT(*) c' + base, tuple(args))['c']
        pages = max(1, (total + per - 1) // per)
        page = min(page, pages)
        rows = db.qall('SELECT q.id, q.seq, q.qtype, q.score, q.stem, q.sub, q.has_answer, r.id AS rid, r.name, '
                       'r.subject, r.grade, r.stage' + base
                       + ' ORDER BY q.id DESC LIMIT ? OFFSET ?',
                       tuple(args + [per, (page - 1) * per]))
        took = time.time() - t0
        for x in rows:
            d = dict(x)
            d['snippet'] = _hl_stem(d['stem'], kw)
            d['kind_label'] = dict(PAPER_KINDS).get(qkind(d), '解答题')
            if d.get('sub'):
                d['kind_label'] += '·' + d['sub']
            hits.append(d)
    return render_template('search.html', u=u, kw=kw, subject=subject, grade=grade, kind=kind,
                           sub=sub, hits=hits, total=total, page=page, pages=pages, took=took, err=err,
                           subjects=config.SUBJECTS, grades=config.GRADES)


@app.route('/q')
@app.route('/q/<int:qid>')
@login_required
def q_view(qid=None):
    """按题库序号单看一道题：报错、核对时直接报这个号"""
    u = current_user()
    if qid is None:
        raw = (request.args.get('id') or '').strip().lstrip('#')
        try:
            qid = int(raw)
        except ValueError:
            flash('题库序号要是数字，比如 1188918')
            _back = url_for('teacher') if u['role'] == 'teacher' else url_for('study')
            return redirect(_back)
    q = db.q1('SELECT * FROM questions WHERE id=?', (qid,))
    if not q:
        flash('没有这个序号的题：%s' % qid)
        _back = url_for('teacher') if u['role'] == 'teacher' else url_for('study')
        return redirect(_back)
    r = db.q1('SELECT * FROM resources WHERE id=?', (q['resource_id'],))
    opts = json_loads(q.get('options') or '[]', [])
    q['tag_list'] = json_loads(q.get('points') or '[]', [])
    mark_short_stems([q])
    # 质检台账（D246/D247）：一道题可能同时有几个毛病，页面统一从 quality_flags 读，
    # 不再依赖 pickable / txt_bad / cond_bad / cond_reason 那四个散字段。
    try:
        q['qf_list'] = [dict(x) for x in db.qall(
            "SELECT flag, sev, detail, source FROM quality_flags WHERE qid=? AND active=1 ORDER BY sev", (qid,))]
    except Exception:
        q['qf_list'] = []
    # 考试进行中不给看答案：学员手里有题号就能查，等于开卷
    hide_ans = False
    if u and u['role'] == 'student':
        for e in db.qall("SELECT question_ids FROM exams WHERE user_id=? AND status='ongoing'", (u['id'],)):
            try:
                if qid in (json_loads(e['question_ids'], []) or []):
                    hide_ans = True
                    break
            except Exception:
                pass
    # 同一道题在题库里的其它副本（题干一致），方便一次改全
    sibs = db.qall("""SELECT id, resource_id, seq FROM questions
                      WHERE id<>? AND stem=? ORDER BY id LIMIT 20""", (qid, q['stem'] or ''))
    return render_template('q_view.html', u=u, q=q, r=r, opts=opts, sibs=sibs, hide_ans=hide_ans)


# ---------------- 报错入口 / 报错目录（D22） ----------------
REPORT_KINDS = {
    'stem': '题干有错（缺字/公式乱/排版碎）',
    'ans': '答案有错（答非所问/答案不全）',
    'ana': '解析有错（讲错题/解析串题）',
    'img': '图片有错（配错图/图里带答案/图缺失）',
    'opt': '选项有错（缺项/重复/错位）',
    'dup': '重复题（和别的题一模一样）',
    'other': '其他',
}


def _ensure_report_table():
    db.execute("""CREATE TABLE IF NOT EXISTS q_report(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        qid INTEGER, rid INTEGER, kind TEXT, note TEXT,
        reporter TEXT, created_at TEXT, status TEXT DEFAULT 'new')""")
    db.execute('CREATE INDEX IF NOT EXISTS ix_qr_qid ON q_report(qid)')


@app.route('/api/qreport', methods=['POST'])
@login_required
def api_qreport():
    """一键报错：前端 fetch 提交，写 q_report 一处，报错目录自动收"""
    u = current_user()
    try:
        qid = int(request.form.get('qid') or 0)
    except Exception:
        qid = 0
    if not qid:
        return {'ok': False, 'msg': '缺题号'}, 400
    q = db.q1('SELECT id, resource_id FROM questions WHERE id=?', (qid,))
    if not q:
        return {'ok': False, 'msg': '题库里没这道题'}, 404
    kind = (request.form.get('kind') or 'other').strip()[:10]
    if kind not in REPORT_KINDS:
        kind = 'other'
    note = (request.form.get('note') or '').strip()[:300]
    _ensure_report_table()
    db.execute('INSERT INTO q_report(qid,rid,kind,note,reporter,created_at) VALUES(?,?,?,?,?,?)',
               (qid, q['resource_id'], kind, note, (u['name'] if u else '') or '',
                time.strftime('%Y-%m-%d %H:%M:%S')))
    _RQ['ids'].add(qid)          # 报过的题立刻也有「待复核」标，别人看到能一起核
    return {'ok': True, 'msg': '已记入报错目录（#%d）' % qid}

QC_NAMES = {
    'stem_next_q': '题干吞题', 'empty_stem': '题干空/残', 'relic_stem': '解析残片',
    'ans_is_stem': '答案即题干', 'fffd': '字体塌陷', 'mix_opt': '选项混入题干',
    'opt_bad': '选项缺失', 'img_missing': '缺图', 'orig_unverified': '与原卷对不上',
    'stem_tail_open': '题干悬空', 'footer': '页脚水印', 'stem_long': '题干超长',
    'ans_empty_bracket': '答案空括号', 'analysis_mixed': '解析混入', 'noanswer_ingest': '无答案未入库',
    'parse_failed': '解析失败', 'ans_paper': '答案文件卷',
    'issue_r01': '上标/分数碎片', 'issue_r02': '答案混入解析',
    'issue_r04': '解析句级重复', 'issue_r05': '题干混入答题卡说明',
    'issue_r07': '选择题丢选项',
    'issue_r09_stem_onlyopt': '题干只剩选项',
    'formula_lost': '根号丢失（已出池）', 'formula_lost_hint': '疑似符号丢失（仅提示）',
    'formula_img_pile': '公式碎片图堆（网页不可读）', 'shared_fig': '题组共用图（非错配）',
    'fig_orphan': '图在库里但题干没标记（需补标记）',
    # —— 以下为 2026-12-14 全库复算后补齐：之前页面只能显示英文 flag ——
    'answer_nulled': '答案已清空（待补）', 'answer_missing': '答案缺失',
    'answer_trimmed': '答案被截断', 'answer_filled_d264': '答案已回填（D264）',
    'answer_rejected_d264': '答案回填被否（D264）', 'ans_unconfirmed': '答案未确认',
    'ans_refilled': '答案已重新回填', 'answer_key_volume': '答案文件卷',
    'issue_r15_multians': '答案多行多答（R15）', 'issue_r15_ans': '答案串题（R15）',
    'issue_r06_block': '配图疑似印答案（R06·出池）', 'issue_r06_suspect': '配图疑似印答案（R06·仅提示）',
    'issue_r07_block': '选择题丢选项（R07·出池）', 'issue_r12_dup': '库内重复（R12）',
    'dup_in_bank': '库内重复题', 'same_src': '同源重复',
    'issue_r01_frag': '上标/分数碎片（已出池）',
    'missing_script': '公式脚本缺失', 'txt_bad': '文本层损坏',
    'stem_tail_title': '题干尾行栏目名', 'd264_reparse': 'D264 重解析',
    'align_bad_53644': '题号对齐异常（53644）',
}


POOL_RULES = [
    ('说图却没图', '题干出现「如图 / 图中 / 图示」，但题干里找不到 【IMG:】 → 出池'),
    ('答案只是占位', '答案字段只有「略 / 见解析」这类词，实际无法判分 → 出池'),
    ('题型不在四类', '题型必须是选择 / 填空 / 判断 / 解答；multi 有 4 条干净选项且答案是字母的转成选择题保留'),
    ('题干整段是解析', '题干以解析标记开头、题号前内容不足 8 字 → 出池'),
    ('选项结构残缺', '选项少于 3 条 / 含空项 / 不是合法数组 → 出池'),
    ('三选项非 A–C', '只有 3 条选项而答案不在 A–C（等于丢了 D 项）→ 出池'),
    ('标记与池冲突', 'txt_bad=1 却还在池 → 一律出池（硬闸）'),
    ('人工出池名单', 'manual_block 里的题不再进池，把历史人工判断规则化保留'),
]


def _batch_reports(limit=12):
    """最近的质量处置批次台账：扫 data/export 下的 D4xx 报告，标题取文件首行。
    只读文件名与首行，不碰库，页面刷新即最新。"""
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'export')
    items = []
    try:
        names = os.listdir(d)
    except Exception:
        return []
    for fn in names:
        if not fn.endswith('.md'):
            continue
        parts = fn[:-3].split('_')
        batch = parts[0]
        if not re.match(r'D4\d\d', batch):
            continue
        title = ''
        try:
            with open(os.path.join(d, fn), encoding='utf-8') as fh:
                title = (fh.readline() or '').strip().lstrip('#').strip()
        except Exception:
            title = parts[1] if len(parts) > 1 else fn
        date = ''
        for p in parts[1:]:
            m = re.match(r'(2026)(\d{2})(\d{2})$', p)
            if m:
                date = '%s-%s-%s' % m.groups()
            m2 = re.match(r'(2026)-(\d{2})-(\d{2})$', p)
            if m2:
                date = p
        items.append({'batch': batch, 'title': title[:46], 'date': date, 'file': fn})
    items.sort(key=lambda x: (x['date'], x['batch']), reverse=True)
    return items[:limit]


@app.route('/qc')
@teacher_required
def qc_dashboard():
    """质检总览：105 万题按「毛病种类」分布，以及每个毛病的最近发现时间和样例题。"""
    _ensure_report_table()
    tot = db.q1('SELECT COUNT(*) AS n, SUM(CASE WHEN pickable=1 THEN 1 ELSE 0 END) AS p FROM questions') or {}
    try:
        rows = db.qall("""SELECT f.flag, MAX(f.sev) sev, COUNT(*) n,
                          SUM(CASE WHEN q.pickable=1 THEN 1 ELSE 0 END) inpool,
                          MIN(f.detected_at) first_at, MAX(f.detected_at) last_at,
                          MIN(f.qid) sample_qid
                          FROM quality_flags f JOIN questions q ON q.id=f.qid
                          WHERE f.active=1 GROUP BY f.flag ORDER BY n DESC""")
    except Exception as e:
        rows = []
        flash('质检台账读不到（quality_flags 表还没建？）：%s' % e)
    try:
        trend = db.qall("""SELECT substr(detected_at,1,10) d, COUNT(*) n FROM quality_flags
                           WHERE active=1 GROUP BY d ORDER BY d DESC LIMIT 14""")
    except Exception:
        trend = []
    try:
        by_subj = db.qall("""SELECT r.subject s, COUNT(*) n FROM quality_flags f
                             JOIN questions q ON q.id=f.qid JOIN resources r ON r.id=q.resource_id
                             WHERE f.active=1 AND f.sev=1 GROUP BY s ORDER BY n DESC LIMIT 8""")
    except Exception:
        by_subj = []
    for r in rows:
        r['cn'] = QC_NAMES.get(r['flag'], r['flag'])
    # 质量指标卡：把入库前后的体检、裁决、黄金集、质量分聚到一处，便于日常盯
    qm = {}
    try:
        qm['pool'] = (db.q1('SELECT COUNT(*) n FROM questions WHERE has_answer=1 AND pickable=1') or {'n': 0})['n']
        cov = db.q1("""SELECT
            SUM(CASE WHEN TRIM(COALESCE(analysis,''))='' THEN 1 ELSE 0 END) no_anl,
            SUM(CASE WHEN COALESCE(points,'') IN ('','[]') THEN 1 ELSE 0 END) no_kp
            FROM questions WHERE has_answer=1 AND pickable=1""") or {}
        qm['no_anl'], qm['no_kp'] = cov.get('no_anl') or 0, cov.get('no_kp') or 0
        qm['conflicts'] = (db.q1("""SELECT COUNT(DISTINCT f.fp) n FROM quality_flags fl
                                    JOIN question_fp f ON f.qid=fl.qid
                                    WHERE fl.flag='ans_conflict' AND fl.active=1""") or {'n': 0})['n']
        qm['golden'] = (db.q1('SELECT COUNT(*) n FROM golden_truth') or {'n': 0})['n']
        qm['dvol'] = (db.q1("SELECT COUNT(*) n FROM volume_health WHERE grade='D'") or {'n': 0})['n']
        qm['zero_vol'] = (db.q1('SELECT COUNT(*) n FROM volume_health WHERE n_pool=0') or {'n': 0})['n']
        s = db.q1("""SELECT AVG(score) a,
                            SUM(CASE WHEN score>=90 THEN 1 ELSE 0 END) na,
                            SUM(CASE WHEN score<60 THEN 1 ELSE 0 END) nd
                     FROM question_quality""") or {}
        qm['avg'], qm['na'], qm['nd'] = round(s.get('a') or 0, 1), s.get('na') or 0, s.get('nd') or 0
    except Exception:
        pass
    try:
        pk = db.q1("""SELECT SUM(CASE WHEN COALESCE(has_answer,0)=0 THEN 1 ELSE 0 END) noans,
                             SUM(CASE WHEN COALESCE(txt_bad,0)=1 THEN 1 ELSE 0 END) bad
                      FROM questions WHERE pickable=1""") or {}
        mb = db.q1('SELECT COUNT(*) c FROM manual_block')['c']
    except Exception:
        pk, mb = {}, 0
    try:
        reports = db.qall("""SELECT qr.*, q.seq, q.stem, r.name rname FROM q_report qr
                             JOIN questions q ON q.id=qr.qid
                             LEFT JOIN resources r ON r.id=qr.rid
                             ORDER BY qr.id DESC LIMIT 40""")
        nrep = db.q1('SELECT COUNT(*) n FROM q_report') or {'n': 0}
        nrep_new = (db.q1("SELECT COUNT(*) n FROM q_report WHERE COALESCE(status,'new')='new'")
                    or {'n': 0})['n']
    except Exception:
        reports, nrep, nrep_new = [], {'n': 0}, 0
    try:
        codes = db.qall('SELECT code,name,last_count,flag FROM issue_registry ORDER BY code')
        fpool = {r['flag']: r['n'] for r in db.qall(
            "SELECT f.flag, COUNT(*) n FROM quality_flags f JOIN questions q ON q.id=f.qid "
            "WHERE f.active=1 AND q.pickable=1 GROUP BY f.flag")}
        for c in codes:
            c['inpool'] = fpool.get(c.get('flag') or '', 0) or 0
        # 有货的排前面，已结案的沉底
        codes.sort(key=lambda c: (0 if (c['inpool'] or (c.get('last_count') or 0)) else 1, c['code']))
    except Exception:
        codes = []
    return render_template('qc.html', u=current_user(), rows=rows, trend=trend,
                           by_subj=by_subj, tot=tot, navon='qc', codes=codes,
                           reports=reports, nrep=nrep['n'], nrep_new=nrep_new, rk=REPORT_KINDS,
                           noans_on=noans_gate(), qscore_on=qscore_gate(),
                           rules=POOL_RULES, batches=_batch_reports(), qm=qm,
                           pool_noans=(pk.get('noans') or 0), pool_bad=(pk.get('bad') or 0),
                           manual_block=mb)


@app.route('/qc/flag/<flag>')
@teacher_required
def qc_flag_list(flag):
    """按单个质检标记看这批题（带原卷裁块）。只读不改——标记的处置动作各自单独跑脚本。"""
    try:
        start = max(0, int(request.args.get('start') or 0))
    except Exception:
        start = 0
    per = 30
    tot = db.q1('SELECT COUNT(*) n FROM quality_flags WHERE flag=? AND active=1', (flag,)) or {'n': 0}
    n_pool = (db.q1("""SELECT COUNT(*) n FROM quality_flags f JOIN questions q ON q.id=f.qid
                        WHERE f.flag=? AND f.active=1 AND q.pickable=1""", (flag,)) or {'n': 0})['n']
    rows = db.qall("""SELECT f.qid,f.rid,f.sev,f.detail,f.source,f.detected_at,
                             q.seq,q.stem,q.options,q.pickable,r.name rname,r.subject,r.grade
                      FROM quality_flags f JOIN questions q ON q.id=f.qid
                      LEFT JOIN resources r ON r.id=f.rid
                      WHERE f.flag=? AND f.active=1
                      ORDER BY (CASE WHEN q.pickable=1 THEN 0 ELSE 1 END), f.qid
                      LIMIT ? OFFSET ?""", (flag, per, start))
    for r in rows:
        s = re.sub('【IMG:[^】]*】', '[图]', r['stem'] or '')
        s = re.sub('\\s+', ' ', s).strip()
        r['brief'] = s[:110] + ('…' if len(s) > 110 else '')
    return render_template('qc_flags.html', u=current_user(), navon='qc', flag=flag,
                           cn=QC_NAMES.get(flag, flag), rows=rows, tot=tot['n'], n_pool=n_pool,
                           start=start, per=per, has_more=(start + per) < (tot['n'] or 0))


@app.route('/qc/volumes')
@teacher_required
def qc_volumes():
    """卷级体检看板：A/B/C/D 分级、0 在池卷原因归类，供源头治理排优先级。"""
    grade = (request.args.get('grade') or '').strip()
    reason = (request.args.get('reason') or '').strip()
    try:
        start = max(0, int(request.args.get('start') or 0))
    except Exception:
        start = 0
    per = 30
    try:
        dist = db.qall('SELECT grade, COUNT(*) c, SUM(n_pool) pool FROM volume_health GROUP BY grade ORDER BY grade')
        reasons = db.qall("""SELECT reason, COUNT(*) c FROM volume_health
                             WHERE n_pool=0 AND reason<>'' GROUP BY reason ORDER BY c DESC""")
        where, args = ['1=1'], []
        if grade:
            where.append('v.grade=?'); args.append(grade)
        if reason:
            where.append('v.reason=?'); args.append(reason)
        tot = (db.q1('SELECT COUNT(*) n FROM volume_health v WHERE ' + ' AND '.join(where), tuple(args))
               or {'n': 0})['n']
        rows = db.qall("""SELECT v.*, r.name rname, r.subject, r.parse_status
                          FROM volume_health v LEFT JOIN resources r ON r.id=v.rid
                          WHERE %s ORDER BY v.score ASC, v.rid LIMIT ? OFFSET ?"""
                       % ' AND '.join(where), tuple(args) + (per, start))
        zero = (db.q1('SELECT COUNT(*) n FROM volume_health WHERE n_pool=0') or {'n': 0})['n']
    except Exception as e:
        flash('卷级体检表还没初始化，先跑 tools\\volume_health.py --init：%s' % e)
        dist, reasons, rows, tot, zero = [], [], [], 0, 0
    return render_template('qc_volumes.html', u=current_user(), navon='qc',
                           dist=dist, reasons=reasons, rows=rows, tot=tot, zero=zero,
                           grade=grade, reason=reason, start=start, per=per,
                           has_more=(start + per) < tot)


@app.route('/qc/coverage')
@teacher_required
def qc_coverage():
    """学科/学段覆盖度指标（P2-3）：展示 tools/coverage_metrics.py 生成的报告。"""
    p = os.path.join(app.root_path, 'data', '覆盖度指标.html')
    if not os.path.exists(p):
        flash('覆盖度报告还没生成，先跑 tools\\coverage_metrics.py --apply')
        return redirect(url_for('qc_dashboard'))
    return send_file(p, mimetype='text/html; charset=utf-8')


@app.route('/qc/scans')
@teacher_required
def qc_scans():
    """扫描件入口体检清单（P2-2）：文本层 PDF 与需 VLM 的扫描件分流结果。"""
    p = os.path.join(app.root_path, 'data', '扫描件清单.html')
    if not os.path.exists(p):
        flash('扫描件清单还没生成，先跑 tools\\scan_ingest.py scan-all --enqueue')
        return redirect(url_for('qc_dashboard'))
    return send_file(p, mimetype='text/html; charset=utf-8')


@app.route('/qc/formula-map')
@teacher_required
def qc_formula_map():
    """公式图 → LaTeX 候选核验页（P2-1）：已自动核验与待核候选。"""
    p = os.path.join(app.root_path, 'data', 'formula_candidates_review.html')
    if not os.path.exists(p):
        flash('公式候选页还没生成，先跑 tools\\formula_map_build.py build')
        return redirect(url_for('qc_dashboard'))
    return send_file(p, mimetype='text/html; charset=utf-8')


@app.route('/qc/report/act', methods=['POST'])
@teacher_required
def qc_report_act():
    """一键报错闭环：new → done（已处理）/ dismiss（忽略），别让报错永远躺着。"""
    rid = int(request.form.get('id') or 0)
    act = request.form.get('act') or 'done'
    if act not in ('done', 'dismiss', 'new'):
        abort(400)
    db.execute('UPDATE q_report SET status=? WHERE id=?', (act, rid))
    uid = (current_user() or {}).get('id')
    try:
        row = db.q1('SELECT qid,rid FROM q_report WHERE id=?', (rid,))
        if row:
            db.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                          VALUES(?,?,?,?,?,?,?)""",
                       (row['qid'], row['rid'], 'REPORT', 'report_' + act,
                        '一键报错 #%d 置为 %s' % (rid, act), uid,
                        time.strftime('%Y-%m-%d %H:%M:%S')))
    except Exception:
        pass
    flash('报错 #%d 已标记为 %s' % (rid, '已处理' if act == 'done' else ('忽略' if act == 'dismiss' else '待处理')))
    return redirect(url_for('qc_dashboard'))


@app.route('/qc/conflicts')
@teacher_required
def qc_conflicts():
    """答案冲突裁决台：同指纹跨卷题答案不一致，按组人工拍板正确答案。"""
    try:
        start = max(0, int(request.args.get('start') or 0))
    except Exception:
        start = 0
    per = 15
    fps = db.qall("""SELECT f.fp, COUNT(*) n FROM quality_flags fl
                     JOIN question_fp f ON f.qid=fl.qid
                     WHERE fl.flag='ans_conflict' AND fl.active=1
                     GROUP BY f.fp ORDER BY n DESC, f.fp LIMIT ? OFFSET ?""", (per, start))
    tot = (db.q1("""SELECT COUNT(DISTINCT f.fp) n FROM quality_flags fl
                    JOIN question_fp f ON f.qid=fl.qid
                    WHERE fl.flag='ans_conflict' AND fl.active=1""") or {'n': 0})['n']
    groups = []
    for g in fps:
        rows = db.qall("""SELECT q.id,q.resource_id,q.seq,q.stem,q.answer,q.analysis,
                                 q.pickable,q.has_answer,r.name rname, r.subject
                          FROM question_fp f JOIN questions q ON q.id=f.qid
                          LEFT JOIN resources r ON r.id=q.resource_id
                          WHERE f.fp=? ORDER BY q.id LIMIT 30""", (g['fp'],))
        votes = {}
        for x in rows:
            a = (x['answer'] or '').strip()
            votes[a] = votes.get(a, 0) + 1
        for x in rows:
            s = re.sub('【IMG:[^】]*】', '[图]', x['stem'] or '')
            x['brief'] = re.sub(r'\s+', ' ', s).strip()[:100]
        groups.append({'fp': g['fp'], 'rows': rows, 'votes': votes,
                       'n': len(rows), 'flagged': g['n']})
    return render_template('qc_conflicts.html', u=current_user(), navon='qc',
                           groups=groups, start=start, per=per, tot=tot,
                           has_more=(start + per) < tot)


@app.route('/qc/conflicts/act', methods=['POST'])
@teacher_required
def qc_conflicts_act():
    """裁决动作：adopt=统一采纳某个答案；dismiss=保留差异只清标记。"""
    _ensure_review_tables()
    fp = (request.form.get('fp') or '').strip()
    act = request.form.get('act') or 'dismiss'
    answer = (request.form.get('answer') or '').strip()
    if not fp:
        abort(400)
    rows = db.qall("""SELECT q.id,q.resource_id,q.answer,q.stem,q.analysis
                      FROM question_fp f JOIN questions q ON q.id=f.qid WHERE f.fp=?""", (fp,))
    if not rows:
        flash('这个指纹组已经没有题了')
        return redirect(url_for('qc_conflicts'))
    qids = [r['id'] for r in rows]
    uid = (current_user() or {}).get('id')
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    ph = ','.join('?' * len(qids))
    if act == 'adopt' and answer:
        changed = [r for r in rows if (r['answer'] or '').strip() != answer]
        for r in changed:
            db.execute("""INSERT INTO _review_bak(qid,rid,code,old_fields,new_fields,note,uid,at)
                          VALUES(?,?,?,?,?,?,?,?)""",
                       (r['id'], r['resource_id'], 'Q34',
                        json.dumps({'answer': r['answer']}, ensure_ascii=False),
                        json.dumps({'answer': answer}, ensure_ascii=False),
                        '答案冲突裁决：采纳 %s' % fp[:12], uid, now))
        if changed:
            chids = [r['id'] for r in changed]
            db.execute('UPDATE questions SET answer=? WHERE id IN (%s)' % ','.join('?' * len(chids)),
                       tuple([answer] + chids))
        ref = rows[0]
        db.execute("""INSERT OR REPLACE INTO golden_truth(qid,rid,engine,stem,answer,analysis,note,taken_at)
                      VALUES(?,?,?,?,?,?,?,?)""",
                   (ref['id'], ref['resource_id'], 'conflict_audit', ref['stem'],
                    answer, ref['analysis'], '人工裁决同题答案，指纹 %s' % fp, now))
        msg = '已统一采纳答案（改 %d 题），并记入黄金集' % len(changed)
    else:
        msg = '已保留差异、清除这组的冲突标记（未改任何答案）'
    db.execute("""UPDATE quality_flags SET active=0 WHERE flag='ans_conflict' AND qid IN (%s)""" % ph,
               tuple(qids))
    db.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                  VALUES(?,?,?,?,?,?,?)""",
               (rows[0]['id'], rows[0]['resource_id'], 'Q34',
                'conflict_adopt' if act == 'adopt' else 'conflict_dismiss',
                json.dumps({'fp': fp, 'n': len(rows), 'answer': answer[:60]}, ensure_ascii=False),
                uid, now))
    flash('#%s %s' % (fp[:12], msg))
    return redirect(url_for('qc_conflicts', start=request.form.get('start') or 0))


@app.route('/qc/setting/noans_gate', methods=['POST'])
@teacher_required
def qc_noans_gate():
    """组卷闸门：无答案题是否允许进批改卷（默认不进）。切换即时生效，不用重启。"""
    on = '0' if (request.form.get('on') or '').strip() == '0' else '1'
    db.set_setting('noans_out_of_exam', on)
    _NOANS_GATE.update({'t': 0.0, 'v': None})
    try:
        _PICK_POOL.clear()
    except Exception:
        pass
    flash('组卷闸门已切换：' + ('无答案题不进批改卷' if on == '1'
                                else '无答案题可进批改卷（题面标待补答案，批改不计分）'))
    return redirect(url_for('qc_dashboard'))


@app.route('/qc/setting/qscore_gate', methods=['POST'])
@teacher_required
def qc_qscore_gate():
    """质量分闸门：打开后 D 级(<60)题不进正式卷，A/B/C 按分加权抽题。切换即时生效。"""
    on = '0' if (request.form.get('on') or '').strip() == '0' else '1'
    db.set_setting('qscore_gate', on)
    _QSCORE_GATE.update({'t': 0.0, 'v': None})
    try:
        _PICK_POOL.clear()
    except Exception:
        pass
    flash('质量分闸门已切换：' + ('A 优先 / C 降权 / D 不进正式卷'
                                if on == '1' else '按原逻辑均匀抽题'))
    return redirect(url_for('qc_dashboard'))


@app.route('/qc/report.csv')
@teacher_required
def qc_report_csv():
    """报错目录导出（Excel 能直接开）"""
    _ensure_report_table()
    rows = db.qall("""SELECT qr.id, qr.qid, qr.rid, qr.kind, qr.note, qr.reporter, qr.created_at, qr.status
                      FROM q_report qr ORDER BY qr.id""")
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['序号', '题id', '卷id', '类型', '备注', '报错人', '时间', '状态'])
    for r in rows:
        w.writerow([r['id'], r['qid'], r['rid'], REPORT_KINDS.get(r['kind'], r['kind']),
                    r['note'], r['reporter'], r['created_at'], r['status']])
    return Response('\ufeff' + buf.getvalue(), mimetype='text/csv; charset=utf-8',
                    headers={'Content-Disposition': 'attachment; filename=q_report.csv'})


@app.route('/qc/review')
@teacher_required
def qc_review():
    """逐题检查：每个病害码取前 10 条，一条一条看原卷、看修正、同意才入库。

    设计要点：
    - 只取「在池」的题优先（出池的多半已经处置过，翻出来只会重复劳动）；
    - 每题都带原卷页图，页图按图片文件名里的 p{n}_ 推页码，推不出来退第 1 页；
    - 修正只做「预览」，不点同意一个字都不写库。
    """
    _ensure_review_tables()
    code = (request.args.get('code') or 'R01').upper()
    reg = db.q1('SELECT code,name,desc,judge_sql,fix_policy,last_count,flag FROM issue_registry WHERE code=?',
                (code,)) or {'code': code, 'name': code, 'desc': '', 'judge_sql': '', 'last_count': 0}
    if not (reg.get('judge_sql') or '').strip() and (reg.get('flag') or '').strip():
        # Q 系列这类没有判据 SQL 的病害码，改造走质检台账按标记看题
        return redirect(url_for('qc_flag_list', flag=reg['flag']))
    try:
        start = max(0, int(request.args.get('start') or 0))
    except Exception:
        start = 0
    items = _review_items(code, limit=10, skip=start)
    skipped = set()
    try:
        row = db.qall("""SELECT qid FROM q_review_log WHERE code=? AND action='skip'""", (code,))
        skipped = {r['qid'] for r in row}
    except Exception:
        pass
    codes = db.qall('SELECT code,name,last_count FROM issue_registry ORDER BY code')
    return render_template('qc_review.html', u=current_user(), navon='qc', reg=reg, items=items,
                           codes=codes, skipped=skipped, code=code, start=start, has_more=len(items) >= 10)


def _list_ids(fn):
    """台账里 py_filter='@xxx.csv' 这类外部名单：读名单的题 id"""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'export', fn)
    if not os.path.exists(p):
        return []
    out = []
    try:
        with open(p, encoding='utf-8-sig') as fh:
            for r in csv.DictReader(fh):
                v = r.get('题id') or r.get('qid') or r.get('id')
                if v and str(v).strip().isdigit():
                    out.append(int(v))
    except Exception:
        return []
    return out


def _review_items(code, limit=10, skip=0):
    """取该病害码下的题目并组装成卡片数据。

    SQL 只是粗筛（R02 粗筛 11,467 条，实际只有 595 条真有病），所以取一批候选后
    必须再过一遍同一条 py 判据，凑够 10 条真命中的，别让老师看假阳性。
    """
    reg = db.q1('SELECT judge_sql,py_filter FROM issue_registry WHERE code=?', (code,))
    sql = (reg or {}).get('judge_sql') or ''
    if not sql:
        return []
    flt = None
    pf = (reg or {}).get('py_filter') or ''
    if pf and not pf.startswith('@'):
        try:
            import issue_scan
            flt = issue_scan.FILTERS.get(pf)
        except Exception:
            flt = None
    cols = ('id,resource_id,seq,stem,options,answer,analysis,qtype,pickable,has_answer,images')
    base = sql.replace('SELECT id,resource_id,stem,answer,analysis FROM questions',
                       'SELECT ' + cols + ' FROM questions')
    if base == sql:  # 判据不是标准 SELECT 时兜底
        return []
    rows = []
    want = limit + skip
    # 外部名单（图像级扫描产物）：名单里的题就是真命中，按名单顺序取
    if pf.startswith('@'):
        ids = _list_ids(pf[1:])
        for i in range(0, min(len(ids), 40), 10):
            chunk = ids[i:i + 10]
            try:
                got = db.qall(base + ' AND id IN (%s)' % ','.join(str(x) for x in chunk), ())
            except Exception:
                got = []
            pos = {x: n for n, x in enumerate(chunk)}
            rows.extend(sorted(got, key=lambda r: pos.get(r['id'], 99)))
            if len(rows) >= want:
                break
        rows = rows[:want]
    else:
        for pool in (1, 0):
            if len(rows) >= want:
                break
            off = 0
            for _ in range(20):
                try:
                    cand = db.qall(base + ' AND pickable=%d ORDER BY id LIMIT 1200 OFFSET %d'
                                   % (pool, off), ())
                except Exception:
                    cand = []
                off += 1200
                if not cand:
                    break
                for q in cand:
                    d = dict(q)
                    if flt is not None:
                        try:
                            if not flt(d.get('stem'), d.get('answer'), d.get('analysis')):
                                continue
                        except Exception:
                            pass
                    rows.append(q)
                    if len(rows) >= want:
                        break
                if len(rows) >= want:
                    break
    rows = rows[skip:]
    out = []
    for q in rows:
        q = dict(q)
        cand = review_fixers.build(code, q)
        rname, rsubj, rgrade = review_kit.source_name(q['resource_id'])
        out.append({
            'q': q,
            'stem_html': render_q(q.get('stem') or '', q['resource_id']),
            'ana_html': render_q(q.get('analysis') or '', q['resource_id']),
            'ans_html': render_q(q.get('answer') or '', q['resource_id']),
            'opt_html': [render_q(o, q['resource_id'], opt=True) for o in (q.get('options_list') or [])],
            'cand': cand,
            'pages': [],
            'total': 0,
            'exact': False,
            'thumbs': [],
            'rname': rname, 'rsubj': rsubj, 'rgrade': rgrade,
            'no_answer': not (q.get('answer') or '').strip(),
            'cand_html': None,
        })
        try:
            ol = json.loads(q.get('options') or '[]')
            if isinstance(ol, list):
                out[-1]['opt_html'] = [render_q(o, q['resource_id'], opt=True) for o in ol if (o or '').strip()]
        except Exception:
            pass
        # 把「将要写进去的新内容」也渲染出来，老师看到的是成稿而不是原文
        bits = []
        for k, v in (cand.get('fields') or {}).items():
            if k == 'stem' and isinstance(v, str):
                bits.append('<div><b>题干改为：</b><br>' + str(render_q(v, q['resource_id'])) + '</div>')
            elif k == 'analysis' and isinstance(v, str):
                bits.append('<div><b>解析改为：</b><br>' + str(render_q(v, q['resource_id'])) + '</div>')
            elif k == 'answer' and isinstance(v, str):
                bits.append('<div><b>答案改为：</b>' + (str(render_q(v, q['resource_id'])) if v else '（清空）') + '</div>')
            elif k == 'pickable':
                bits.append('<div><b>处理：</b>' + ('出池（不再被组卷抽到）' if v == 0 else '回池') + '</div>')
            elif k == 'has_answer':
                bits.append('<div><b>答案状态：</b>' + ('标记有答案' if v else '标记无答案') + '</div>')
            elif k == 'qtype':
                bits.append('<div><b>题型改为：</b>' + str(v) + '</div>')
            elif k == 'options':
                try:
                    ol = json.loads(v) if isinstance(v, str) else v
                except Exception:
                    ol = []
                if isinstance(ol, list) and ol:
                    rows_html = ''.join(
                        '<div class="optline"><span class="lab">%s．</span>%s</div>'
                        % ('ABCDEFGH'[i] if i < 8 else '·', render_q(str(o), q['resource_id'], opt=True))
                        for i, o in enumerate(ol[:8]))
                    bits.append('<div><b>补回选项：</b>' + rows_html + '</div>')
        if bits:
            out[-1]['cand_html'] = Markup(''.join(bits))
    return out


@app.route('/qc/review/locate')
@teacher_required
def qc_review_locate():
    """异步找原卷页码：首屏不等 Word 转换，页图在旁边慢慢出来。

    返回 {total, exact, pages:[页码], thumbs:[页码], own:bool}
    own=False 表示这卷不在盘上/转不了，页面照实说。
    """
    qid = int(request.args.get('qid') or 0)
    q = db.q1('SELECT id,resource_id,stem,analysis,options,images FROM questions WHERE id=?', (qid,))
    if not q:
        return jsonify({'ok': False, 'msg': '题不存在'})
    try:
        loc = review_kit.locate(dict(q))
    except Exception as e:
        return jsonify({'ok': False, 'msg': '定位失败：%s' % e})
    if not loc.get('pages'):
        return jsonify({'ok': True, 'total': 0, 'exact': False, 'pages': [],
                        'thumbs': [], 'own': False})
    thumbs = []
    if not loc.get('exact'):
        thumbs = list(range(1, min(loc.get('total') or 0, 12) + 1))
    # 本题区域小图：按 src_seq 题号锚定切出来；切不出来就不给，前端退回整页
    crop = None
    try:
        fn = review_kit.render_crop(int(q['resource_id']), dict(q))
        box = review_kit.BOX_CACHE.get(qid)
        if fn and box:
            crop = {'url': url_for('qc_review_crop', rid=int(q['resource_id']), qid=qid),
                    'page': box.get('page'), 'exact': bool(box.get('exact'))}
    except Exception as e:
        print('[crop] q%s 失败 %s' % (qid, e))
    return jsonify({'ok': True, 'total': loc.get('total') or 0, 'exact': bool(loc.get('exact')),
                    'pages': loc.get('pages'), 'thumbs': thumbs, 'own': True, 'crop': crop})


@app.route('/qc/review/crop/<int:rid>/<int:qid>.png')
@teacher_required
def qc_review_crop(rid, qid):
    """本题区域小图（老师端专用，学生端不给原卷图）"""
    q = db.q1('SELECT id,resource_id,stem,analysis,options,images,seq,src_seq FROM questions WHERE id=?', (qid,))
    if not q:
        abort(404)
    fn = review_kit.render_crop(rid, dict(q))
    if not fn:
        abort(404)
    return send_file(os.path.join(review_kit.CACHE, fn), mimetype='image/png', max_age=86400)


# ---------------------------------------------------------------- 逐题对照检查台（D25）
# 和 /qc/review 的区别：那边是「台账里已知的 8 类病害、每类 10 条、机器给候选」；
# 这边是「老师自己翻着原卷逐题过」，看到什么毛病就当场归类、当场改，再把这一类沉淀成规则。
MANUAL_TAGS = [
    ('stem_broken', '题干残缺/断句'),
    ('stem_swallow', '题干吞了上一题'),
    ('stem_has_ans', '题干混入答案'),
    ('opt_missing', '选项缺失'),
    ('opt_wrong', '选项错位/串行'),
    ('ans_wrong', '答案错误'),
    ('ans_empty', '答案为空'),
    ('ana_mix', '解析混入答案'),
    ('ana_dup', '解析重复'),
    ('img_wrong', '图片错配'),
    ('img_has_ans', '图里含答案'),
    ('seq_wrong', '题号错位'),
    ('qtype_wrong', '题型判错'),
    ('formula_bad', '公式塌陷/乱码'),
    ('watermark', '页眉页脚水印'),
    ('other', '其他'),
]
MANUAL_TAG_MAP = dict(MANUAL_TAGS)
_TAG_COL = 'id,resource_id,seq,stem,options,answer,analysis,qtype,pickable,has_answer'


def _ensure_tag_table():
    db.execute("""CREATE TABLE IF NOT EXISTS q_issue_tags(
        qid INTEGER, rid INTEGER, tag TEXT, note TEXT, uid INTEGER, at TEXT,
        PRIMARY KEY(qid, tag))""")
    db.execute('CREATE INDEX IF NOT EXISTS ix_tag ON q_issue_tags(tag)')


def _tag_counts():
    try:
        return {r['tag']: r['n'] for r in db.qall(
            'SELECT tag, count(*) n FROM q_issue_tags GROUP BY tag')}
    except Exception:
        return {}


@app.route('/qc/inspect')
@teacher_required
def qc_inspect():
    """逐题对照检查台。没有 rid 就是挑卷页；有 rid 就按题序一屏 4 题，左边库内右边原卷。"""
    _ensure_review_tables()
    _ensure_tag_table()
    rid = (request.args.get('rid') or '').strip()
    tag = (request.args.get('tag') or '').strip()
    try:
        start = max(0, int(request.args.get('start') or 0))
    except Exception:
        start = 0
    per = 4
    tags = _tag_counts()
    if not rid:
        if tag:
            rids = [x['rid'] for x in db.qall(
                'SELECT DISTINCT rid FROM q_issue_tags WHERE tag=?', (tag,))]
            rids = rids[:100] or [-1]
            rows = [dict(x) for x in db.qall(
                'SELECT id,name,subject,grade,question_count,parse_status FROM resources WHERE id IN (%s)'
                % ','.join(str(int(i)) for i in rids))]
        else:
            rows = db.qall("""SELECT id,name,subject,grade,question_count,parse_status
                              FROM resources WHERE question_count>0 ORDER BY id DESC LIMIT 100""")
        return render_template('qc_inspect.html', mode='pick', rows=rows, tags=tags,
                               MANUAL_TAGS=MANUAL_TAGS, MANUAL_TAG_MAP=MANUAL_TAG_MAP, tag=tag,
                               u=current_user(), navon='qc', r=None, items=[], start=0,
                               has_more=False, rid='', per=per, total=0)

    rid_i = int(rid)
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid_i,))
    if not r:
        flash('卷 #%s 不在资料库' % rid)
        return redirect(url_for('qc_inspect'))
    rows = [dict(x) for x in db.qall(
        'SELECT %s FROM questions WHERE resource_id=? ORDER BY seq, id' % _TAG_COL, (rid_i,))]
    if tag:
        keep = {x['qid'] for x in db.qall('SELECT qid FROM q_issue_tags WHERE tag=?', (tag,))}
        rows = [x for x in rows if x['id'] in keep]
    total = len(rows)
    rows = rows[start:start + per]
    items = []
    for q in rows:
        loc = {'pages': [], 'total': 0, 'exact': False}
        try:
            loc = review_kit.locate(dict(q))
        except Exception as e:
            loc = {'pages': [], 'total': 0, 'exact': False, 'err': str(e)}
        try:
            ol = json.loads(q.get('options') or '[]')
            if not isinstance(ol, list):
                ol = []
        except Exception:
            ol = []
        items.append({
            'q': q,
            'opts': [str(x or '') for x in ol],
            'stem_html': render_q(q.get('stem') or '', rid_i),
            'ana_html': render_q(q.get('analysis') or '', rid_i),
            'ans_html': render_q(q.get('answer') or '', rid_i),
            'pages': (loc.get('pages') or [])[:2],
            'total': loc.get('total') or 0,
            'exact': bool(loc.get('exact')),
            'thumbs': ([] if loc.get('exact') else list(range(1, min(loc.get('total') or 1, 8) + 1))),
            'tags': [x['tag'] for x in db.qall('SELECT tag FROM q_issue_tags WHERE qid=?', (q['id'],))],
        })
    return render_template('qc_inspect.html', mode='卷', r=dict(r), rid=rid_i, items=items,
                           tags=tags, MANUAL_TAGS=MANUAL_TAGS, MANUAL_TAG_MAP=MANUAL_TAG_MAP,
                           tag=tag, total=total,
                           start=start, per=per, has_more=(start + per) < total,
                           u=current_user(), navon='qc', rows=[])


@app.route('/qc/random30')
@teacher_required
def qc_random30():
    """随机抽检台：一次从在池题库随机抽 N 道某学科（默认数学）题，老师逐题人工对照原卷，
    看到毛病当场打标签 / 直接改，提交复用 /qc/inspect/save 的备份与写库链路。

    参数：subject（默认数学）、grade（可空，按年级筛）、n（默认 30）。
    """
    _ensure_review_tables()
    _ensure_tag_table()
    subj = (request.args.get('subject') or '数学').strip() or '数学'
    grade = (request.args.get('grade') or '').strip()
    try:
        n = max(1, min(100, int(request.args.get('n') or 30)))
    except Exception:
        n = 30
    where = ["r.subject=?", "q.pickable=1", "q.has_answer=1", "COALESCE(q.opts_bad,0)=0"]
    args = [subj]
    if grade:
        where.append("r.grade=?")
        args.append(grade)
    cols = ('q.id,q.resource_id,q.seq,q.stem,q.options,q.answer,q.analysis,q.qtype,'
            'q.pickable,q.has_answer,r.subject,r.grade,r.name AS rname')
    rows = [dict(x) for x in db.qall(
        """SELECT %s FROM questions q JOIN resources r ON r.id=q.resource_id
           WHERE %s ORDER BY RANDOM() LIMIT ?""" % (cols, ' AND '.join(where)),
        tuple(args) + (n,))]
    items = []
    for q in rows:
        loc = {'pages': [], 'total': 0, 'exact': False}
        try:
            loc = review_kit.locate(dict(q))
        except Exception as e:
            loc = {'pages': [], 'total': 0, 'exact': False, 'err': str(e)}
        try:
            ol = json.loads(q.get('options') or '[]')
            if not isinstance(ol, list):
                ol = []
        except Exception:
            ol = []
        items.append({
            'q': q,
            'opts': [str(x or '') for x in ol],
            'stem_html': render_q(q.get('stem') or '', q['resource_id']),
            'ana_html': render_q(q.get('analysis') or '', q['resource_id']),
            'ans_html': render_q(q.get('answer') or '', q['resource_id']),
            'pages': (loc.get('pages') or [])[:2],
            'total': loc.get('total') or 0,
            'exact': bool(loc.get('exact')),
            'thumbs': ([] if loc.get('exact') else list(range(1, min(loc.get('total') or 1, 8) + 1))),
            'tags': [x['tag'] for x in db.qall('SELECT tag FROM q_issue_tags WHERE qid=?', (q['id'],))],
        })
    tags = _tag_counts()
    return render_template('qc_random.html', mode='random', items=items, tags=tags,
                           MANUAL_TAGS=MANUAL_TAGS, MANUAL_TAG_MAP=MANUAL_TAG_MAP,
                           subj=subj, grade=grade, n=n,
                           u=current_user(), navon='qc')


def _same_tag_hint(picked):
    """打完标签顺手报一句「全库这个标签还有多少题」，方便整类处置。"""
    if not picked:
        return ''
    try:
        r = db.q1("SELECT count(*) AS c FROM questions q JOIN q_issue_tags t ON t.qid=q.id WHERE t.tag IN (%s)"
                  % ','.join('?' * len(picked)), tuple(picked))
        n = r['c'] if r is not None else 0
        return '　全库这%s标签还有 %d 题（点「标签汇总」可整类处置）' % ('些' if len(picked) > 1 else '个', n)
    except Exception:
        return ''


@app.route('/qc/inspect/save', methods=['POST'])
@teacher_required
def qc_inspect_save():
    """保存这一题的修正 / 只记问题 / 跳过。任何写库前先备份旧值。"""
    _ensure_review_tables()
    _ensure_tag_table()
    qid = int(request.form.get('qid') or 0)
    nxt = request.form.get('next') or url_for('qc_inspect')
    q = db.q1('SELECT * FROM questions WHERE id=?', (qid,))
    if not q:
        flash('这题已经不在了')
        return redirect(nxt)
    act = request.form.get('act') or 'save'
    uid = (current_user() or {}).get('id')
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    # 标签（无论保存还是只记，都记）
    picked = [t for t in request.form.getlist('tag') if t in MANUAL_TAG_MAP]
    note = (request.form.get('note') or '').strip()[:200]
    db.execute('DELETE FROM q_issue_tags WHERE qid=?', (qid,))
    for t in picked:
        db.execute('INSERT OR REPLACE INTO q_issue_tags(qid,rid,tag,note,uid,at) VALUES(?,?,?,?,?,?)',
                   (qid, q['resource_id'], t, note, uid, now))
    if act == 'skip':
        db.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                      VALUES(?,?,?,?,?,?,?)""", (qid, q['resource_id'], 'MANUAL', 'skip', note, uid, now))
        return redirect(nxt)
    if act == 'tag':
        # 只记问题：一个字都不改，只把标签和备注落下来
        db.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                      VALUES(?,?,?,?,?,?,?)""",
                   (qid, q['resource_id'], 'MANUAL', 'tag',
                    json.dumps({'标': picked, '备注': note}, ensure_ascii=False)[:300], uid, now))
        flash('#%d 已记问题（没改题目内容）：%s%s' % (qid, '、'.join(MANUAL_TAG_MAP[t] for t in picked) or '（没选标签）',
                                          _same_tag_hint(picked)))
        return redirect(nxt)

    new = {}
    stem = request.form.get('stem')
    if stem is not None and stem.strip() != (q.get('stem') or '').strip():
        new['stem'] = stem.strip()
    ans = request.form.get('answer')
    if ans is not None and ans.strip() != (q.get('answer') or '').strip():
        new['answer'] = ans.strip()
    ana = request.form.get('analysis')
    if ana is not None and ana.strip() != (q.get('analysis') or '').strip():
        new['analysis'] = ana.strip()
    qt = request.form.get('qtype')
    if qt and qt != q.get('qtype'):
        new['qtype'] = qt
    pk = request.form.get('pickable')
    if pk is not None:
        pk = 1 if pk in ('1', 'on', 'true') else 0
        if pk != q.get('pickable'):
            new['pickable'] = pk
    # 选项：四个 input 拼回 JSON；全空视为「这题本来没有选项」
    if request.form.get('has_opts') == '1':
        ol = [(request.form.get('opt_%s' % c) or '').strip() for c in 'abcdef']
        ol = [x for x in ol if x]
        cur = q.get('options') or ''
        if ol:
            new['options'] = json.dumps(ol, ensure_ascii=False)
        elif cur and cur not in ('', '[]'):
            # 六个框全空但库里原来有选项：多半是表单没带值（误清会毁题），只有题干也改了才认
            if 'stem' in new:
                new['options'] = ''
    if new:
        db.execute("""INSERT INTO _review_bak(qid,rid,code,old_fields,new_fields,note,uid,at)
                      VALUES(?,?,?,?,?,?,?,?)""",
                   (qid, q['resource_id'], 'MANUAL',
                    json.dumps({k: q.get(k) for k in new}, ensure_ascii=False),
                    json.dumps(new, ensure_ascii=False), note or '逐题检查台手改', uid, now))
        sets = ', '.join('%s=?' % k for k in new)
        db.execute('UPDATE questions SET %s WHERE id=?' % sets, tuple(new.values()) + (qid,))
        db.execute('UPDATE quality_flags SET active=0 WHERE qid=?', (qid,))
    db.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                  VALUES(?,?,?,?,?,?,?)""",
               (qid, q['resource_id'], 'MANUAL', 'manual_edit' if new else 'tag',
                json.dumps({'改': list(new.keys()), '标': picked, '备注': note}, ensure_ascii=False)[:300],
                uid, now))
    flash('#%d %s%s' % (qid, ('已改：' + '、'.join(new.keys())) if new else '已记问题，没改内容',
                        _same_tag_hint(picked)))
    return redirect(nxt)


@app.route('/qc/inspect/opts')
@teacher_required
def qc_inspect_opts():
    """把原卷文本层里的 A–D 取回来，填进输入框给老师确认；不写库。"""
    qid = int(request.args.get('qid') or 0)
    q = db.q1('SELECT id,resource_id,stem,analysis,answer,options FROM questions WHERE id=?', (qid,))
    if not q:
        return jsonify({'ok': False, 'why': '题不存在'})
    try:
        r = review_kit.options_from_pdf(dict(q)) or {}
    except Exception as e:
        return jsonify({'ok': False, 'why': '读原卷失败：%s' % str(e)[:80]})
    if not r.get('options'):
        return jsonify({'ok': False, 'why': r.get('why') or '原卷取不到选项（多半是图选项）'})
    return jsonify({'ok': True, 'options': r['options'], 'page': r.get('page')})


@app.route('/qc/inspect/reparse')
@teacher_required
def qc_inspect_reparse():
    """按原卷重解本题：把这题所在页整页重解析，按题干+选项相似认领，回填给老师确认；一个字不写库。"""
    import difflib
    qid = int(request.args.get('qid') or 0)
    q = db.q1('SELECT id,resource_id,seq,stem,options,answer,analysis,qtype FROM questions WHERE id=?', (qid,))
    if not q:
        return jsonify({'ok': False, 'why': '题不存在'})
    q = dict(q)
    pdf = review_kit.to_pdf(q['resource_id'])
    if not pdf:
        return jsonify({'ok': False, 'why': '这卷没有原卷 PDF'})
    try:
        loc = review_kit.locate(q)
    except Exception as e:
        loc = {'err': str(e)[:80]}
    pages = [p for p in (loc.get('pages') or []) if p]
    if not pages:
        return jsonify({'ok': False, 'why': '页码没定位到，先从缩略图挑页再重解'})
    try:
        import pymupdf
    except Exception:
        import fitz as pymupdf
    doc = pymupdf.open(pdf)
    try:
        txt = '\n'.join(doc[p - 1].get_text() for p in pages if p <= doc.page_count)
    finally:
        doc.close()
    rr = db.q1('SELECT subject FROM resources WHERE id=?', (q['resource_id'],))
    sub = (rr['subject'] if rr and rr['subject'] else '')
    got = parser.parse_lines(txt.split('\n'), keep_num=True, subject=sub)
    if not got:
        return jsonify({'ok': False, 'why': '这页重解不出题（可能整页是图或答案页）'})
    base = q.get('stem') or ''
    old_opts = q.get('options') or ''
    best = None
    for g in got:
        s = difflib.SequenceMatcher(None, base[:70], (g.get('stem') or '')[:70]).ratio()
        o = difflib.SequenceMatcher(None, old_opts, json.dumps(g.get('options') or [], ensure_ascii=False)).ratio()
        sc = s + 1.2 * o
        if not best or sc > best[0]:
            best = (sc, g)
    sc, g = best
    if sc < 0.55:
        return jsonify({'ok': False, 'why': '重解对不上（相似度 %.2f），这题可能是图题或版面特殊' % sc})
    stem = (g.get('stem') or '').strip()
    if len(stem) < 8:
        return jsonify({'ok': False, 'why': '重解出的题干太短，不可信'})
    # 保守合并：重解只用来"救残缺"，不用来"改字"。
    # 默认保留库里已有内容；只有新值明显更全（长 40% 且多 6 字），或库里那项明显是废料（空/含 A–D 标签/过短）才用新值。
    try:
        cur_opts = json.loads(q.get('options') or '[]')
        if not isinstance(cur_opts, list):
            cur_opts = []
    except Exception:
        cur_opts = []
    new_opts = [str(x or '').strip() for x in (g.get('options') or [])]
    merged, used_new, kept = [], [], []
    for i in range(4):
        n = new_opts[i] if i < len(new_opts) else ''
        c = str(cur_opts[i] or '').strip() if i < len(cur_opts) else ''
        if not c:
            pick, tag = (n, 'new' if n else '')
        elif not n:
            pick, tag = c, 'keep'
        elif len(n) >= len(c) + 6 and len(n) >= len(c) * 1.4:
            pick, tag = n, 'new'
        elif re.search(r'[A-F][.．、]', c) and len(c) < 40:
            pick, tag = n, 'new'
        elif n and c.startswith(n) and re.search(r'如图|所示|下列|（）|\(\)|图中|题图|故选|【答',
                                              c[len(n):]):
            # 库里那项把下一题/题干吞了进来，新值更干净
            pick, tag = n, 'new'
        else:
            pick, tag = c, 'keep'
        merged.append(pick)
        (used_new if tag == 'new' else kept).append('ABCD'[i])
    cur_stem = (q.get('stem') or '').strip()
    note = []
    if cur_stem:
        near = cur_stem[:80]
        stem_bad = bool(re.match(r'^\s*[A-F][.．、]', cur_stem)) or \
            len(re.findall(r'[A-F][.．、]', near)) >= 2 and len(cur_stem) < 120
        if stem_bad:
            note.append('题干库里是选项堆，已换成重解结果')
        elif len(stem) < len(cur_stem) + 6:
            stem = cur_stem
            note.append('题干库里更全，保留')
    if kept:
        note.append('选项 ' + '/'.join(kept) + ' 库里更全，保留')
    if used_new:
        note.append('选项 ' + '/'.join(used_new) + ' 用重解结果（库里那项残缺）')

    # 答案保守合并：新答案为空保留旧；两者都有时，仅当新答案明显更长且前缀能对上才用新，否则保留旧。
    cur_ans = (q.get('answer') or '').strip()
    new_ans = (g.get('answer') or '').strip()
    if not new_ans and cur_ans:
        final_ans, ans_act = cur_ans, 'keep'
    elif new_ans and not cur_ans:
        final_ans, ans_act = new_ans, 'new'
    elif new_ans == cur_ans:
        final_ans, ans_act = cur_ans, 'keep'
    elif len(new_ans) >= len(cur_ans) + 6 and new_ans.startswith(cur_ans[:min(8, len(cur_ans))]):
        final_ans, ans_act = new_ans, 'new'
    else:
        final_ans, ans_act = cur_ans, 'keep'
    if ans_act == 'keep' and cur_ans:
        note.append('答案库里已有，保留')
    else:
        note.append('答案用重解结果')

    # 解析保守合并：新解析为空保留旧；新解析不能明显短于旧（<60% 且少 20 字以上）才换，否则保留旧。
    cur_ana = (q.get('analysis') or '').strip()
    new_ana = (g.get('analysis') or '').strip()
    if not new_ana and cur_ana:
        final_ana, ana_act = cur_ana, 'keep'
    elif new_ana and not cur_ana:
        final_ana, ana_act = new_ana, 'new'
    elif len(new_ana) >= len(cur_ana) * 0.6 and len(new_ana) >= len(cur_ana) - 20:
        final_ana, ana_act = new_ana, 'new'
    else:
        final_ana, ana_act = cur_ana, 'keep'
    if ana_act == 'keep' and cur_ana:
        note.append('解析库里更全，保留')
    else:
        note.append('解析用重解结果')

    def _sim(a, b):
        if not a and not b:
            return 1.0
        return difflib.SequenceMatcher(None, (a or '')[:120], (b or '')[:120]).ratio()

    changes = {
        'stem': {'act': 'new' if stem != cur_stem else 'keep',
                 'old': len(cur_stem), 'new': len(stem), 'sim': round(_sim(cur_stem, stem), 2)},
        'options': {'used_new': used_new, 'kept': kept},
        'answer': {'act': ans_act, 'old': len(cur_ans), 'new': len(new_ans),
                   'sim': round(_sim(cur_ans, new_ans), 2)},
        'analysis': {'act': ana_act, 'old': len(cur_ana), 'new': len(new_ana),
                     'sim': round(_sim(cur_ana, new_ana), 2)},
    }
    return jsonify({'ok': True, 'score': round(sc, 2), 'stem': stem,
                    'options': merged,
                    'answer': final_ans,
                    'analysis': final_ana,
                    'stem_html': render_q(stem, q['resource_id']),
                    'answer_html': render_q(final_ans, q['resource_id']),
                    'analysis_html': render_q(final_ana, q['resource_id']),
                    'qtype': g.get('qtype') or '', 'page': pages[0],
                    'kept': kept, 'changes': changes, 'note': '；'.join(note)})


@app.route('/qc/inspect/keysheets')
@teacher_required
def qc_inspect_keysheets():
    """给无答案题找同源答案卷：先同目录的答案/解析版，再同系列同名。只列单子，老师自己挑。"""
    qid = int(request.args.get('qid') or 0)
    q = db.q1('SELECT id,resource_id,stem FROM questions WHERE id=?', (qid,))
    if not q:
        return jsonify({'ok': False, 'why': '题不存在'})
    r = db.q1('SELECT id,name,path FROM resources WHERE id=?', (q['resource_id'],))
    if not r:
        return jsonify({'ok': False, 'why': '这题没有来源卷'})
    name = r['name'] or ''
    stem_key = re.sub(u'（[^）]*版）|\\([^)]*版\\)|（含答案）|（答案）', '', name)
    stem_key = os.path.splitext(stem_key)[0][:14]
    out, seen = [], set()

    def pick(rows, why):
        for x in rows:
            if x['id'] in seen or x['id'] == r['id']:
                continue
            seen.add(x['id'])
            out.append({'rid': x['id'], 'name': x['name'], 'why': why})

    folder = os.path.dirname(r['path'] or '')
    if folder:
        try:
            import difflib
            key = os.path.splitext(name)[0]
            cands = [dict(x) for x in db.qall(
                "SELECT id,name FROM resources WHERE id<>? AND path LIKE ? "
                "AND (name LIKE '%答案%' OR name LIKE '%解析%' OR is_answer_key=1) "
                "ORDER BY id LIMIT 80", (r['id'], folder + '%'))]
            scored = []
            for x in cands:
                sc = difflib.SequenceMatcher(None, key, os.path.splitext(x['name'] or '')[0]).ratio()
                if sc >= 0.45:
                    scored.append((sc, x))
            scored.sort(key=lambda t: -t[0])
            pick([x for _, x in scored[:8]], '同目录、卷名相近的答案/解析版')
        except Exception:
            pass
    if not out and len(stem_key) >= 6:
        try:
            pick([dict(x) for x in db.qall(
                "SELECT id,name FROM resources WHERE id<>? AND name LIKE ? "
                "AND (name LIKE '%答案%' OR name LIKE '%解析%' OR is_answer_key=1) "
                "ORDER BY answer_count DESC LIMIT 8", (r['id'], '%' + stem_key + '%'))], '同系列里的答案/解析版')
        except Exception:
            pass
    if not out:
        return jsonify({'ok': False, 'why': '同目录、同系列里都没找到带答案的卷子'})
    return jsonify({'ok': True, 'list': out[:10], 'from': name})


@app.route('/qc/inspect/findans')
@teacher_required
def qc_inspect_findans():
    """从老师指定的答案卷里取这道题的答案：先按题干认领，认不到再按题号对。只回填，不写库。"""
    import difflib
    qid = int(request.args.get('qid') or 0)
    sheet = int(request.args.get('sheet') or 0)
    q = db.q1('SELECT id,resource_id,seq,stem,options,qtype FROM questions WHERE id=?', (qid,))
    if not q:
        return jsonify({'ok': False, 'why': '题不存在'})
    q = dict(q)
    sheet = sheet or q['resource_id']
    pdf = review_kit.to_pdf(sheet)
    if not pdf:
        return jsonify({'ok': False, 'why': '这份答案卷不在盘上或转不了 PDF'})
    try:
        import pymupdf
    except Exception:
        import fitz as pymupdf
    doc = pymupdf.open(pdf)
    try:
        txt = '\n'.join(doc[p].get_text() for p in range(doc.page_count))
    finally:
        doc.close()
    rr = db.q1('SELECT subject,name FROM resources WHERE id=?', (sheet,))
    got = parser.parse_lines(txt.split('\n'), keep_num=True, subject=(rr['subject'] if rr else '') or '')
    base = q.get('stem') or ''
    best = None
    for g in got:
        ans = (g.get('answer') or '').strip()
        if not ans:
            continue
        s = difflib.SequenceMatcher(None, base[:70], (g.get('stem') or '')[:70]).ratio()
        if not best or s > best[0]:
            best = (s, g, ans)
    if best and best[0] >= 0.6:
        return jsonify({'ok': True, 'answer': best[2][:120], 'how': '题干认领（相似度 %.2f）' % best[0],
                        'from': (rr['name'] if rr else '')})
    # 退一步：按题号对（"3．D" 这种成串答案表）
    num = q.get('seq') or 0
    for line in txt.split('\n'):
        m = re.match(r'^\s*%d\s*[．.、]\s*([A-Da-d]{1,4}|[^\s，,。]{1,12})\s*$' % num, line)
        if m:
            return jsonify({'ok': True, 'answer': m.group(1), 'how': '按题号 %d 对上的答案表' % num,
                            'from': (rr['name'] if rr else '')})
    return jsonify({'ok': False, 'why': '这份卷子里没找到这道题的答案（题干对不上，题号也没答案）'})


@app.route('/qc/inspect/rules')
@teacher_required
def qc_inspect_rules():
    """把逐题打出来的问题标签，提升成台账里的一个病害码，随后可整类处置。"""
    _ensure_tag_table()
    rows = db.qall("""SELECT t.tag, count(*) n, sum(CASE WHEN q.pickable=0 THEN 1 ELSE 0 END) out
                      FROM q_issue_tags t LEFT JOIN questions q ON q.id=t.qid
                      GROUP BY t.tag ORDER BY n DESC""")
    regs = db.qall('SELECT code,name,last_count,status FROM issue_registry ORDER BY code')
    return render_template('qc_rules.html', rows=[dict(x) for x in rows], regs=regs,
                           MANUAL_TAG_MAP=MANUAL_TAG_MAP, u=current_user(), navon='qc')


@app.route('/qc/inspect/rules/make', methods=['POST'])
@teacher_required
def qc_inspect_rule_make():
    """把一个标签做成台账条目：judge_sql 直接按标签反查题，之后在检查页逐题过、整类处置。"""
    _ensure_tag_table()
    tag = request.form.get('tag') or ''
    if tag not in MANUAL_TAG_MAP:
        flash('未知的问题标签')
        return redirect(url_for('qc_inspect_rules'))
    code = (request.form.get('code') or '').strip().upper()
    if not (code.startswith('M') and code[1:].isdigit()):
        flash('编码要写成 M + 数字，例如 M01')
        return redirect(url_for('qc_inspect_rules'))
    n = db.q1('SELECT count(*) n FROM q_issue_tags WHERE tag=?', (tag,))['n']
    if not n:
        flash('这个标签还没有题，先逐题标注')
        return redirect(url_for('qc_inspect_rules'))
    policy = (request.form.get('policy') or '').strip()[:400] or '逐题看过原卷再定处置'
    sql = ("SELECT id,resource_id,stem,answer,analysis FROM questions "
           "WHERE id IN (SELECT qid FROM q_issue_tags WHERE tag='%s')" % tag)
    db.execute("""INSERT OR REPLACE INTO issue_registry(code,name,desc,judge_sql,py_filter,fix_policy,status,last_count,last_scan_at)
                  VALUES(?,?,?,?,?,?,?,?,?)""",
               (code, MANUAL_TAG_MAP[tag],
                '老师在逐题对照检查台里标出来的「%s」，共 %d 题' % (MANUAL_TAG_MAP[tag], n),
                sql, '', policy, '待处置：%d 题' % n, n, time.strftime('%Y-%m-%d %H:%M')))
    flash('%s 已登记「%s」，共 %d 题。去检查页逐题过，或直接按规则批量处置。' % (code, MANUAL_TAG_MAP[tag], n))
    return redirect(url_for('qc_review', code=code))


@app.route('/qc/review/page/<int:rid>/<int:pno>.png')
@teacher_required
def qc_review_page(rid, pno):
    """原卷整页图（渲染失败返回 404，页面显示「原卷不在盘上」）"""
    fn = review_kit.render_page(rid, pno)
    if not fn:
        abort(404)
    return send_file(os.path.join(review_kit.CACHE, fn), mimetype='image/png', max_age=86400)


@app.route('/qc/review/thumb/<int:rid>/<int:pno>.png')
@teacher_required
def qc_review_thumb(rid, pno):
    """整卷缩略图（页码定不准时，让老师自己翻）"""
    _ensure_review_tables()
    fns = review_kit.thumbs(rid, maxpages=max(12, pno))
    if pno < 1 or pno > len(fns):
        abort(404)
    return send_file(os.path.join(review_kit.CACHE, fns[pno - 1]), mimetype='image/png', max_age=86400)


@app.route('/qc/review/apply', methods=['POST'])
@teacher_required
def qc_review_apply():
    """同意：把这题的候选修正写进库。写前备份，写后立刻按同类判据复核一遍。"""
    _ensure_review_tables()
    qid = int(request.form.get('qid') or 0)
    code = (request.form.get('code') or '').upper()
    q = db.q1('SELECT * FROM questions WHERE id=?', (qid,))
    if not q:
        flash('这题已经不在了（可能被别的流程删掉）')
        return redirect(url_for('qc_review', code=code))
    cand = review_fixers.build(code, dict(q))
    fields = cand.get('fields') or {}
    if not fields:
        flash('#%d 没有可写入的修正：%s' % (qid, cand.get('note')))
        return redirect(url_for('qc_review', code=code))
    # 只允许改这几个字段，避免候选里混进不该动的列
    allowed = {'stem', 'answer', 'analysis', 'qtype', 'pickable', 'has_answer', 'options', 'opts_bad'}
    fields = {k: v for k, v in fields.items() if k in allowed}
    if not fields:
        flash('修正里没有可写的字段')
        return redirect(url_for('qc_review', code=code))
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    uid = (current_user() or {}).get('id')
    db.execute("""INSERT INTO _review_bak(qid,rid,code,old_fields,new_fields,note,uid,at)
                  VALUES(?,?,?,?,?,?,?,?)""",
               (qid, q.get('resource_id'), code,
                json.dumps({k: q.get(k) for k in fields}, ensure_ascii=False),
                json.dumps(fields, ensure_ascii=False), cand.get('note'), uid, now))
    sets = ', '.join('%s=?' % k for k in fields)
    db.execute('UPDATE questions SET %s WHERE id=?' % sets, tuple(fields.values()) + (qid,))
    after = dict(q)
    after.update(fields)
    left_bad = review_fixers.still_bad(code, after)
    db.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                  VALUES(?,?,?,?,?,?,?)""",
               (qid, q.get('resource_id'), code, 'apply',
                (cand.get('note') or '') + ('；复核仍不合规' if left_bad else '；复核通过'), uid, now))
    # 同类的质量标记同步撤掉（题修好了，不该还挂在账上）
    try:
        db.execute("UPDATE quality_flags SET active=0 WHERE qid=?", (qid,))
    except Exception:
        pass
    if left_bad:
        flash('#%d 已写入，但复核还判定不干净——这题形态可能比规则更复杂，建议人工看一遍' % qid)
    else:
        left = _count_left(code)
        flash('#%d 已入库：%s。同类在库还剩 %s 条（粗筛口径），可点「全库重扫本类」刷新台账'
              % (qid, cand.get('note'), left if left is not None else '—'))
    return redirect(url_for('qc_review', code=code))


def _count_left(code):
    """该类还剩多少（按台账判据的 SQL 粗筛计数，快；精筛需要重扫）"""
    reg = db.q1('SELECT judge_sql FROM issue_registry WHERE code=?', (code,))
    sql = (reg or {}).get('judge_sql') or ''
    if not sql:
        return None
    cnt = sql.replace('SELECT id,resource_id,stem,answer,analysis FROM questions',
                      'SELECT COUNT(*) AS n FROM questions')
    try:
        return db.q1(cnt)['n']
    except Exception:
        return None


def _bg_scan(code):
    """后台重扫一类病害：更新台账 last_count，写 D18 CSV。不阻塞页面。"""
    try:
        import issue_scan as _is
        _is.scan([code])
        print('[rescan] %s 完成' % code)
    except Exception as e:
        print('[rescan] %s 失败：%s' % (code, e))


@app.route('/qc/review/rescan', methods=['POST'])
@teacher_required
def qc_review_rescan():
    """全库重扫本类：同意入库之后，按同一条判据把全库再过一遍，数字回写台账。"""
    code = (request.form.get('code') or '').upper()
    try:
        import threading
        threading.Thread(target=_bg_scan, args=(code,), daemon=True).start()
        flash('已在后台重扫 %s：几十秒后刷新本页，顶部数字和台账就会更新' % code)
    except Exception as e:
        flash('重扫启动失败：%s' % e)
    return redirect(url_for('qc_review', code=code))


@app.route('/qc/review/skip', methods=['POST'])
@teacher_required
def qc_review_skip():
    """跳过：只记一笔，不动库。跳过的题这个病害码下不再出现在检查清单里。"""
    _ensure_review_tables()
    qid = int(request.form.get('qid') or 0)
    code = (request.form.get('code') or '').upper()
    reason = (request.form.get('reason') or '').strip()[:200]
    db.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                  VALUES(?,?,?,?,?,?,?)""",
               (qid, None, code, 'skip', reason or '看过未改',
                (current_user() or {}).get('id'), time.strftime('%Y-%m-%d %H:%M:%S')))
    return redirect(url_for('qc_review', code=code))


@app.route('/qc/review/count', methods=['POST'])
@teacher_required
def qc_review_count():
    """同意之后点一下：这个病害码全库还剩多少条（不跑全扫，只按判据计数）"""
    code = (request.form.get('code') or '').upper()
    reg = db.q1('SELECT judge_sql FROM issue_registry WHERE code=?', (code,))
    sql = (reg or {}).get('judge_sql') or ''
    if not sql:
        return jsonify({'ok': False, 'msg': '没有判据'})
    cnt = sql.replace('SELECT id,resource_id,stem,answer,analysis FROM questions',
                      'SELECT COUNT(*) FROM questions')
    try:
        n = db.q1(cnt)['COUNT(*)']
    except Exception:
        try:
            n = db.q1(cnt)['count']
        except Exception:
            n = None
    return jsonify({'ok': True, 'code': code, 'left': n})


@app.route('/qc/review/answers', methods=['GET', 'POST'])
@teacher_required
def qc_review_answers():
    """没有答案的题：列同源答案卷候选；选一卷就重解析该卷，把答案带回来。"""
    qid = int(request.args.get('qid') or request.form.get('qid') or 0)
    q = db.q1('SELECT * FROM questions WHERE id=?', (qid,))
    if not q:
        abort(404)
    rname, _, _ = review_kit.source_name(q['resource_id'])
    cands = review_kit.sibling_answersheets(q['resource_id'], rname)
    picked = request.form.get('pick')
    result = None
    if request.method == 'POST' and picked:
        result = _refill_from_sheet(int(picked), q)
    return render_template('qc_review_ans.html', u=current_user(), navon='qc', q=q, cands=cands,
                           code=(request.args.get('code') or 'R02'), picked=picked, result=result,
                           rname=rname)


def _refill_from_sheet(rid, q):
    """从答案卷重解析，按题号把答案配回这道题。只回填 answer，不碰题干。"""
    try:
        res = db.q1('SELECT id,name,path,ext FROM resources WHERE id=?', (rid,))
        if not res:
            return '答案卷不存在'
        import parser as _p
        r = _p.parse_resource(res)
        items = []
        if isinstance(r, tuple):
            status = r[0]
            items = r[1] if len(r) > 1 else []
            if status != 'ok' and not items:
                return '这一卷重解析状态是「%s」：%s' % (status, r[2] if len(r) > 2 else '')
        items = [x for x in (items or []) if (x.get('answer') or '').strip()] or []
        if not items:
            return '这一卷重解析没出带答案的题（%s）' % (res.get('name') or '')
        # 按题序对位：同题序优先，其次按题干前 20 字相似
        seq = q.get('seq') or q.get('src_seq')
        hit = None
        for it in items:
            if it.get('seq') == seq and (it.get('answer') or '').strip():
                hit = it
                break
        if not hit:
            head = re.sub(u'\\s', '', (q.get('stem') or ''))[:20]
            for it in items:
                s2 = re.sub(u'\\s', '', (it.get('stem') or ''))
                if head and head in s2 and (it.get('answer') or '').strip():
                    hit = it
                    break
        if not hit:
            return '答案卷解析出 %d 题，但没有对上这道题（题号 %s）' % (len(items), seq)
        now = time.strftime('%Y-%m-%d %H:%M:%S')
        db.execute("""INSERT INTO _review_bak(qid,rid,code,old_fields,new_fields,note,uid,at)
                      VALUES(?,?,?,?,?,?,?,?)""",
                   (q['id'], q['resource_id'], 'ANS',
                    json.dumps({'answer': q.get('answer')}, ensure_ascii=False),
                    json.dumps({'answer': hit['answer'], 'has_answer': 1}, ensure_ascii=False),
                    '从答案卷 #%d 回填' % rid, (current_user() or {}).get('id'), now))
        db.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?',
                   ((hit.get('answer') or '').strip(), q['id']))
        return '已回填：%s' % (hit.get('answer') or '')[:80]
    except Exception as e:
        return '回填失败：%s' % e


def _ensure_review_tables():
    db.execute("""CREATE TABLE IF NOT EXISTS _review_bak(
        id INTEGER PRIMARY KEY AUTOINCREMENT, qid INTEGER, rid INTEGER, code TEXT,
        old_fields TEXT, new_fields TEXT, note TEXT, uid INTEGER, at TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS q_review_log(
        id INTEGER PRIMARY KEY AUTOINCREMENT, qid INTEGER, rid INTEGER, code TEXT,
        action TEXT, detail TEXT, uid INTEGER, at TEXT)""")


@app.route('/question/<int:qid>/edit', methods=['GET', 'POST'])
@teacher_required
def question_edit(qid):
    """老师直接改题干/答案/解析：解析错的题当场修"""
    q = db.q1('SELECT * FROM questions WHERE id=?', (qid,))
    if not q:
        abort(404)
    if request.method == 'POST':
        stem = (request.form.get('stem') or '').strip()
        answer = (request.form.get('answer') or '').strip()
        analysis = (request.form.get('analysis') or '').strip()
        raw_opts = request.form.get('optlines')
        if len(stem) < 4:
            flash('题干太短，没有保存')
        else:
            import qclean, json as _json, re as _re
            stem, answer, analysis, _ = qclean.clean_question(stem, answer, analysis)
            opts_sql, newopts = q.get('options'), None
            if raw_opts is not None:
                items = [_re.sub(r'^\s*[A-Da-d]\s*[．.、)）]\s*', '', ln).strip()
                         for ln in raw_opts.splitlines()]
                newopts = [x for x in items if x]
                for x in newopts:
                    qclean.clean_question(x, '', '')
                opts_sql = _json.dumps(newopts, ensure_ascii=False) if newopts else None
            db.execute('UPDATE questions SET stem=?, answer=?, analysis=?, options=?, has_answer=?, cond_bad=0 WHERE id=?',
                       (stem, answer, analysis, opts_sql, 1 if answer else 0, qid))
            spread = 0
            if answer:
                # 同一道题在题库里往往有多个副本，老师填一次答案，其余副本一起补上。
                # 2026-12-03：只按题干指纹会把"选项顺序不同"和"题型不同"的题一起补上，
                # 选择题答案字母会因此错位，所以再要求题型一致、选择题选项一致。
                try:
                    import fill_answers

                    def _okey(v):
                        try:
                            arr = _json.loads(v) if v else []
                        except Exception:
                            return ''
                        if not isinstance(arr, list):
                            return ''
                        return '|'.join(_re.sub(r'\s+', '', str(x)) for x in arr)

                    my_opts = newopts if newopts is not None else _json.loads(opts_sql or '[]')
                    my_key = '|'.join(_re.sub(r'\s+', '', str(x)) for x in my_opts)
                    k, ln = fill_answers.fp(stem)
                    if len(k) >= 12:
                        affected = {q['resource_id']}
                        for r in db.qall("SELECT id, stem, qtype, options, resource_id FROM questions "
                                         "WHERE has_answer=0 AND length(stem)>10 AND id<>?", (qid,)):
                            if (r['qtype'] or '') != (q['qtype'] or ''):
                                continue
                            if q['qtype'] in ('choice', 'multi') and _okey(r['options']) != my_key:
                                continue
                            k2, l2 = fill_answers.fp(r['stem'])
                            if k2 == k and abs(l2 - ln) <= 8:
                                db.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?',
                                           (answer, r['id']))
                                affected.add(r['resource_id'])
                                spread += 1
                        # 补上答案后同步卷面的"可判分题数"，否则资料库标注会一直停在旧值
                        for _rid in affected:
                            db.execute('UPDATE resources SET answer_count=(SELECT COUNT(*) FROM questions '
                                       'WHERE resource_id=? AND has_answer=1 AND COALESCE(opts_bad,0)=0) '
                                       'WHERE id=?', (_rid, _rid))
                except Exception:
                    spread = 0
            flash('第 %d 题已保存%s' % (qid, ('，同题副本补了 %d 道' % spread) if spread else ''))
            _GAPS_CACHE.clear()
            try:
                db.execute('UPDATE resources SET answer_count=(SELECT COUNT(*) FROM questions '
                           'WHERE resource_id=? AND has_answer=1 AND COALESCE(opts_bad,0)=0) WHERE id=?',
                           (q['resource_id'], q['resource_id']))
            except Exception:
                pass
            if request.form.get('next'):
                _set_gaps_cursor(qid)
                q = db.q1('SELECT r.grade, r.subject FROM questions q JOIN resources r ON r.id=q.resource_id '
                          'WHERE q.id=?', (qid,))
                return redirect(url_for('teacher_gaps', grade=(q or {}).get('grade', ''), 
                                        subject=(q or {}).get('subject', ''), after=qid))
            return redirect(url_for('question_edit', qid=qid))
    import json as _json2
    try:
        _opts = _json2.loads(q['options']) if q.get('options') else []
    except Exception:
        _opts = []
    return render_template('question_edit.html', u=current_user(), q=q,
                           opt_lines='\n'.join(_opts))


@app.route('/teacher/cond')
@teacher_required
def teacher_cond():
    """缺已知条件的题：题干里公式/字母/数值丢了，读不通，已排除出自动组卷"""
    u = current_user()
    page = max(1, _int(request.args.get('page'), 1))
    per = 20
    total = db.q1('SELECT COUNT(*) c FROM questions WHERE COALESCE(cond_bad,0)=1')['c']
    rows = db.qall("SELECT q.id,q.seq,q.stem,q.qtype,q.answer,q.analysis,q.cond_reason,"
                   "r.name,r.grade,r.subject,r.id rid "
                   "FROM questions q JOIN resources r ON r.id=q.resource_id "
                   "WHERE COALESCE(q.cond_bad,0)=1 ORDER BY r.name,q.seq LIMIT ? OFFSET ?",
                   (per, (page - 1) * per))
    groups = db.qall("SELECT r.subject, COUNT(*) c FROM questions q JOIN resources r ON r.id=q.resource_id "
                     "WHERE COALESCE(q.cond_bad,0)=1 GROUP BY r.subject ORDER BY c DESC")
    return render_template('cond.html', u=u, rows=rows, total=total, page=page, per=per, groups=groups,
                           pages=max(1, (total + per - 1) // per))


@app.route('/teacher/cond.csv')
@teacher_required
def teacher_cond_csv():
    """导出缺已知条件清单"""
    rows = db.qall("SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,r.name,r.path "
                   "FROM questions q JOIN resources r ON r.id=q.resource_id "
                   "WHERE COALESCE(q.cond_bad,0)=1 ORDER BY r.name,q.seq")
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(['题目ID', '资源ID', '题号', '题型', '题干', '答案', '文件', '路径'])
    for r in rows:
        w.writerow([r['id'], r['resource_id'], r['seq'], r['qtype'],
                    (r['stem'] or '').replace('\n', ' '), (r['answer'] or '').replace('\n', ' '),
                    r['name'], r['path']])
    data = '\ufeff' + out.getvalue()
    return Response(data, mimetype='text/csv',
                    headers={'Content-Disposition': 'attachment; filename=cond_bad.csv'})


@app.route('/teacher/cond_by_file.csv')
@teacher_required
def teacher_cond_by_file():
    """缺已知条件按文件汇总（哪个卷子缺得最多）"""
    rows = db.qall("SELECT r.name,r.path,r.grade,r.subject,COUNT(*) c "
                   "FROM questions q JOIN resources r ON r.id=q.resource_id "
                   "WHERE COALESCE(q.cond_bad,0)=1 GROUP BY r.id ORDER BY c DESC")
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(['文件', '年级', '学科', '缺条件题数', '路径'])
    for r in rows:
        w.writerow([r['name'], r['grade'], r['subject'], r['c'], r['path']])
    data = '\ufeff' + out.getvalue()
    return Response(data, mimetype='text/csv',
                    headers={'Content-Disposition': 'attachment; filename=cond_bad_by_file.csv'})


_GAPS_CACHE = {}
_GAPS_TTL = 20


def _gaps_cache_get(key):
    v = _GAPS_CACHE.get(key)
    if v and time.time() - v[0] < _GAPS_TTL:
        return v[1]
    return None


def _gaps_cache_put(key, val):
    _GAPS_CACHE[key] = (time.time(), val)
    if len(_GAPS_CACHE) > 300:
        _GAPS_CACHE.clear()


@app.route('/teacher/gaps')
@teacher_required
def teacher_gaps():
    """待补答案工作台：无答案题按年级/学科筛出来，配作业帮搜索入口"""
    u = current_user()
    grade = request.args.get('grade', '')
    subject = request.args.get('subject', '')
    dedupe = request.args.get('dedupe', '1') == '1'
    page = max(1, _int(request.args.get('page'), 1))
    per = 20
    where = ["q.has_answer=0", "length(q.stem)>10", "r.dup_of IS NULL"]
    args = []
    if grade:
        gcond, gargs = grade_cond(grade)
        if gcond:
            where.append(gcond)
            args += gargs
    if subject:
        where.append('r.subject=?')
        args.append(subject)
    after = request.args.get('after') or ''
    if not after and not request.args.get('from_start'):
        after = str(_gaps_cursor(grade, subject, dedupe) or '')
    if after:
        where.append('q.id>?')
        args.append(int(after))
    cond = ' AND '.join(where)
    if dedupe:
        base = ("SELECT MIN(q.id) id, substr(q.stem,1,40) k, COUNT(*) n FROM questions q "
                "JOIN resources r ON r.id=q.resource_id WHERE " + cond + " GROUP BY k")
        ck = ('cnt', cond, tuple(args))
        total = _gaps_cache_get(ck)
        if total is None:
            total = db.q1('SELECT COUNT(*) c FROM (' + base + ')', args)['c']
            _gaps_cache_put(ck, total)
        rk = ('rows1', cond, tuple(args), page)
        rows = _gaps_cache_get(rk)
        if rows is None:
            rows = db.qall('SELECT q.id,q.stem,q.qtype,r.name,r.grade,r.subject,r.id rid,g.n '
                           'FROM (' + base + ') g JOIN questions q ON q.id=g.id '
                           'JOIN resources r ON r.id=q.resource_id '
                           'ORDER BY q.id LIMIT ? OFFSET ?', args + [per, (page - 1) * per])
            _gaps_cache_put(rk, rows)
    else:
        ck = ('cnt2', cond, tuple(args))
        total = _gaps_cache_get(ck)
        if total is None:
            total = db.q1('SELECT COUNT(*) c FROM questions q JOIN resources r ON r.id=q.resource_id WHERE ' + cond, args)['c']
            _gaps_cache_put(ck, total)
        rk = ('rows2', cond, tuple(args), page)
        rows = _gaps_cache_get(rk)
        if rows is None:
            rows = db.qall('SELECT q.id,q.stem,q.qtype,r.name,r.grade,r.subject,r.id rid,1 n '
                           'FROM questions q JOIN resources r ON r.id=q.resource_id WHERE ' + cond + ' '
                           'ORDER BY q.id LIMIT ? OFFSET ?', args + [per, (page - 1) * per])
            _gaps_cache_put(rk, rows)
    gk = ('grp',)
    groups = _gaps_cache_get(gk)
    if groups is None:
        groups = db.qall("SELECT r.grade, r.subject, COUNT(*) c FROM questions q JOIN resources r ON r.id=q.resource_id "
                         "WHERE q.has_answer=0 AND length(q.stem)>10 AND r.dup_of IS NULL "
                         "GROUP BY r.grade, r.subject ORDER BY c DESC")
        _gaps_cache_put(gk, groups)
    grades = sorted({g['grade'] for g in groups if g['grade']})
    return render_template('gaps.html', u=u, rows=rows, total=total, page=page, per=per,
                           grade=grade, subject=subject, dedupe=dedupe, groups=groups, after=after,
                           grades=grades, pages=max(1, (total + per - 1) // per))


def _gaps_key(grade, subject, dedupe):
    return 'gaps_pos|%s|%s|%d' % (grade or '-', subject or '-', 1 if dedupe else 0)


def _gaps_cursor(grade, subject, dedupe):
    try:
        return int(db.get_setting(_gaps_key(grade, subject, dedupe), '0') or 0)
    except Exception:
        return 0


def _set_gaps_cursor(qid):
    q = db.q1('SELECT q.id, r.grade, r.subject FROM questions q JOIN resources r ON r.id=q.resource_id '
              'WHERE q.id=?', (qid,))
    if not q:
        return
    db.set_setting(_gaps_key(q['grade'], q['subject'], True), str(q['id']))
    db.set_setting(_gaps_key(q['grade'], q['subject'], False), str(q['id']))


@app.route('/teacher/gaps.csv')
@teacher_required
def teacher_gaps_csv():
    grade = request.args.get('grade', '')
    subject = request.args.get('subject', '')
    where = ["q.has_answer=0", "length(q.stem)>10", "r.dup_of IS NULL"]
    args = []
    if grade:
        gcond, gargs = grade_cond(grade)
        if gcond:
            where.append(gcond)
            args += gargs
    if subject:
        where.append('r.subject=?')
        args.append(subject)
    rows = db.qall('SELECT q.id, q.stem, q.qtype, r.name, r.grade, r.subject '
                   'FROM questions q JOIN resources r ON r.id=q.resource_id WHERE '
                   + ' AND '.join(where) + ' GROUP BY substr(q.stem,1,40) ORDER BY q.id LIMIT 3000', args)
    import csv, io
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['题号', '年级', '学科', '题型', '出处', '题干', '答案（请填写）'])
    for r in rows:
        w.writerow([r['id'], r['grade'], r['subject'], r['qtype'], r['name'],
                    (r['stem'] or '').replace('\n', ' ')[:160], ''])
    data = '\ufeff' + buf.getvalue()
    from flask import Response
    return Response(data, mimetype='text/csv; charset=utf-8',
                    headers={'Content-Disposition': 'attachment; filename=gaps.csv'})


@app.route('/paper/<int:rid>/parse', methods=['POST'])
@teacher_required
def paper_parse(rid):
    r = db.q1('SELECT parse_status, is_answer_key FROM resources WHERE id=?', (rid,))
    if r and r['is_answer_key']:
        flash('这卷已标为答案卷（整卷只有答案、没有题干），解析会把答案行当题目写进题库，已拦下。'
              '真要重解析，先把 resources.is_answer_key 清零。')
        return redirect(url_for('paper', rid=rid))
    if r and r['parse_status'] == 'notpaper':
        flash('这卷是答题卡，已标为「非试卷」，没有题目可解析。真要重试请先把 parse_status 改回 failed。')
        return redirect(url_for('paper', rid=rid))
    res = ingest.parse_one(rid, force=request.form.get('force') == '1')
    flash('解析完成：%s' % res.get('msg', ''))
    return redirect(url_for('paper', rid=rid))


@app.route('/paper/<int:rid>/answers', methods=['GET', 'POST'])
@teacher_required
def paper_answers(rid):
    """老师补录答案：手工批量填，或从同目录解析版抄"""
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r:
        abort(404)
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'copy':
            src = answer_fill.find_pair(rid)
            if not src:
                flash('没找到可配对的解析版/教师版文件，请手工填写。')
            else:
                w, left = answer_fill.copy_pair_answers(rid, src['id'])
                flash('已从《%s》抄录 %d 题答案，还剩 %d 题没有答案。' % (src['name'][:30], w, left))
        else:
            mapping = {}
            for k, v in request.form.items():
                if k.startswith('a_') and str(v).strip():
                    try:
                        mapping[int(k[2:])] = v
                    except ValueError:
                        continue
            for seq, v in answer_fill.parse_bulk(request.form.get('bulk') or '').items():
                mapping.setdefault(seq, v)
            overwrite = request.form.get('overwrite') == '1'
            w, left, invalid = answer_fill.apply_answers(rid, mapping, overwrite=overwrite)
            msg = '已录入 %d 题答案，还剩 %d 题没有答案。' % (w, left)
            if invalid:
                msg += '（第 %s 题的答案与题型不匹配，没写入）' % '、'.join(map(str, invalid[:6]))
            flash(msg)
        return redirect(url_for('paper', rid=rid))

    qs = db.qall('SELECT * FROM questions WHERE resource_id=? ORDER BY seq', (rid,))
    pair = answer_fill.find_pair(rid)
    return render_template('answers.html', u=current_user(), r=r, qs=qs, pair=pair)


# ---------------- 组卷 ----------------
def create_exam(user, kind, qs, title, stage, grade, subject, topics=''):
    if len(qs) > 45:
        qs = qs[:45]
    ids = [q['id'] for q in qs]
    total = round(sum(float(q['score']) for q in qs), 1)
    duration = max(15, int(round(len(qs) * 1.4)))
    q_scores = {str(q['id']): round(float(q['score']), 2) for q in qs}
    eid = db.execute(
        'INSERT INTO exams(user_id,kind,resource_id,title,stage,grade,subject,topics,question_ids,total_score,'
        'duration,created_at,status,q_scores) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
        (user['id'], kind, qs[0]['resource_id'] if kind == 'paper' else None, title, stage, grade, subject,
         topics, json.dumps(ids), total, duration, now_str(), 'ongoing', json.dumps(q_scores)))
    with db.db() as conn:
        for q in qs:
            conn.execute('INSERT OR IGNORE INTO answers(exam_id,question_id,seq,user_answer) VALUES(?,?,?,?)',
                         (eid, q['id'], q['seq'], ''))
    return eid


@app.route('/exam/start/paper/<int:rid>', methods=['POST'])
@login_required
def start_paper(rid):
    u = current_user()
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r:
        abort(404)
    if r['internal_only'] and u['role'] == 'student':
        flash('这份卷子暂不对外提供。')
        return redirect(url_for('library'))
    qs = db.qall('SELECT * FROM questions WHERE resource_id=? AND ' + ans_where('') + ' '
                 'AND COALESCE(opts_bad,0)=0 ORDER BY seq', (rid,))
    if not qs:
        # 重新解析整份卷是重活（PDF/OCR 可能几十秒），只让老师在开考时触发；
        # 学员点开考直接给提示，免得对着转圈等几分钟
        if u['role'] == 'teacher':
            res = ingest.parse_one(rid, force=True)
            qs = db.qall('SELECT * FROM questions WHERE resource_id=? AND ' + ans_where('') + ' '
                         'AND COALESCE(opts_bad,0)=0 ORDER BY seq', (rid,))
        if not qs:
            flash('这份试卷的答案多是图片或解析文字，暂时无法自动判分：建议下载原卷打印，或换一份含答案的选择/填空为主的卷子。')
            return redirect(url_for('paper', rid=rid))
    title = os.path.splitext(r['name'])[0]
    # 开考门槛 1 题（2026-12-05 由 3 降到 1）：只切出几道题的卷子也放开
    if not qs:
        flash('这份卷子没有带可判分答案的题目，换一份题多些的卷子，或下载原卷打印。')
        return redirect(url_for('paper', rid=rid))
    n_ok = len(qs)
    # 卷内题数与可判分题数不一致时说明一下，避免学生以为"卷子只有几道题"
    try:
        full_n = int(r['question_count'] or 0)
    except Exception:
        full_n = 0
    if full_n and n_ok < full_n:
        flash('这份卷子共 %d 题，其中 %d 题带了可判分的答案，已按这 %d 题出卷；'
              '其余题答案是图片或缺失，可在原卷 PDF 里看。' % (full_n, n_ok, n_ok))
    # 整本教辅/暑假作业这类超长卷按每 20 题一组拆开做，避免一次甩出 200+ 题
    _PS = 20
    groups = max(1, (n_ok + _PS - 1) // _PS)
    try:
        _g = int(request.form.get('group') or 0)
    except Exception:
        _g = 0
    if _g >= 1 and n_ok > _PS:
        _g = min(_g, groups)
        qs = qs[(_g - 1) * _PS: _g * _PS]
        title = '%s（第 %d/%d 组）' % (title, _g, groups)
    eid = create_exam(u, 'paper', qs, title, r['stage'], r['grade'], r['subject'], r['unit'] or '')
    return redirect(url_for('exam', eid=eid))


_BGS = {'v': None, 't': 0.0}


def best_grade_subject():
    """挑题库里题量最多的年级科目，作为老师的默认选项。
    全库 GROUP BY 要 0.6 秒，而结果只在批量入库后才会变——缓存 10 分钟。"""
    now = time.time()
    if _BGS['v'] and now - _BGS['t'] < 600:
        return _BGS['v']
    r = db.q1('SELECT r.grade g, r.subject s, COUNT(*) c FROM questions q JOIN resources r ON q.resource_id=r.id '
              'WHERE q.has_answer=1 AND r.dup_of IS NULL GROUP BY r.grade, r.subject ORDER BY c DESC LIMIT 1')
    val = (r['g'], r['s']) if r else ('七年级', '数学')
    _BGS['v'], _BGS['t'] = val, now
    return val


@app.route('/drill')
@login_required
def drill():
    u = current_user()
    bg, bs = best_grade_subject()
    tpl = None
    tpl_id = request.args.get('tpl')
    if tpl_id and str(tpl_id).isdigit():
        tpl = db.q1('SELECT * FROM paper_templates WHERE id=? AND user_id=?', (int(tpl_id), u['id']))
    tcfg = json_loads(tpl['config'], {}) if tpl else {}
    grade = (request.args.get('grade') or (tpl['grade'] if tpl else '')
             or (u['grade'] if u['role'] == 'student' else bg) or bg)
    subject = request.args.get('subject') or (tpl['subject'] if tpl else '') \
        or ((u['subjects'] or '').split(',')[0] if u['subjects'] else bs)
    topics = topic_options(grade, subject)
    stars0 = [int(x) for x in (tcfg.get('stars') or []) if str(x).isdigit()]
    fin0 = bool(tcfg.get('final_only'))
    cnt0 = int(tcfg.get('count') or 15)
    topic0 = tcfg.get('topic') or ''
    if topic0 and not any(t == topic0 for t, _ in topics):
        topic0 = ''
    tpls = [t for t in db.qall('SELECT * FROM paper_templates WHERE user_id=? ORDER BY id DESC LIMIT 20', (u['id'],))
            if (json_loads(t['config'], {}) or {}).get('mode') == 'drill']
    return render_template('drill.html', u=u, grades=config.GRADES, subjects=config.SUBJECTS,
                           grade=grade, subject=subject, topics=topics,
                           star_names=diffscore.STAR_CN, stars=stars0, final_only=fin0,
                           star_ok=diffscore.subj_scored(subject),
                           count=cnt0, topic_sel=topic0, tpls=tpls, tpl=tpl)


def topic_options(grade, subject):
    gcond, gargs = grade_cond(grade)
    rows = db.qall('SELECT q.points FROM questions q JOIN resources r ON q.resource_id=r.id '
                   'WHERE ' + (gcond or '1=0') +
                   ' AND r.subject=? AND q.has_answer=1 AND r.dup_of IS NULL LIMIT 8000',
                   tuple(gargs + [subject]))
    cnt = {}
    for r in rows:
        for t in json_loads(r['points'], []):
            t = t.strip()
            if 2 <= len(t) <= 16:
                cnt[t] = cnt.get(t, 0) + 1
    return sorted([(t, c) for t, c in cnt.items() if c >= 3], key=lambda x: -x[1])[:40]


def hard_topics(grade, subject):
    """只统计压轴题（is_final）的章节知识点，供压轴题按知识点选题用。
    grade 可能是「初中」这种学段，必须走 grade_cond 展开，否则查不到题。"""
    gcond, gargs = grade_cond(grade)
    rows = db.qall('SELECT q.points FROM questions q JOIN resources r ON q.resource_id=r.id '
                   'WHERE (' + (gcond or '1=0') + ') AND r.subject=? AND q.has_answer=1 AND r.dup_of IS NULL '
                   'AND q.is_final=1 AND q.pickable=1 LIMIT 8000', tuple(list(gargs) + [subject]))
    cnt = {}
    for r in rows:
        for t in json_loads(r['points'], []):
            t = t.strip()
            if 2 <= len(t) <= 16:
                cnt[t] = cnt.get(t, 0) + 1
    return sorted([(t, c) for t, c in cnt.items() if c >= 2], key=lambda x: -x[1])[:40]


def _drill_pick(uid, grade, subject, topic, n, stars=None, final_only=False):
    """专项训练抽题（D199）：守星级/压轴，抽不够按「压轴+星级 → 只保压轴 → 四五星 → 同年级其它知识点」
    逐级放开，同时避开最近 3 张草稿用过的题。返回 (questions, notes)。
    非数理化没有星级，这里直接按「不限难度」抽，别让降级链空转。"""
    if not diffscore.subj_scored(subject):
        stars, final_only = None, False
    ex = list(_recent_ids(uid, 3))
    got, notes = [], []

    def grab(need, st, fo, keep_topic):
        if need <= 0:
            return []
        seen = ex + [q['id'] for q in got]
        part = pick_questions(uid, grade, subject, topic if keep_topic else '', need, '',
                              strict=True, exclude_ids=seen, final_only=fo, stars=st)
        if len(part) < need:
            part += pick_questions(uid, grade, subject, topic if keep_topic else '', need - len(part), '',
                                   strict=False,
                                   exclude_ids=seen + [q['id'] for q in part], final_only=fo, stars=st)
        return part

    ladder = []
    if final_only:
        ladder = [(stars, True, '压轴'), (None, True, '压轴'), ([4, 5], False, '四五星难题')]
    elif stars:
        lo, hi = min(stars), max(stars)
        near = sorted(set(stars) | {max(1, lo - 1), min(5, hi + 1)})
        ladder = [(stars, False, '%s 星' % '/'.join(map(str, sorted(stars))))]
        if set(near) != set(stars):
            ladder.append((near, False, '%s 星' % '/'.join(map(str, near))))
    else:
        ladder = [(None, False, '')]
    first_lb = ladder[0][2] if ladder else ''
    for st, fo, lb in ladder:
        if len(got) >= n:
            break
        part = grab(n - len(got), st, fo, True)
        if part and (st != stars or fo != final_only):
            if lb == first_lb:
                notes.append('按「%s」只找到 %d 道（刚做过的不重复出），已补。' % (lb, len(part)))
            else:
                notes.append('「%s」不够，放宽到「%s」补了 %d 道。' % (first_lb, lb, len(part)))
        got += part
    if len(got) < n and topic:
        part = grab(n - len(got), stars if not notes else None,
                    final_only if not notes else False, False)
        if part:
            notes.append('「%s」的题不够，已补 %d 道同年级同科目其他知识点的题。' % (topic, len(part)))
        got += part
    if len(got) < n:
        notes.append('这个条件下只凑到 %d 道（题库里这类题不够，或刚做过的没重复出），'
                     '预览时可以先换几道，或把题量调小一点。' % len(got))
    return got[:n], notes


@app.route('/drill/template/save', methods=['POST'])
@login_required
def drill_tpl_save():
    """把专项训练当前设置存成「我的练型」（D199）。与组卷卷型共用一张表，靠 config.mode 区分。"""
    u = current_user()
    grade = request.form.get('grade') or ''
    subject = request.form.get('subject') or ''
    topic = (request.form.get('topic') or '').strip()
    try:
        count = max(1, min(60, _int(request.form.get('count'))))
    except Exception:
        count = 15
    stars = [int(s) for s in (request.form.getlist('stars') or []) if s.isdigit()]
    final_only = bool(request.form.get('only_final'))
    if final_only:
        stars = []
    cfg = {'mode': 'drill', 'topic': topic, 'count': count,
           'stars': stars, 'final_only': final_only, 'difficulty': ''}
    name = (request.form.get('tpl_name') or '').strip()
    if not name:
        tail = ('只出压轴' if final_only else
                ('%s 星' % '/'.join(map(str, stars)) if stars else '%d 题' % count))
        name = '%s%s · %s · %s' % (grade, subject, topic or '综合', tail)
    n = db.q1('SELECT COUNT(*) c FROM paper_templates WHERE user_id=?', (u['id'],))['c']
    if n >= 20:
        flash('「我的卷型 / 练型」最多存 20 个，先删掉几个不用的。')
        return redirect(url_for('drill', grade=grade, subject=subject))
    db.execute('INSERT INTO paper_templates(user_id,name,grade,subject,config,created_at) VALUES(?,?,?,?,?,?)',
               (u['id'], name[:40], grade, subject, json.dumps(cfg, ensure_ascii=False), now_str()))
    flash('已存成练型「%s」，下次在专项训练页点它就能带出这套设置。' % name)
    return redirect(url_for('drill', grade=grade, subject=subject))


@app.route('/exam/start/drill', methods=['POST'])
@login_required
def start_drill():
    """专项训练也先出草稿卷：预览、逐题换，确认后才真正开考"""
    u = current_user()
    grade = request.form.get('grade') or u['grade']
    subject = request.form.get('subject') or '数学'
    topic = request.form.get('topic') or ''
    n = max(1, min(60, _int(request.form.get('count'), 15)))
    diff = request.form.get('difficulty') or ''
    stars = [int(s) for s in (request.form.getlist('stars') or []) if s.isdigit()]
    final_only = bool(request.form.get('only_final'))
    if final_only:
        stars = []          # 与组卷同一套：只出压轴时不再叠星级，压轴本身就是四五星
    if not diffscore.subj_scored(subject):
        stars, final_only = [], False
    qs, notes = _drill_pick(u['id'], grade, subject, topic, n, stars, final_only)
    for nt in notes:
        flash(nt)
    if not qs:
        flash('题库里这个知识点还没有足够的题目，换个知识点或先预热题库试试。')
        return redirect(url_for('drill', grade=grade, subject=subject))
    title = '专项训练 · %s %s %s' % (grade, subject, topic or '综合')
    cfg = {'mode': 'drill', 'topic': topic, 'difficulty': diff,
           'stars': stars, 'final_only': final_only}
    did = db.execute(
        'INSERT INTO paper_drafts(user_id,title,grade,subject,config,question_ids,created_at) VALUES(?,?,?,?,?,?,?)',
        (u['id'], title[:60], grade, subject, json.dumps(cfg),
         json.dumps([r['id'] for r in qs]), now_str()))
    return redirect(url_for('practice_draft', did=did))


JUNK_WHERE = list(pick_rules.QUERY_WHERE)
# 题面级的十几条 LIKE 已物化成 questions.pickable（见 pick_rules.py + tools/build_pickable.py），
# 组卷查询只判断 pickable=1，2.6 万候选从 3.4 秒降到 0.3 秒级；internal_only 仍按资源实时判断。
# 改规则后必须重跑：python tools/build_pickable.py

# 学段开关：settings.pool_stages（默认「小学,初中」）。高中题不删不出池，只是不进组卷；
# 改成「小学,初中,高中」或「all」就回来。60 秒缓存，改完一分钟内生效，不用重启。
_POOL_STAGES = {'t': 0.0, 'v': None}


def pool_stages():
    now = time.time()
    if _POOL_STAGES['v'] is not None and now - _POOL_STAGES['t'] < 60:
        return _POOL_STAGES['v']
    v = pick_rules.parse_stages(db.get_setting('pool_stages', '小学,初中'))
    _POOL_STAGES['t'] = now
    _POOL_STAGES['v'] = v
    return v


def junk_where():
    """规则列表 + 当前学段条件；组装/抽题都走它"""
    w = list(JUNK_WHERE)
    s = pick_rules.stage_where(pool_stages())
    if s:
        w.append(s)
    return w


def live_gate_where(subject_expr='r.subject', include_stage=True, include_answer=True, qscore=True):
    """2026-12-29 组卷闸门收口：不只看历史 pickable，抽题时实时执行现行口径。
    包含：pickable=1、has_answer=1（可关）、当前 pick_rules.cond、无 active sev>=1 旗标、
    排除 manual_block/pool_block/重复卷/内部卷、学段、可选 qscore。"""
    return pool_gate.draw_where(
        'q', 'r', subject_expr=subject_expr,
        stages=pool_stages() if include_stage else None,
        include_answer=include_answer,
        qscore=(qscore and qscore_gate()))


def live_valid_ids(ids, subject=None):
    """对少量候选 id 复核完整现行闸门（含 pick_rules.cond），返回有效 id 集合。"""
    ids = [int(i) for i in (ids or []) if str(i).isdigit()]
    if not ids:
        return set()
    where = ['q.id IN (%s)' % ','.join('?' * len(ids))] + live_gate_where(include_stage=False)
    args = list(ids)
    if subject:
        where.append('r.subject=?')
        args.append(subject)
    rows = db.qall('SELECT q.id FROM questions q JOIN resources r ON r.id=q.resource_id WHERE '
                   + ' AND '.join(where), tuple(args))
    return set(r['id'] for r in rows)


# 组卷闸门：settings.noans_out_of_exam（默认 '1' = 无答案题不进批改卷/组卷）。
# 关掉后无答案题可以进卷，题面照旧标「待补答案」，批改时判 noanswer、不计分。
_NOANS_GATE = {'t': 0.0, 'v': None}


def noans_gate():
    now = time.time()
    if _NOANS_GATE['v'] is not None and now - _NOANS_GATE['t'] < 60:
        return _NOANS_GATE['v']
    v = str(db.get_setting('noans_out_of_exam', '1') or '1').strip().lower()
    on = v not in ('0', 'off', 'false', 'no')
    _NOANS_GATE['t'], _NOANS_GATE['v'] = now, on
    return on


def ans_where(alias='q'):
    """组卷 SQL 的答案闸门；闸门关掉时放开（返回恒真条件）。alias='' 用于不带表别名的查询"""
    cond = ('%s.has_answer=1' % alias) if alias else 'has_answer=1'
    return cond if noans_gate() else '1=1'


# 质量分闸门（P1-4）：settings.qscore_gate（默认 '0' 关闭，行为与改之前完全一致）。
# 打开后：D 级(<60)题不进正式卷，A/B/C 按分数加权抽题（A 优先、C 降权）。
# 用子查询而不是 JOIN，避免与 pick_by_kind 里的 INDEXED BY 冲突；question_quality.qid 是主键。
_QSCORE_GATE = {'t': 0.0, 'v': None}


def qscore_gate():
    now = time.time()
    if _QSCORE_GATE['v'] is not None and now - _QSCORE_GATE['t'] < 60:
        return _QSCORE_GATE['v']
    v = str(db.get_setting('qscore_gate', '0') or '0').strip().lower()
    on = v not in ('0', 'off', 'false', 'no')
    _QSCORE_GATE['t'], _QSCORE_GATE['v'] = now, on
    return on


def qscore_where(alias='q'):
    """D 级不入正式卷；没打分的题按 60 分（C 档下限）处理，不误杀。"""
    if not qscore_gate():
        return '1=1'
    return "COALESCE((SELECT score FROM question_quality WHERE qid=%s.id),60)>=60" % alias


def _qweight(score):
    """抽题权重：A 优先、B 次之、C 降权、D 不入正式卷。"""
    s = score or 60
    if s < 60:
        return 0.0
    if s >= 90:
        return 1.0
    if s >= 75:
        return 0.7
    return 0.3


def _weighted_sample(pairs, n):
    """按质量分加权、无放回抽样；pairs=[(qid, score)]。权重全 0 时退回均匀采样。"""
    ids = [i for i, _ in pairs]
    pool = [(i, _qweight(s)) for i, s in pairs]
    if sum(w for _, w in pool) <= 0:
        return random.sample(ids, min(n, len(ids)))
    out = []
    for _ in range(min(n, len(pool))):
        tot = sum(w for _, w in pool)
        if tot <= 0:
            break
        r = random.random() * tot
        acc, k = 0.0, 0
        for k, (_i, w) in enumerate(pool):
            acc += w
            if acc >= r:
                break
        out.append(pool.pop(k)[0])
    return out


def pick_questions(user_id, grade, subject, topic, n, difficulty='', exclude_exam_ids=None,
                   strict=True, exclude_ids=None, final_only=False, stars=None):
    if not diffscore.subj_scored(subject):
        stars, final_only = None, False      # 星级/压轴只对数理化生效
    # 去掉最近做过的同题
    recent = db.qall("SELECT question_id FROM answers a JOIN exams e ON a.exam_id=e.id "
                     "WHERE e.user_id=? AND e.id > (SELECT COALESCE(MAX(id)-3,0) FROM exams WHERE user_id=?)",
                     (user_id, user_id))
    recent_ids = set(r['question_id'] for r in recent)
    seen, out, skip = set(), [], set(int(x) for x in (exclude_ids or []))
    seen |= recent_ids

    def _query(use_topic, limit):
        gcond, gargs = grade_cond(grade)
        where = [gcond or '1=0', "r.subject=?", "q.stem NOT LIKE '（题干缺失%'"]
        if strict:
            where.append("(r.quality>=45 OR r.quality IS NULL)")
        where += pool_gate.draw_sql_light(
            'q', 'r', subject_expr='r.subject', stages=pool_stages(),
            include_answer=True, qscore=qscore_gate())
        args = list(gargs) + [subject]
        if use_topic and topic:
            where.append('q.points LIKE ?')
            args.append('%' + topic + '%')
        if difficulty:
            where.append('q.difficulty=?')
            args.append(difficulty)
        if final_only:
            where.append('q.is_final=1')
        if stars:
            where.append('q.diff_star IN (%s)' % ','.join('?' * len(stars)))
            args += sorted(stars)
        if skip or seen:
            ex = sorted(skip | seen)
            where.append('q.id NOT IN (%s)' % ','.join('?' * len(ex)))
            args += ex
        sql = ('SELECT q.* FROM questions q JOIN resources r ON q.resource_id=r.id WHERE '
               + ' AND '.join(where) + ' ORDER BY random() LIMIT ?')
        return db.qall(sql, tuple(args + [limit]))

    for attempt in range(4):
        limit = max(n * 4, n + len(skip) + 4)
        qs = _query(True, limit)
        if len(qs) < n and topic:
            # 放宽知识点限制（仍然执行完整组卷闸门）
            qs += _query(False, max(n * 2, n + len(skip) + 2))
        valid_ids = live_valid_ids([q['id'] for q in qs], subject=subject)
        added = 0
        for q in qs:
            if q['id'] in seen or q['id'] in skip:
                continue
            if q['id'] not in valid_ids:
                skip.add(q['id'])
                continue
            qd = dict(q)
            if pool_gate.question_ok(qd, subject=subject):
                seen.add(q['id'])
                out.append(qd)
                added += 1
                if len(out) >= n:
                    break
            else:
                skip.add(q['id'])
        if len(out) >= n or not added and not qs:
            break
        if len(out) >= n:
            break
    return out[:n]


# ---------------- 智能组卷（按中考题型配额，先预览再开考） ----------------
# ---------------- 年级筛选：支持「初中/高中/小学」学段聚合 ----------------
GRADE_GROUPS = {
    '小学': ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级'],
    '初中': ['七年级', '八年级', '九年级'],
    '高中': ['高一', '高二', '高三'],
}


def grade_cond(grade, alias='r'):
    """返回 (SQL 条件, 参数)。年级传「初中」这类学段时自动展开成三个年级。
    传空返回 (None, [])，由调用方决定是否放弃筛选。"""
    g = (grade or '').strip()
    gs = GRADE_GROUPS.get(g) or ([g] if g else [])
    if not gs:
        return None, []
    return '%s.grade IN (%s)' % (alias, ','.join('?' * len(gs))), gs


PAPER_KINDS = [('choice', '选择题'), ('fill', '填空题'), ('calc', '计算题'), ('solve', '解答题')]
PAPER_TYPES = [('whole', '综合卷'), ('unit', '单元卷'), ('mid', '期中卷'), ('final', '期末卷')]
MID_CH_MAX = 3   # 期中卷默认以前 3 章为界（初中数学/物理上下册多为 4~6 章）


def scope_plans(term, ptype, unit, edition='', uname=''):
    """由「册次 + 卷型 + 单元 + 教材版本」生成抽题范围的降级序列：精确范围 → 放宽 → 全库。
    返回 [(scope, 说明), ...]

    单元卷的「章号」在不同版本里指向不同内容（人教第3章＝一元一次方程，北师大第3章＝整式及其加减），
    而库里 chapter 与 edition 标注都不全，所以单元卷先用**章名匹配卷名**（如「整式的加减」），
    再退回章号，最后才放开。这样跨版本同名章内容一致，不会抽错内容。"""
    term = term if term in ('上', '下') else ''
    if ptype == 'unit':
        seq = []
        if uname:
            seq.append(({'term': '', 'name_like': uname}, '「%s」' % uname))
            # 有教材章名时不再按章号抽：新旧教材章号含义不同（人教新版第5章=一元一次方程，旧版第3章=一元一次方程），
            # 章号抽题会把内容抽错，直接落到同册次兜底
            seq.append(({'term': term, 'ch': None}, '同册次'))
        else:
            seq += [({'term': term, 'ch': (unit, unit)}, '第%d章' % unit),
                    ({'term': '', 'ch': (unit, unit)}, '第%d章（放宽册次）' % unit)]
    elif ptype == 'mid':
        seq = [({'term': term, 'ch': (1, MID_CH_MAX)}, '前%d章' % MID_CH_MAX),
               ({'term': '', 'ch': (1, MID_CH_MAX)}, '前%d章（放宽册次）' % MID_CH_MAX)]
    elif ptype == 'final':
        seq = [({'term': term, 'ch': None}, '整册')]
    else:
        seq = [({'term': term, 'ch': None}, '整册' if term else '不限')]
    seq += [({'term': term, 'ch': None}, '同册次'), ({'term': '', 'ch': None}, '全库')]
    # 选了版本：章号级别优先在该版本内抽，抽不到再放开版本；章名匹配始终排第一
    if edition:
        withv = [(dict(sc, edition=edition), lb + '·' + edition)
                 for sc, lb in seq if sc.get('ch') and not sc.get('name_like')]
        head = [x for x in seq if x[0].get('name_like')][:1]
        tail = [x for x in seq if not x[0].get('name_like')]
        seq = head + withv + tail
    plans, seen = [], set()
    for sc, label in seq:
        key = (sc.get('term') or '', sc.get('ch'), sc.get('edition') or '', sc.get('name_like') or '')
        if key in seen:
            continue
        seen.add(key)
        plans.append((sc, label))
    return plans


# ---------------- 教材单元目录（单元卷显示「第N章 章节名」） ----------------
_UNIT_CAT = {'t': 0.0, 'v': {}}


def unit_catalog():
    """读 data/unit_catalog.json（10 分钟缓存）。键：学科|版本|年级|册次|章号"""
    now = time.time()
    if _UNIT_CAT['v'] and now - _UNIT_CAT['t'] < 600:
        return _UNIT_CAT['v']
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'unit_catalog.json')
    try:
        with open(path, encoding='utf-8') as f:
            _UNIT_CAT['v'] = json.load(f)
    except Exception:
        _UNIT_CAT['v'] = {}
    _UNIT_CAT['t'] = now
    return _UNIT_CAT['v']


def units_for(grade, subject, edition='', term=''):
    """某年级学科（可限定版本、册次）下可选的单元，用于组卷页下拉。
    返回 [{'ch': 1, 'name': '有理数'}, ...]，按章号升序。"""
    cat = unit_catalog()
    want_ed = edition or ''
    want_term = term if term in ('上', '下') else ''
    out = {}
    for key, it in cat.items():
        p = key.split('|')
        if len(p) != 5:
            continue
        s, ed, g, t, ch = p[0], p[1], p[2], p[3], p[4]
        if s != subject or g != grade:
            continue
        if want_ed:
            if ed != want_ed:
                continue
        elif ed == '未标注':
            continue
        if want_term and t != want_term:
            continue
        try:
            chi = int(ch)
        except ValueError:
            continue
        if chi not in out:
            out[chi] = (it.get('title') or '', it.get('kind') or '章')
    return [{'ch': k, 'name': v[0], 'kind': v[1]} for k, v in sorted(out.items())]


def unit_name(grade, subject, edition, term, unit):
    """按教材目录取「第N章」的章名；取不到返回 ''（此时单元卷退回按章号抽题）。"""
    return unit_meta(grade, subject, edition, term, unit)[0]


def unit_meta(grade, subject, edition, term, unit):
    """返回 (章名, '章'|'单元')；取不到返回 ('', '章')。"""
    for u in units_for(grade, subject, edition, term):
        if u['ch'] == int(unit):
            return u['name'] or '', u.get('kind') or '章'
    return '', '章'


def editions_of(grade, subject):
    """题库里该年级学科实际有资源的教材版本（按资源数降序）。"""
    gcond, gargs = grade_cond(grade)
    rows = db.qall('SELECT r.edition ed, COUNT(*) n FROM resources r WHERE '
                   + (gcond or '1=0') + " AND r.subject=? AND r.edition IS NOT NULL AND r.edition<>'' "
                   "GROUP BY r.edition ORDER BY n DESC", tuple(list(gargs) + [subject]))
    return [r['ed'] for r in rows]
KIND_SCORE = {'choice': 3.0, 'fill': 3.0, 'calc': 5.0, 'solve': 8.0}


def _spec_kind_score(spec):
    """卷型里每个题型的每题标准分。老师把卷型默认题量改掉后，仍按这套卷型的标准分给分，
    不然化学选择题会从 1.5 分被算成 KIND_SCORE 的 3 分（D193）。"""
    if not spec:
        return {}
    agg = {}
    for sec in spec.get('sections') or []:
        a = agg.setdefault(sec['kind'], [0, 0.0])
        a[0] += sec['n']
        a[1] += sec['sum']
    return {k: round(v[1] / v[0], 2) for k, v in agg.items() if v[0]}
CALC_HINT = ("q.stem LIKE '%计算%' OR q.stem LIKE '%化简%' OR q.stem LIKE '%解方程%' "
             "OR q.stem LIKE '%解不等式%' OR q.stem LIKE '%解下列%' OR q.stem LIKE '%求值%'")
KIND_WHERE = {
    'choice': "q.qtype IN ('choice','multi')",
    'fill': "q.qtype IN ('fill','judge')",
    'calc': "q.qtype IN ('solve','proof') AND (" + CALC_HINT + ")",
    'solve': "q.qtype IN ('solve','proof') AND NOT (" + CALC_HINT + ")",
}


def qkind(q):
    """把库里的题型归到中考四类：选择 / 填空 / 计算 / 解答"""
    t = (q['qtype'] or '').strip()
    if t in ('choice', 'multi'):
        return 'choice'
    if t in ('fill', 'judge'):
        return 'fill'
    s = q['stem'] or ''
    if any(w in s for w in ('计算', '化简', '解方程', '解不等式', '解下列', '求值')):
        return 'calc'
    return 'solve'


_QMAX = {'v': 0, 't': 0.0}


def _qmax_id():
    """题目最大 id（缓存 10 分钟）——组卷按 id 窗口取样，避免每次全表 random()"""
    now = time.time()
    if not _QMAX['v'] or now - _QMAX['t'] > 600:
        row = db.q1('SELECT MAX(id) m FROM questions')
        _QMAX['v'] = (row['m'] if row else 0) or 1
        _QMAX['t'] = now
    return _QMAX['v']


_PICK_POOL = {}
_POOL_TTL = 900
_POOL_SIZE = 400
_POOL_SCAN = 8000


_KIND_SQL = ("CASE WHEN q.qtype IN ('choice','multi') THEN 'choice' "
             "WHEN q.qtype IN ('fill','judge') THEN 'fill' "
             "WHEN (q.stem LIKE '%计算%' OR q.stem LIKE '%化简%' OR q.stem LIKE '%解方程%' "
             "OR q.stem LIKE '%解不等式%' OR q.stem LIKE '%解下列%' OR q.stem LIKE '%求值%') THEN 'calc' "
             "ELSE 'solve' END")


def scope_terms(scope):
    """组卷范围 → (SQL 片段列表, 参数列表)。scope 形如
    {'term': '上'/'下'/'', 'ch': (lo, hi) 或 None, 'edition': '人教版' 或 '',
     'name_like': '整式的加减' 或 ''}"""
    out, args = [], []
    if not scope:
        return out, args
    t = (scope.get('term') or '').strip()
    if t in ('上', '下'):
        out.append('r.book_term=?')
        args.append(t)
    ed = (scope.get('edition') or '').strip()
    if ed:
        out.append('r.edition=?')
        args.append(ed)
    nm = (scope.get('name_like') or '').strip()
    if nm:
        out.append('r.name LIKE ?')
        args.append('%' + nm + '%')
    ch = scope.get('ch')
    if ch:
        out.append('r.chapter BETWEEN ? AND ?')
        args += [int(ch[0]), int(ch[1])]
    return out, args


def _pick_pool(grade, subject, kind, difficulty, topic, strict, scope=None, stars=None, final_only=False):
    """把 (年级,学科,严格度,册次范围) 的合格题号缓存 15 分钟，题型/难度/考点在内存里筛。
    一次查询 0.45 秒覆盖所有题型和考点组合；以前是按题型、考点各查一次，
    每种组合都要在 2.6 万候选上跑一遍 random()。"""
    sc_sql, sc_args = scope_terms(scope)
    key = (grade or '', subject or '', 1 if strict else 0,
           tuple(zip(sc_sql, sc_args)) if sc_args else (), noans_gate(), qscore_gate(),
           tuple(pool_stages()))
    now = time.time()
    hit = _PICK_POOL.get(key)
    if not (hit and now - hit[0] < _POOL_TTL):
        gcond, gargs = grade_cond(grade)
        where = [gcond or '1=0', "r.subject=?", "q.stem NOT LIKE '（题干缺失%'"]
        if strict:
            where.append("(r.quality>=45 OR r.quality IS NULL)")
        where += pool_gate.draw_sql_light(
            'q', 'r', subject_expr='r.subject', stages=pool_stages(),
            include_answer=True, qscore=qscore_gate())
        where += sc_sql
        rows = db.qall('SELECT q.id, q.difficulty, q.points, q.diff_star, q.is_final, '
                       'COALESCE((SELECT score FROM question_quality WHERE qid=q.id),60) qs, '
                       + _KIND_SQL + ' AS k '
                       'FROM questions q JOIN resources r ON r.id=q.resource_id WHERE '
                       + ' AND '.join(where), tuple(list(gargs) + [subject] + list(sc_args)))
        data = [(r['id'], r['k'], r['difficulty'] or '', r['points'] or '',
                 r['diff_star'] or 0, r['is_final'] or 0, r['qs'] or 60) for r in rows]
        if len(_PICK_POOL) > 40:
            _PICK_POOL.clear()
        _PICK_POOL[key] = (now, data)
        hit = _PICK_POOL[key]
    data = hit[1]
    want = kind if kind in ('choice', 'fill', 'calc', 'solve') else 'solve'
    pool = [(i, s) for i, k, d, p, sd, fi, s in data
            if k == want and (not difficulty or d == difficulty)
            and (not stars or sd in stars) and (not final_only or fi)
            and (not topic or topic in p)]
    if len(pool) > _POOL_SIZE:
        if qscore_gate():
            keep = set(_weighted_sample(pool, _POOL_SIZE))
            pool = [p for p in pool if p[0] in keep]
        else:
            pool = random.sample(pool, _POOL_SIZE)
    return pool


def pick_by_kind(grade, subject, kind, n, difficulty='', exclude=None, strict=True, topic='', scope=None,
                 sub=None, stars=None, final_only=False):
    """按题型抽题。strict=True 只要质量评级够的卷；不够时调用方用 strict=False 放宽（仍过 JUNK 过滤）。
    scope: 组卷范围 {'term':'上'/'下','ch':(lo,hi)}，只在该册次/单元范围内抽题。
    sub: 题型细分（物理 作图/实验/计算/科普）。指定时跳过缓存池直接查库，池里没这份标签。
    stars: 只要这些星级（题级五星难度，diff_star）；None/空 = 不限。
    final_only: 只出压轴题（is_final=1，按卷内分数排名前 1/6 判定）。
    星级与压轴只对数理化生效：语文/英语等学科的题没有星，条件对它们自动失效。"""
    if n <= 0:
        return []
    if not diffscore.subj_scored(subject):
        stars, final_only = None, False
    skip = set(exclude or [])
    stars = set(int(x) for x in stars) if stars else None

    def _once(skip_ids):
        if not sub:
            pool = [(i, s) for i, s in _pick_pool(grade, subject, kind, difficulty, topic, strict, scope,
                                                  stars, final_only) if i not in skip_ids]
            if len(pool) >= n:
                sel = (_weighted_sample(pool, n) if qscore_gate()
                       else random.sample([i for i, _ in pool], n))
                rows = db.qall('SELECT * FROM questions WHERE id IN (%s)'
                               % ','.join('?' * len(sel)), tuple(list(sel)))
                by_id = {r['id']: r for r in rows}
                out = [by_id[i] for i in sel if i in by_id]
                random.shuffle(out)
                return out

        gcond, gargs = grade_cond(grade)
        where = [gcond or '1=0', "r.subject=?", "q.stem NOT LIKE '（题干缺失%'",
                 KIND_WHERE.get(kind, KIND_WHERE['solve'])]
        if strict:
            where.append("(r.quality>=45 OR r.quality IS NULL)")
        args = list(gargs) + [subject]
        where += pool_gate.draw_sql_light(
            'q', 'r', subject_expr='r.subject', stages=pool_stages(),
            include_answer=True, qscore=qscore_gate())
        if topic:
            where.append('q.points LIKE ?')
            args.append('%' + topic + '%')
        if difficulty:
            where.append('q.difficulty=?')
            args.append(difficulty)
        if stars:
            where.append('q.diff_star IN (%s)' % ','.join('?' * len(stars)))
            args += sorted(stars)
        if final_only:
            where.append('q.is_final=1')
        if sub:
            where.append('q.sub=?')
            args.append(sub)
        sc_sql, sc_args = scope_terms(scope)
        where += sc_sql
        args += sc_args
        if skip_ids:
            where.append('q.id NOT IN (%s)' % ','.join('?' * len(skip_ids)))
            args += list(skip_ids)

        if sub:
            # 指定细分题型时走 sub 索引捞全族 id，Python 端随机抽样后批量回表；
            # 避免全表 ORDER BY random() 扫描（sub 族索引把扫描量限制在该细分段内）。
            idsql = ('SELECT q.id FROM questions q INDEXED BY idx_questions_sub '
                     'JOIN resources r ON r.id=q.resource_id WHERE ' + ' AND '.join(where))
            ids = [r['id'] for r in db.qall(idsql, tuple(args))]
            ids = [i for i in ids if i not in skip_ids]
            out = []
            if ids:
                take = random.sample(ids, min(n, len(ids)))
                rows = db.qall('SELECT * FROM questions WHERE id IN (%s)' % ','.join('?' * len(take)), take)
                by_id = {r['id']: r for r in rows}
                out = [by_id[i] for i in take if i in by_id]
            random.shuffle(out)
            return out

        base = ('SELECT q.* FROM questions q JOIN resources r ON r.id=q.resource_id WHERE '
                + ' AND '.join(where))
        # 随机窗口取样：比 ORDER BY random() 快几十倍，窗口小可保证不同人拿到的题不重样
        qmax = _qmax_id()
        span = max(3000, qmax // 40)
        out, seen = [], set()
        for _try in range(4):
            st = random.randint(1, max(1, qmax - span))
            rows = db.qall(base + ' AND q.id>=? AND q.id<? ORDER BY q.id LIMIT ?',
                           tuple(args + [st, st + span, n * 4]))
            for row in rows:
                if row['id'] in seen:
                    continue
                seen.add(row['id'])
                out.append(row)
            if len(out) >= n:
                break
        if len(out) < n:  # 窗口内题不够，退回全表随机兜底
            for row in db.qall(base + ' ORDER BY random() LIMIT ?', tuple(args + [n])):
                if row['id'] not in seen:
                    seen.add(row['id'])
                    out.append(row)
        out = out[:n]
        random.shuffle(out)
        return out

    # 2026-12-29：SQL 层已执行现行闸门，这里再按 pool_gate 的 Python 规则兜底
    # （纯图答案/页码页脚/分卷标记等），不合格的题记入 skip 后重抽，绝不静默放行。
    out, seen = [], set()
    for _attempt in range(4):
        rows = _once(skip | seen)
        if not rows:
            break
        valid_ids = live_valid_ids([row['id'] for row in rows], subject=subject)
        for row in rows:
            q = dict(row)
            if q['id'] in seen:
                continue
            if q['id'] not in valid_ids:
                skip.add(q['id'])
                continue
            if pool_gate.question_ok(q, subject=subject):
                seen.add(q['id'])
                out.append(q)
                if len(out) >= n:
                    break
            else:
                skip.add(q['id'])
        if len(out) >= n:
            break
    return out[:n]


def _mix_split(need, ratio):
    """把一段题量按「易:中:难」拆开。need 小的时候四舍五入会多出或少掉，
    统一用最后一位收尾，保证拆出来的总数一定等于 need。"""
    a, b, _c = ratio
    ne = int(need * a + 0.5)
    nm = int(need * b + 0.5)
    nh = need - ne - nm
    if nh < 0:
        nh = 0
        nm = max(0, need - ne)
    if ne > need:
        ne = need
        nm = nh = 0
    return [(ne, 'easy'), (nm, 'mid'), (nh, 'hard')]


# 难度配比：老教师的直觉是 7:2:1（易:中:难），档位映射到题级星级
MIXES = {'721': (0.7, 0.2, 0.1), '532': (0.5, 0.3, 0.2),
         '343': (0.3, 0.4, 0.3), '820': (0.8, 0.2, 0.0)}
MIX_STARS = {'easy': [1, 2], 'mid': [3], 'hard': [4, 5]}
MIX_CN = {'easy': '易', 'mid': '中', 'hard': '难'}


def _main_tag(q):
    """从一道题的 points 标签里挑一个「能用来找同类题」的考点。
    章节序号、单元名这种不是考点（01走进化学世界 / 五综合检测），跳过。"""
    for t in json_loads(q['points'], []) if q else []:
        t = (t or '').strip()
        if not (2 <= len(t) <= 12):
            continue
        if re.match(r'^[0-9〇一二三四五六七八九十]+\s*[章节]', t) or '综合检测' in t or '单元' in t:
            continue
        return t
    return ''


def _recent_ids(user_id, n=3):
    """最近 n 张草稿里用过的题。连着组两张同年级卷最容易撞题，
    学生手上一对就知道是同一张，所以新卷默认避开。"""
    out = set()
    for r in db.qall('SELECT question_ids FROM paper_drafts WHERE user_id=? ORDER BY id DESC LIMIT ?',
                     (user_id, n)):
        out.update(int(x) for x in json_loads(r['question_ids'], []) if str(x).isdigit())
    return out


@app.route('/practice/template/save', methods=['POST'])
@login_required
def practice_tpl_save():
    """把组卷页当前的题量/配比/星级存成「我的卷型」，下次一键复用（D198）。"""
    u = current_user()
    grade = request.form.get('grade') or ''
    subject = request.form.get('subject') or ''
    quota = {}
    for k, _label in PAPER_KINDS:
        try:
            quota[k] = max(0, min(30, _int(request.form.get(k))))
        except Exception:
            quota[k] = 0
    if sum(quota.values()) <= 0:
        flash('先填题量再存卷型，现在四种题型都是 0。')
        return redirect(url_for('practice_build', grade=grade, subject=subject))
    stars = [int(s) for s in (request.form.getlist('stars') or []) if s.isdigit()]
    mix = (request.form.get('mix') or '').strip()
    if mix not in MIXES:
        mix = ''
    if stars or request.form.get('only_final'):
        mix = ''       # 与组卷同一套互斥规则，存下来也不能自相矛盾
    cfg = {'quota': quota,
           'layout': ('exam' if (request.form.get('layout') or '') == 'exam' else 'free'),
           'mix': mix, 'stars': stars,
           'final_only': bool(request.form.get('only_final'))}
    name = (request.form.get('tpl_name') or '').strip()
    if not name:
        tail = ('配比 %s' % ':'.join(mix)) if mix else ('星 %s' % '/'.join(map(str, stars)) if stars
                                                       else '%d 题' % sum(quota.values()))
        name = '%s%s · %s' % (grade, subject, tail)
    n = db.q1('SELECT COUNT(*) c FROM paper_templates WHERE user_id=?', (u['id'],))['c']
    if n >= 20:
        flash('「我的卷型」最多存 20 个，先删掉几个不用的。')
        return redirect(url_for('practice_build', grade=grade, subject=subject))
    db.execute('INSERT INTO paper_templates(user_id,name,grade,subject,config,created_at) VALUES(?,?,?,?,?,?)',
               (u['id'], name[:40], grade, subject, json.dumps(cfg, ensure_ascii=False), now_str()))
    flash('已存成卷型「%s」，下次在组卷页点它就能带出这套设置。' % name)
    return redirect(url_for('practice_build', grade=grade, subject=subject))


@app.route('/practice/template/<int:tid>/del', methods=['POST'])
@login_required
def practice_tpl_del(tid):
    u = current_user()
    db.execute('DELETE FROM paper_templates WHERE id=? AND user_id=?', (tid, u['id']))
    flash('卷型已删除。')
    return redirect(url_for('practice_build'))


@app.route('/practice/build', methods=['GET', 'POST'])
@login_required
def practice_build():
    u = current_user()
    bg, bs = best_grade_subject()
    if request.method == 'GET':
        tpl = None
        tpl_id = request.args.get('tpl')
        if tpl_id and str(tpl_id).isdigit():
            tpl = db.q1('SELECT * FROM paper_templates WHERE id=? AND user_id=?', (int(tpl_id), u['id']))
        tpl_cfg = json_loads(tpl['config'], {}) if tpl else {}
        grade = (request.args.get('grade') or (tpl['grade'] if tpl else '')
                 or (u['grade'] if u['role'] == 'student' else bg) or bg)
        subject = request.args.get('subject') or (tpl['subject'] if tpl else '') or '数学'
        quota = {'choice': 10, 'fill': 6, 'calc': 2, 'solve': 7}
        # 有已核对的真卷结构（深圳中考），默认按卷型出题；没有就退回自由配题
        spec = paper_specs.for_paper(grade, subject)
        layout = 'exam' if spec else 'free'
        if spec:
            quota = dict({k: 0 for k, _ in PAPER_KINDS}, **spec['quota'])
        if tpl_cfg.get('quota'):
            quota = dict({k: 0 for k, _ in PAPER_KINDS}, **{k: int(tpl_cfg['quota'].get(k, 0) or 0)
                                                            for k, _ in PAPER_KINDS})
        if tpl_cfg.get('layout') in ('exam', 'free'):
            layout = tpl_cfg['layout'] if spec else 'free'
        mix0 = tpl_cfg.get('mix') if tpl_cfg.get('mix') in MIXES else ''
        stars0 = [int(x) for x in (tpl_cfg.get('stars') or []) if str(x).isdigit()]
        fin0 = bool(tpl_cfg.get('final_only'))
        # 卷型与「专项练型」共用一张表，靠 config.mode 区分，页面各看各的
        tpls = [t for t in db.qall('SELECT * FROM paper_templates WHERE user_id=? ORDER BY id DESC LIMIT 20', (u['id'],))
                if (json_loads(t['config'], {}) or {}).get('mode') != 'drill']
        drafts = []
        for d in db.qall('SELECT * FROM paper_drafts WHERE user_id=? ORDER BY id DESC LIMIT 8', (u['id'],)):
            d = dict(d)
            d['n'] = len(json_loads(d['question_ids'], []))
            drafts.append(d)
        eds = editions_of(grade, subject)
        unit_map = {ed: {t: units_for(grade, subject, ed, t) for t in ('上', '下', '')} for ed in eds}
        # 不限版本时章名会串版本，只给章号（名称留空）
        any_units = {}
        for t in ('上', '下', ''):
            km = {}
            for ed in eds:
                for u in units_for(grade, subject, ed, t):
                    km.setdefault(u['ch'], u['kind'])
            any_units[t] = [{'ch': c, 'name': '', 'kind': km[c]} for c in sorted(km)]
        return render_template('practice_build.html', u=u, grades=config.GRADES,
                               subjects=config.SUBJECTS, grade=grade, subject=subject,
                               star_ok=diffscore.subj_scored(subject),
                               quota=quota, kinds=PAPER_KINDS, score_map=KIND_SCORE, drafts=drafts,
                               paper_types=PAPER_TYPES, editions=eds,
                               spec=spec, layout=layout, kind_score=_spec_kind_score(spec),
                               star_names=diffscore.STAR_CN, stars=stars0, final_only=fin0, mix=mix0,
                               tpls=tpls, tpl=tpl,
                               unit_map=unit_map, any_units=any_units)
    grade = request.form.get('grade') or bg
    subject = request.form.get('subject') or '数学'
    difficulty = request.form.get('difficulty') or ''
    # 题级五星难度（diff_star）：多选，留空=不限；only_final=只出压轴
    stars = [s for s in (request.form.getlist('stars') or []) if s.isdigit()]
    final_only = bool(request.form.get('only_final'))
    edition = (request.form.get('edition') or '').strip()
    term = (request.form.get('term') or '').strip()
    if term not in ('上', '下'):
        term = ''
    ptype = (request.form.get('ptype') or 'whole').strip()
    if ptype not in dict(PAPER_TYPES):
        ptype = 'whole'
    try:
        unit = int(request.form.get('unit') or 1)
    except Exception:
        unit = 1
    unit = max(1, min(30, unit))
    uname, ukind = unit_meta(grade, subject, edition, term, unit) if ptype == 'unit' else ('', '章')
    plans = scope_plans(term, ptype, unit, edition, uname)
    layout = (request.form.get('layout') or '').strip()
    spec = paper_specs.for_paper(grade, subject)
    use_exam = bool(layout == 'exam' and spec)
    spec_score = _spec_kind_score(spec)
    quota = {k: 0 for k, _ in PAPER_KINDS}
    custom_qty = False
    if use_exam:
        quota.update(spec['quota'])
        # 卷型默认题量只是默认值，页面上可以直接改（D193）。改过就按填的数量抽，
        # 不再严格照模板分段；分值仍取这套卷型的每题标准分，不会把化学选择 1.5 分算成 3 分。
        for k, _label in PAPER_KINDS:
            raw = request.form.get(k)
            if raw is None or raw == '':
                continue
            try:
                iv = max(0, min(30, _int(raw)))
            except Exception:
                continue
            if iv != quota.get(k, 0):
                custom_qty = True
            quota[k] = iv
        if sum(quota.values()) <= 0:   # 全清空就退回卷型默认，免得出空卷
            quota.update(spec['quota'])
            custom_qty = False
    else:
        for k, _label in PAPER_KINDS:
            try:
                quota[k] = max(0, min(20, _int(request.form.get(k))))
            except Exception:
                quota[k] = 0
    if sum(quota.values()) <= 0:
        flash('请至少设置一种题型的数量。')
        return redirect(url_for('practice_build', grade=grade, subject=subject))
    # 最近 3 张草稿用过的题先占位排掉：连组两张卷撞七八道一样的，学生一对就穿帮
    recent = _recent_ids(u['id'], 3)
    own_used = set()      # 本卷自己已经抽中的题（判断「有没有放开避重」用）
    used, picked, shortage, relaxed, loose, raised = set(recent), [], [], [], [], []
    plan_scores = []
    # 卷型卷按模板逐段抽：物理的解答题拆成 作图/实验/计算/科普 四段，各段题数与分值都按真题
    if use_exam and not custom_qty:
        segs = []
        for sec in spec['sections']:
            label = dict(PAPER_KINDS).get(sec['kind'], '解答题')
            if sec.get('sub'):
                label += '·' + sec['sub']
            segs.append((sec['kind'], sec.get('sub'), sec['scores'], label))
    else:
        segs = [(k, None, None, label) for k, label in PAPER_KINDS if quota[k]]
    # 难度配比与「星级多选 / 只出压轴」互斥：配比是自动分档，星级是手工指定
    mix = (request.form.get('mix') or '').strip()
    if mix not in MIXES:
        mix = ''
    if stars or final_only:
        mix = ''
    if not diffscore.subj_scored(subject):
        # 非数理化没有星，配比分不出易中难（旧卷型里带过来的配比也一样作废）
        stars, final_only, mix = [], False, ''

    def _pull(k, sub, n, ssel, lb):
        """抽 n 道：精确范围 → 册次放宽 → 质量放宽 → 星级放宽，逐级兜底。"""
        out = []
        for idx, (sc, sclabel) in enumerate(plans):
            if len(out) >= n:
                break
            got = pick_by_kind(grade, subject, k, n - len(out), difficulty,
                               list(used) + [r['id'] for r in out], scope=sc, sub=sub,
                               stars=ssel, final_only=final_only)
            if got:
                out += got
                if idx > 0 and not sc.get('name_like'):
                    loose.append('%s×%d（%s）' % (lb, len(got), sclabel))
        if len(out) < n:  # 质量评级不够，放宽（仍过 junk 过滤）
            got = pick_by_kind(grade, subject, k, n - len(out), difficulty,
                               list(used) + [r['id'] for r in out], strict=False,
                               scope=plans[-1][0], sub=sub, stars=ssel, final_only=final_only)
            out += got
            if got:
                relaxed.append(lb)
        if len(out) < n and final_only and not ssel:
            # 「只出压轴」在选择题上抽不到（压轴定义限于解答/计算/填空），
            # 先按四五星补，再退到不限，别一下打回一星
            got = pick_by_kind(grade, subject, k, n - len(out), difficulty,
                               list(used) + [r['id'] for r in out], strict=False,
                               scope=plans[-1][0], sub=sub, stars=[4, 5])
            out += got
            if got:
                relaxed.append('%s（压轴不够，按四五星补）' % lb)
        if len(out) < n and (ssel or final_only):
            # 星级/压轴是加在质量之上的筛子，筛完不够就放开难度，否则老师点了五星直接组空卷
            got = pick_by_kind(grade, subject, k, n - len(out), difficulty,
                               list(used) + [r['id'] for r in out], strict=False,
                               scope=plans[-1][0], sub=sub)
            out += got
            if got:
                relaxed.append('%s（难度筛选后题不够，已放开星级）' % lb)
        if len(out) < n and used - own_used:
            # 最后一档：连「最近几张旧卷用过的题」也放开。宁可撞两道旧题，也不给老师一张缺题的卷
            own = [r['id'] for r in picked] + [r['id'] for r in out]
            got = pick_by_kind(grade, subject, k, n - len(out), difficulty,
                               own, strict=False, scope=plans[-1][0], sub=sub)
            out += got
            if got:
                relaxed.append('%s（避开旧卷后不够，放了 %d 道可能与旧卷重复）' % (lb, len(got)))
        return out

    mix_kinds = {}     # 哪些题型真正按配比分了档、各多少题（预览页算「目标」要用）
    for k, sub, ksc, label in segs:
        need = len(ksc) if ksc else quota[k]
        if not need:
            continue
        if mix and need >= 3:
            # 配比只在 3 题以上的段里生效：模板卷的解答题每类就 1 道，
            # 硬拆会把「压轴 1 道」变成「易 1 道」，反而毁了卷型
            rows = []
            mix_kinds[k] = mix_kinds.get(k, 0) + need
            for cnt, mkey in _mix_split(need, MIXES[mix]):
                if cnt <= 0:
                    continue
                got = _pull(k, sub, cnt, MIX_STARS[mkey], '%s·%s' % (label, MIX_CN[mkey]))
                rows += got
                if len(got) < cnt:
                    raised.append('%s 的%s档差 %d 道' % (label, MIX_CN[mkey], cnt - len(got)))
        else:
            rows = _pull(k, sub, need, stars, label)
        if len(rows) < need:
            shortage.append('%s差 %d 道' % (label, need - len(rows)))
        for j, r in enumerate(rows):
            used.add(r['id'])
            own_used.add(r['id'])
            picked.append(r)
            if ksc:
                # 卷型卷按模板逐题给分；某段抽少了就沿用该段最后一档分值
                plan_scores.append(float(ksc[j] if j < len(ksc) else ksc[-1]))
            else:
                # 自定义题量或自由配题：按本卷型该题型的标准分给分（没有卷型才回落 KIND_SCORE）
                plan_scores.append(float(spec_score.get(k) or KIND_SCORE.get(k, 5.0)))
    if not picked:
        flash('题库里这个年级科目还没有合格题目可组卷，换个年级/科目，或先到「题库·学员」里解析入库。')
        return redirect(url_for('practice_build', grade=grade, subject=subject))
    if use_exam:
        base_title = request.form.get('title') or ('%s · %s%s' % (spec['name'], grade, subject))
    else:
        base_title = request.form.get('title') or ('智能组卷 · %s%s' % (grade, subject))
    unit_label = ('第%d%s %s' % (unit, ukind, uname)).strip() if uname else ('第%d%s' % (unit, ukind))
    scope_label = '' if ptype == 'whole' and not term else '·'.join(
        [x for x in [edition, (term + '册') if term else '', dict(PAPER_TYPES).get(ptype, ''),
                     unit_label if ptype == 'unit' else ''] if x])
    title = ('%s · %s' % (base_title, scope_label)) if scope_label else base_title
    cfg = dict(quota)
    cfg.update({'term': term, 'ptype': ptype, 'edition': edition,
                'unit': (unit if ptype == 'unit' else 0), 'mode': 'paper',
                'layout': ('exam' if (use_exam and not custom_qty) else 'free'),
                'difficulty': difficulty})
    if stars or final_only:
        cfg['stars'] = sorted(int(s) for s in stars)
        cfg['final_only'] = final_only
    if mix:
        cfg['mix'] = mix
        cfg['mix_kinds'] = mix_kinds
    if use_exam:
        cfg.update({'spec': spec['name'], 'minutes': spec.get('minutes'), 'scores': plan_scores,
                    'target_total': (round(sum(plan_scores), 1) if custom_qty else spec['total'])})
        if custom_qty:
            cfg['custom'] = True   # 老师在卷型默认题量上改过
    did = db.execute(
        'INSERT INTO paper_drafts(user_id,title,grade,subject,config,question_ids,created_at) VALUES(?,?,?,?,?,?,?)',
        (u['id'], title[:60], grade, subject, json.dumps(cfg),
         json.dumps([r['id'] for r in picked]), now_str()))
    if shortage:
        flash('题库不足：' + '，'.join(shortage) + '。已按抽到的题成卷，可在预览页逐题替换。')
    if loose:
        flash('范围说明：以下题目超出「%s」的限定范围后补足（册次或单元标注不全）：%s' %
              (scope_label or '指定范围', '，'.join(loose)))
    if raised:
        flash('配比没配满：' + '，'.join(raised) + '（这些档位题库里不够，已用其他难度补足，实际配比会偏离）。')
    if relaxed:
        flash('说明：%s 里质量评级够的题不够，已补充未评级的题（都已过「有答案、题干完整、选项正常」过滤），组好后请过一眼。' % '、'.join(relaxed))
    return redirect(url_for('practice_draft', did=did))


_IMG_TAG_RE = re.compile(r'【(?:IMG|img|图)[^】]*】')


def _stem_text_len(q):
    """去掉图标记、去掉空白后的题干字数：识别「题干极简」的题"""
    s = _IMG_TAG_RE.sub('', q.get('stem') or '')
    return len(re.sub(r'\s', '', s))


def mark_short_stems(qs, limit=12, locate_pages=False):
    """短题干题打标，可选带上原卷页码。

    这类题题干常就一句「计算：」「口算。」，学生看不到具体算式。
    老师端据此一键跳到原卷页核对；学生端只给文字提示，不给整页，
    免得一页里别的题答案跟着露出来。
    定位要转 PDF、约 5 秒/卷，默认不在页面渲染里做，改由前端点击时异步调
    /qc/review/locate。
    """
    for q in qs:
        if _stem_text_len(q) >= limit:
            continue
        q['short_stem'] = 1
        if not locate_pages:
            q['orig_pages'] = []
            continue
        try:
            loc = review_kit.locate(q)
            q['orig_pages'] = (loc.get('pages') or [])[:1]
            q['orig_exact'] = bool(loc.get('exact'))
            q['orig_total'] = loc.get('total') or 0
            q['orig_pdf'] = bool(loc.get('pdf'))
        except Exception as e:
            print('[short] locate 失败 q=%s %s' % (q.get('id'), e))
            q['orig_pages'] = []
    return qs


def _load_draft(did, u):
    d = db.q1('SELECT * FROM paper_drafts WHERE id=?', (did,))
    if not d:
        abort(404)
    if d['user_id'] != u['id'] and u['role'] != 'teacher':
        abort(403)
    return d


def _fetch_questions_checked(ids):
    """按 id 取题并带资源/闸门状态，供草稿、考试校验与导出统一判定。"""
    ids = [int(i) for i in (ids or []) if str(i).isdigit()]
    if not ids:
        return {}
    rows = db.qall(
        'SELECT q.*, r.subject AS _subject, r.stage AS _stage, r.grade AS _grade, '
        'r.internal_only AS internal_only, r.dup_of AS dup_of, '
        'EXISTS(SELECT 1 FROM manual_block mb WHERE mb.qid=q.id) AS _manual, '
        'EXISTS(SELECT 1 FROM pool_block pb WHERE pb.rid=r.id AND COALESCE(pb.active,1)=1) AS _blocked, '
        'EXISTS(SELECT 1 FROM quality_flags qf WHERE qf.qid=q.id AND qf.active=1 '
        'AND COALESCE(qf.sev,0)>=1) AS _flagged '
        'FROM questions q JOIN resources r ON r.id=q.resource_id '
        'WHERE q.id IN (%s)' % ','.join('?' * len(ids)), tuple(ids))
    return {r['id']: dict(r) for r in rows}


def _draft_validator(q):
    return pool_gate.question_problems(q)


def _draft_questions(ids, mode='paper', scores=None, report=False):
    """返回当前有效题（题号连续、分值按原下标对齐、自动剔除缺失/出池/不合闸题）。
    report=True 时返回 (items, dropped)。"""
    ids = [int(i) for i in (ids or []) if str(i).isdigit()]
    qmap = _fetch_questions_checked(ids)
    items, dropped = paper_consistency.build_draft_items(
        ids, qmap, _draft_validator, scores=scores, mode=mode,
        kind_fn=qkind, kind_scores=KIND_SCORE, default_score=5.0)
    for q in items:
        q['kind'] = qkind(q)
        q['options_list'] = json_loads(q.get('options'), [])
        q['tag_list'] = json_loads(q.get('points'), [])
        q['kind_label'] = dict(PAPER_KINDS).get(q['kind'], '解答题')
        if q.get('sub'):
            q['kind_label'] += '·' + q['sub']
    if report:
        return items, dropped
    return items


def _clean_draft_payload(d, ids, cfg):
    """校验草稿题号；有失效题时返回 (清理后的 ids, cfg, dropped)，否则 dropped=[]。"""
    ids = [int(i) for i in (ids or []) if str(i).isdigit()]
    qmap = _fetch_questions_checked(ids)
    kept, dropped = paper_consistency.split_valid_ids(ids, qmap, _draft_validator)
    if not dropped:
        return ids, cfg, []
    new_ids = [qid for _idx, qid in kept]
    new_cfg = dict(cfg or {})
    if new_cfg.get('scores'):
        new_cfg['scores'] = paper_consistency.clean_scores([i for i, _q in kept], new_cfg['scores'])
    return new_ids, new_cfg, dropped


def _draft_scope(cfg, d):
    """由草稿配置还原抽题范围（册次/卷型/单元/版本），供「换一题」守原卷范围。"""
    term = (cfg.get('term') or '').strip()
    if term not in ('上', '下'):
        term = ''
    ptype = (cfg.get('ptype') or 'whole').strip()
    if ptype not in dict(PAPER_TYPES):
        ptype = 'whole'
    edition = (cfg.get('edition') or '').strip()
    try:
        unit = max(1, min(30, int(cfg.get('unit') or 1)))
    except Exception:
        unit = 1
    uname = ''
    if ptype == 'unit':
        uname, _k = unit_meta(d['grade'], d['subject'], edition, term, unit)
    plans = scope_plans(term, ptype, unit, edition, uname)
    return plans[0][0] if plans else None


@app.route('/practice/draft/<int:did>')
@login_required
def practice_draft(did):
    u = current_user()
    d = _load_draft(did, u)
    cfg = json_loads(d['config'], {}) or {}
    mode = cfg.get('mode') or 'paper'
    ids = json_loads(d['question_ids'], [])
    qs, dropped = _draft_questions(ids, mode, cfg.get('scores') or None, report=True)
    mark_short_stems(qs)
    total = round(sum(q['plan_score'] for q in qs), 1)
    stat = {}
    for q in qs:
        stat[q['kind_label']] = stat.get(q['kind_label'], 0) + 1
    # 卷面体检（D197）：老师不用从头翻到尾，先看这几行判断这张卷能不能发
    star_dist = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    tags = {}
    finals = 0
    JUNK_TAG = ('选择题', '填空题', '解答题', '计算题', '判断题', '多选题', '单选题',
                '综合题', '实验题', '简答题', '作图题')
    for q in qs:
        st = q.get('diff_star') or 0
        if st in star_dist:
            star_dist[st] += 1
        if q.get('is_final'):
            finals += 1
        for t in q.get('tag_list') or []:
            t = (t or '').strip()
            if 2 <= len(t) <= 16 and t not in JUNK_TAG:
                tags[t] = tags.get(t, 0) + 1
    mix_key = cfg.get('mix') or ''
    subj_ok = diffscore.subj_scored(d['subject'])
    check = {'star': star_dist, 'finals': finals, 'n_tags': len(tags),
             'top_tags': sorted(tags.items(), key=lambda x: -x[1])[:6],
             'star_ok': subj_ok,
             'mix': mix_key, 'no_star': (sum(1 for q in qs if not q.get('diff_star')) if subj_ok else 0)}
    mix_kinds = cfg.get('mix_kinds') or {}
    if mix_key in MIXES and mix_kinds and subj_ok:
        # 目标只算「真正按配比分了档的题型」：模板卷的解答题每类 1 道不走配比，
        # 把它们算进目标会让 7:2:1 显示成 10/3/1，永远达不成
        want = {'easy': 0, 'mid': 0, 'hard': 0}
        for kk, cnt in mix_kinds.items():
            for c, key in _mix_split(int(cnt), MIXES[mix_key]):
                want[key] += c
        have = {'easy': 0, 'mid': 0, 'hard': 0}
        for q in qs:
            if q['kind'] not in mix_kinds:
                continue
            st = q.get('diff_star') or 0
            if st <= 2:
                have['easy'] += 1
            elif st == 3:
                have['mid'] += 1
            elif st >= 4:
                have['hard'] += 1
        check['want'] = want
        check['have'] = have
        check['off'] = sum(abs(have[k] - want[k]) for k in have)
        check['mix_n'] = sum(mix_kinds.values())
        check['mix_out'] = len(qs) - check['mix_n']
    tgt = cfg.get('target_total')
    check['target'] = tgt
    check['diff_total'] = (round(total - float(tgt), 1) if tgt else None)
    return render_template('practice_preview.html', u=u, d=d, qs=qs, total=total,
                           stat=stat, order=[k for k, _ in PAPER_KINDS],
                           mode=mode, cfg=cfg, navon=mode, star_names=diffscore.STAR_CN,
                           check=check, mix_cn=MIX_CN, dropped=dropped,
                           dropped_n=len(dropped), orig_n=len(ids))


@app.route('/practice/draft/<int:did>/swap', methods=['POST'])
@login_required
def practice_swap(did):
    u = current_user()
    d = _load_draft(did, u)
    cfg = json_loads(d['config'], {}) or {}
    ids = json_loads(d['question_ids'], [])
    ids, cfg, dropped = _clean_draft_payload(d, ids, cfg)
    if dropped:
        db.execute('UPDATE paper_drafts SET question_ids=?, config=? WHERE id=?',
                   (json.dumps(ids), json.dumps(cfg, ensure_ascii=False), did))
        flash('本卷有 %d 道题已失效或已出池，已自动剔除并重算分值，请核对后再点「换一题」。' % len(dropped))
        return redirect(url_for('practice_draft', did=did))
    try:
        pos = _int(request.form.get('pos'))
    except Exception:
        pos = -1
    if not (0 <= pos < len(ids)):
        flash('换题位置不对。')
        return redirect(url_for('practice_draft', did=did))
    q = _fetch_questions_checked([ids[pos]]).get(ids[pos])
    if not q or not pool_gate.question_ok(q):
        flash('原题已失效或不在组卷池，请重新组卷。')
        return redirect(url_for('practice_draft', did=did))
    kind = qkind(q)
    topic = cfg.get('topic') or ''      # 专项训练：换题优先同知识点
    if not topic:
        # 智能组卷的卷子没有 topic，就从原题自身的考点标签里挑一个，
        # 否则换出来的题考点完全跑掉，整卷覆盖范围就散了
        topic = _main_tag(q)
    diff = cfg.get('difficulty') or ''
    # 换题也守这张卷的星级/压轴基调，否则点两次「换」整卷难度就跑偏了
    stars = cfg.get('stars') or []
    final_only = bool(cfg.get('final_only'))
    # 保留原卷的册次/单元/版本、物理细分题型、难度与星级；先严后宽逐级降级。
    scope = _draft_scope(cfg, d)
    sub = q.get('sub')
    tries = [
        dict(strict=True, topic=topic, scope=scope, sub=sub, stars=stars, final_only=final_only),
        dict(strict=False, topic=topic, scope=scope, sub=sub, stars=stars, final_only=final_only),
        dict(strict=False, topic=topic, scope=None, sub=sub, stars=stars, final_only=final_only),
    ]
    if final_only:
        tries.append(dict(strict=False, topic=topic, scope=scope, sub=sub, stars=[4, 5], final_only=False))
        tries.append(dict(strict=False, topic=topic, scope=None, sub=sub, stars=[4, 5], final_only=False))
    tries += [
        dict(strict=False, topic=topic, scope=None, sub=None, stars=stars, final_only=final_only),
        dict(strict=False, topic='', scope=None, sub=None, stars=None, final_only=False),
        dict(strict=False, topic='', scope=None, sub=None, stars=None, final_only=False, difficulty=''),
    ]
    rows = []
    for kw in tries:
        d_use = kw.pop('difficulty', diff)
        rows = pick_by_kind(d['grade'], d['subject'], kind, 1, d_use, ids, **kw)
        if rows:
            break
    if not rows:
        flash('同题型暂时没有别的题可换（可放宽到别的年级/科目，或减少题量）。')
        return redirect(url_for('practice_draft', did=did))
    new_id = rows[0]['id']
    ids[pos] = new_id
    db.execute('UPDATE paper_drafts SET question_ids=? WHERE id=?', (json.dumps(ids), did))
    flash('第 %d 题已换成 #%d。' % (pos + 1, new_id))
    return redirect(url_for('practice_draft', did=did))


@app.route('/practice/draft/<int:did>/confirm', methods=['POST'])
@login_required
def practice_confirm(did):
    u = current_user()
    d = _load_draft(did, u)
    cfg = json_loads(d['config'], {}) or {}
    mode = cfg.get('mode') or 'paper'
    ids = json_loads(d['question_ids'], [])
    ids, cfg, dropped = _clean_draft_payload(d, ids, cfg)
    if dropped:
        db.execute('UPDATE paper_drafts SET question_ids=?, config=? WHERE id=?',
                   (json.dumps(ids), json.dumps(cfg, ensure_ascii=False), did))
        flash('本卷有 %d 道题已失效或已出池，已自动剔除并重算分值，请核对预览后再确认开考。' % len(dropped))
        return redirect(url_for('practice_draft', did=did))
    qs = _draft_questions(ids, mode, cfg.get('scores') or None)
    if not qs:
        flash('这张卷里已经没有可用的题了，请重新组卷。')
        back = {'drill': 'drill', 'challenge': 'challenge'}.get(mode, 'practice_build')
        return redirect(url_for(back))
    stage = config.GRADE_STAGE.get(d['grade'], '')
    if mode in ('drill', 'challenge'):
        # 专项训练、压轴题都沿用题库原分值，不按题型覆盖
        topics = cfg.get('topic') or ('压轴题' if mode == 'challenge' else '')
        for q in qs:
            q['score'] = q['plan_score']
    else:
        topics = '智能组卷'
        if cfg.get('scores'):
            # 卷型卷按预览页看到的分值开考，不再套回题型默认分
            for q in qs:
                q['score'] = q['plan_score']
        else:
            for q in qs:
                q['score'] = KIND_SCORE.get(q['kind'], 5.0)
    eid = create_exam(db.q1('SELECT * FROM users WHERE id=?', (d['user_id'],)) or u,
                      'drill', qs, d['title'] or '练习卷', stage, d['grade'], d['subject'], topics)
    db.execute('DELETE FROM paper_drafts WHERE id=?', (did,))
    return redirect(url_for('exam', eid=eid))


@app.route('/practice/draft/<int:did>/del', methods=['POST'])
@login_required
def practice_del(did):
    u = current_user()
    d = _load_draft(did, u)
    cfg = json_loads(d['config'], {}) or {}
    mode = cfg.get('mode') or 'paper'
    db.execute('DELETE FROM paper_drafts WHERE id=?', (did,))
    # 2026-12-02：列表页的「放弃」走 fetch，当场删掉这一行、不整页跳转；其余情况照旧跳转
    if request.headers.get('X-Requested-With') == 'fetch':
        left = db.q1('SELECT COUNT(*) c FROM paper_drafts WHERE user_id=?', (u['id'],))['c']
        return jsonify({'ok': True, 'did': did, 'left': left})
    flash('这张草稿卷已放弃。')
    if mode == 'challenge':
        return redirect(url_for('challenge', grade=d['grade'], subject=d['subject']))
    if mode == 'drill':
        return redirect(url_for('drill', grade=d['grade'], subject=d['subject']))
    return redirect(url_for('practice_build'))


@app.after_request
def _no_store_draft_pages(resp):
    """草稿列表/预览页禁用缓存，避免放弃后回退或刷新仍看到已删的草稿"""
    p = request.path or ''
    if p.startswith('/practice/build') or p.startswith('/practice/draft/'):
        resp.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        resp.headers['Pragma'] = 'no-cache'
    return resp


# ---------------- 考试 ----------------
def _expire_stale_exams(uid=None):
    """超过 24 小时还没交的卷子置为已过期：否则成绩单里永远挂着「继续」，点进去只剩 0 秒。"""
    sql = ("UPDATE exams SET status='expired' WHERE status='ongoing' "
           "AND created_at < datetime('now','-1 day','localtime')")
    args = ()
    if uid:
        sql += ' AND user_id=?'
        args = (uid,)
    try:
        db.execute(sql, args)
    except Exception:
        pass


def _exam_scores(e):
    """卷面逐题分值 {题号: 分值}。老卷没有这份记录时返回空，仍按题库原分值走。"""
    raw = (e or {}).get('q_scores') if isinstance(e, dict) else None
    if not raw:
        return {}
    try:
        d = json.loads(raw)
    except Exception:
        return {}
    out = {}
    for k, v in (d or {}).items():
        try:
            out[int(k)] = float(v)
        except Exception:
            pass
    return out


@app.route('/exam/<int:eid>')
@login_required
def exam(eid):
    u = current_user()
    _expire_stale_exams(u['id'])
    e = db.q1('SELECT * FROM exams WHERE id=?', (eid,))
    if not e:
        abort(404)
    if e['user_id'] != u['id'] and u['role'] != 'teacher':
        abort(403)
    if e['status'] != 'ongoing':
        if e['status'] == 'expired':
            flash('这场考试已过期未交卷（超时自动关闭），可以在成绩单里重新组一张。')
        return redirect(url_for('result', eid=eid) if e['status'] == 'done' else url_for('history'))
    ids = json_loads(e['question_ids'], [])
    qs_checked, dropped = _qs_by_ids_checked(ids)
    if dropped:
        flash('本场考试有 %d 道题已失效或已不在组卷池，已从卷面剔除。' % len(dropped))
    smap = _exam_scores(e)
    qs = []
    for q in qs_checked:
        qid = q['id']
        if qid in smap:
            q['score'] = smap[qid]          # 卷面分值（按真题结构给的分）
        q['options_list'] = json_loads(q['options'], [])
        q['tag_list'] = json_loads(q['points'], [])
        qs.append(q)
    ans = {r['question_id']: r['user_answer'] for r in
           db.qall('SELECT question_id,user_answer FROM answers WHERE exam_id=?', (eid,))}
    started = datetime.datetime.strptime(e['created_at'], '%Y-%m-%d %H:%M:%S')
    left = int(e['duration'] * 60 - (datetime.datetime.now() - started).total_seconds())
    return render_template('exam.html', u=u, e=e, qs=qs, ans=ans, left=max(0, left),
                           readonly=(u['role'] == 'teacher' and e['user_id'] != u['id']))


def _qtype_map(answers):
    """按题目 id 批量取题型，用于判断客观题的空值要不要回写"""
    ids = []
    for k in (answers or {}).keys():
        try:
            ids.append(int(k))
        except Exception:
            pass
    if not ids:
        return {}
    return {r['id']: r['qtype'] for r in
            db.qall('SELECT id,qtype FROM questions WHERE id IN (%s)' % ','.join(map(str, ids)))}


@app.route('/api/exam/<int:eid>/save', methods=['POST'])
@login_required
def exam_save(eid):
    u = current_user()
    e = db.q1('SELECT * FROM exams WHERE id=?', (eid,))
    if not e:
        abort(404)
    if e['user_id'] != u['id']:
        abort(403)                       # 别人的卷子，一律拒绝
    if e['status'] != 'ongoing':
        return jsonify({'ok': False, 'msg': '这场考试已经交卷了'})
    data = request.get_json(silent=True) or {}
    answers = data.get('answers') or {}
    kinds = _qtype_map(answers)
    with db.db() as conn:
        for qid, val in answers.items():
            try:
                qid = int(qid)
            except Exception:
                continue
            v = str(val)[:3000]
            if not v.strip() and kinds.get(qid) in ('choice', 'multi', 'judge'):
                continue                 # 客观题空值不回写：页面没回显时别把已存答案清掉
            conn.execute('UPDATE answers SET user_answer=? WHERE exam_id=? AND question_id=?',
                         (v, eid, qid))
    return jsonify({'ok': True, 'saved': len(answers)})


@app.route('/exam/<int:eid>/submit', methods=['POST'])
@login_required
def exam_submit(eid):
    u = current_user()
    e = db.q1('SELECT * FROM exams WHERE id=?', (eid,))
    if not e:
        abort(404)
    if e['user_id'] != u['id']:
        abort(403)
    if e['status'] == 'done':
        return redirect(url_for('result', eid=eid))
    if e['status'] != 'ongoing':
        flash('这场考试已过期未交卷，不能再交；需要的话重新组一张。')
        return redirect(url_for('history'))
    data = request.get_json(silent=True) or {}
    sub_answers = data.get('answers') or {}
    kinds = _qtype_map(sub_answers)
    for qid, val in sub_answers.items():
        try:
            qid = int(qid)
        except Exception:
            continue
        v = str(val)[:3000]
        if not v.strip() and kinds.get(qid) in ('choice', 'multi', 'judge'):
            continue                     # 同上：客观题空值不覆盖
        db.execute('UPDATE answers SET user_answer=? WHERE exam_id=? AND question_id=?',
                   (v, eid, qid))

    ids = json_loads(e['question_ids'], [])
    qs = db.qall('SELECT * FROM questions WHERE id IN (%s)' % ','.join(map(str, ids)))
    qmap = {q['id']: q for q in qs}
    rows = db.qall('SELECT * FROM answers WHERE exam_id=?', (eid,))
    total_auto = 0.0
    pending = 0.0
    na_full = 0.0            # 题库缺答案题的分值，交卷后从满分剔除
    smap = _exam_scores(e)
    with db.db() as conn:
        for row in rows:
            q = qmap.get(row['question_id'])
            if not q:
                continue
            if row['question_id'] in smap:
                q['score'] = smap[row['question_id']]
            if q.get('opts_bad'):
                # 选项本身坏了：不自动判分，转人工（老师复核时改题即可）
                conn.execute('UPDATE answers SET verdict=?, auto_score=?, final_score=? WHERE id=?',
                             ('pending', 0.0, None, row['id']))
                pending += float(q['score'])
                continue
            verdict, score = grader.grade_question(q, row['user_answer'])
            conn.execute('UPDATE answers SET verdict=?, auto_score=?, final_score=?, score=? WHERE id=?',
                         (verdict, score, score, score, row['id']))
            total_auto += score
            if verdict == 'pending':
                pending += float(q['score'])
            elif verdict == 'noanswer':
                na_full += float(q['score'])
        conn.execute('UPDATE exams SET submitted_at=?, score=?, auto_score=?, pending_score=?, '
                     'total_score=CASE WHEN ?>0 THEN MAX(total_score-?,0) ELSE total_score END, '
                     'status=? WHERE id=?',
                     (now_str(), round(total_auto, 1), round(total_auto, 1), round(pending, 1),
                      na_full, na_full, 'done', eid))
    # 如果是老师布置的作业，交卷后自动标记完成并回填分数
    try:
        db.execute("UPDATE homework SET status='done', score=?, done_at=? WHERE exam_id=?",
                   (round(total_auto, 1), now_str(), eid))
    except Exception:
        pass
    return redirect(url_for('result', eid=eid))


@app.route('/result/<int:eid>')
@login_required
def result(eid):
    u = current_user()
    e = db.q1('SELECT * FROM exams WHERE id=?', (eid,))
    if not e:
        abort(404)
    if e['user_id'] != u['id'] and u['role'] != 'teacher':
        abort(403)
    if e['status'] != 'done':
        flash('这场考试还没交卷，交卷后才有成绩分析。')
        return redirect(url_for('exam', eid=eid) if e['status'] == 'ongoing' else url_for('history'))
    ids = json_loads(e['question_ids'], [])
    qs_checked, dropped = _qs_by_ids_checked(ids)
    if dropped:
        flash('本场考试有 %d 道题已失效或已不在组卷池，已从成绩页剔除。' % len(dropped))
    rows = {r['question_id']: r for r in db.qall('SELECT * FROM answers WHERE exam_id=?', (eid,))}
    smap = _exam_scores(e)
    items = []
    for q in qs_checked:
        qid = q['id']
        if qid in smap:
            q['score'] = smap[qid]
        r = rows.get(qid) or {}
        q['options_list'] = json_loads(q['options'], [])
        q['tag_list'] = json_loads(q['points'], [])
        q['render_stem'] = render_q(q['stem'], q['resource_id'])
        for i, o in enumerate(q['options_list']):
            q['render_options'] = q.get('render_options', []) + [(chr(65 + i), render_q(o, q['resource_id']))]
        items.append({'q': q, 'r': r, 'verdict': r.get('verdict') or 'blank',
                      'score': r.get('final_score') if r.get('final_score') is not None else (r.get('auto_score') or 0),
                      'user_answer': r.get('user_answer') or ''})
    pairs = [(it['q'], it['verdict'], it['score']) for it in items]
    tags = analyzer.tag_report(pairs)
    total_show = round(sum(float(it['q'].get('score') or 0) for it in items), 1) if dropped else (e['total_score'] or 0)
    e_show = dict(e)
    if dropped:
        e_show['total_score'] = total_show
    rate = (e['score'] / total_show) if total_show else 0
    lines, plan = analyzer.advice(tags, rate)
    subjects = [s for s in (e['subject'] or '').split(',') if s]
    weak_tags = [t['tag'] for t in tags if t['level'] in ('薄弱', '需巩固')][:3]
    sug = analyzer.suggest_resources(weak_tags, e['subject'], e['grade'])
    cand = db.q1('SELECT id,name,username,grade,subjects FROM users WHERE id=?', (e['user_id'],)) or {}
    return render_template('result.html', u=u, e=e_show, items=items, tags=tags, lines=lines, plan=plan,
                           sug=sug, weak_tags=weak_tags, rate=rate, cand=cand,
                           summary=grader.summarize_answers([(it['q'], it['verdict'], it['score']) for it in items]))


@app.route('/result/<int:eid>/review', methods=['POST'])
@teacher_required
def result_review(eid):
    e = db.q1('SELECT * FROM exams WHERE id=?', (eid,))
    if not e:
        abort(404)
    ids = json_loads(e['question_ids'], [])
    qmap = {q['id']: q for q in db.qall('SELECT * FROM questions WHERE id IN (%s)' % ','.join(map(str, ids)))}
    smap = _exam_scores(e)
    for qid, sc in smap.items():          # 复核改分上限按卷面分值，不按题库原分值
        if qid in qmap:
            qmap[qid]['score'] = sc
    rows = db.qall('SELECT * FROM answers WHERE exam_id=?', (eid,))
    total = 0.0
    with db.db() as conn:
        for r in rows:
            key = 'score_%d' % r['question_id']
            if key in request.form:
                try:
                    val = min(max(float(request.form[key]), 0), float(qmap[r['question_id']]['score']))
                except Exception:
                    val = r['final_score'] or 0
                conn.execute('UPDATE answers SET teacher_score=?, final_score=? WHERE id=?', (val, val, r['id']))
            fr = conn.execute('SELECT final_score FROM answers WHERE id=?', (r['id'],)).fetchone()
            total += float(fr[0] or 0)
        conn.execute('UPDATE exams SET score=?, up_over=1 WHERE id=?', (round(total, 1), eid))
    flash('复核分数已保存')
    return redirect(url_for('result', eid=eid))


@app.route('/exam/start/retry', methods=['POST'])
@login_required
def start_retry():
    u = current_user()
    ids = [int(x) for x in (request.form.get('qids') or '').split(',') if x.strip().isdigit()]
    if not ids:
        flash('没有可重做的题目')
        return redirect(url_for('mistakes'))
    qs = db.qall('SELECT * FROM questions WHERE id IN (%s)' % ','.join(map(str, ids)))
    qs.sort(key=lambda q: ids.index(q['id']))
    eid = create_exam(u, 'retry', qs, '错题重做 · %d题' % len(qs),
                      '', qs[0].get('grade', ''), '', '错题')
    return redirect(url_for('exam', eid=eid))


@app.route('/mistakes')
@login_required
def mistakes():
    u = current_user()
    items = recent_pairs(u['id'], limit=300)
    wrong = [(q, v, s) for q, v, s in items if v in ('wrong', 'partial', 'blank')]
    tags = analyzer.tag_report(wrong)
    total = float(len(wrong)) or 1.0
    for t in tags:
        t['share'] = t['n'] / total
    return render_template('mistakes.html', u=u, wrong=wrong[:80], tags=tags, total=len(wrong))


@app.route('/history')
@login_required
def history():
    u = current_user()
    _expire_stale_exams()          # 先把超 24 小时没交的卷子标成已过期，成绩单不再挂「继续」
    uid = request.args.get('uid', type=int)
    if u['role'] == 'teacher':
        # 老师：看单个学员（?uid=）或全班所有考生的成绩单与学情
        owner, all_view = None, False
        if uid:
            owner = db.q1("SELECT * FROM users WHERE id=? AND role='student'", (uid,))
            if not owner:
                abort(404)
        sql = ("SELECT e.*, u.name AS cand_name, u.username AS cand_username, u.grade AS cand_grade, "
               "u.id AS cand_id FROM exams e JOIN users u ON e.user_id=u.id WHERE ")
        if owner:
            exams = db.qall(sql + "e.user_id=? ORDER BY e.id DESC LIMIT 120", (owner['id'],))
            pairs = recent_pairs(owner['id'], limit=200)
        else:
            all_view = True
            exams = db.qall(sql + "u.role='student' ORDER BY e.id DESC LIMIT 150")
            pairs = recent_pairs_teacher(600)
        tags = analyzer.tag_report(pairs)
        return render_template('history.html', u=u, exams=exams, tags=tags, owner=owner, all_view=all_view)
    exams = db.qall('SELECT * FROM exams WHERE user_id=? ORDER BY id DESC LIMIT 60', (u['id'],))
    pairs = recent_pairs(u['id'], limit=200)
    tags = analyzer.tag_report(pairs)
    return render_template('history.html', u=u, exams=exams, tags=tags, owner=u, all_view=False)


# ---------------- 老师端 ----------------
@app.route('/teacher/review')
@teacher_required
def teacher_review():
    """待确认入库：新卷查重命中，等老师拍板（D165）"""
    page = max(1, _int(request.args.get('page'), 1))
    per = 20
    total = db.q1("SELECT COUNT(*) c FROM ingest_pending WHERE status='wait'")['c']
    pages = max(1, (total + per - 1) // per)
    rows = db.qall("SELECT rid,name,subject,stage,grade,category,nq,n_dup,status,created_at "
                   "FROM ingest_pending WHERE status='wait' ORDER BY created_at DESC LIMIT ? OFFSET ?",
                   (per, (page - 1) * per))
    done = db.qall("SELECT rid,name,nq,n_dup,status,decided_at FROM ingest_pending "
                   "WHERE status<>'wait' ORDER BY decided_at DESC LIMIT 20")
    return render_template('review.html', u=current_user(), rows=rows, page=page, pages=pages,
                           total=total, done=done)


@app.route('/teacher/review/<int:rid>')
@teacher_required
def teacher_review_one(rid):
    row = db.q1('SELECT * FROM ingest_pending WHERE rid=?', (rid,))
    if not row:
        flash('没有这条待确认记录')
        return redirect(url_for('teacher_review'))
    qs = json_loads(row['payload'], [])
    dups = json_loads(row['dup_detail'], [])
    by_seq = {}
    for q in qs:
        by_seq[str(q.get('seq'))] = q
    items = []
    for d in dups:
        q = by_seq.get(str(d.get('seq'))) or {}
        items.append({
            'seq': d.get('seq'), 'qtype': q.get('qtype'), 'stem': q.get('stem') or '',
            'options': q.get('options') or [], 'answer': q.get('answer') or '',
            'dup_qid': d.get('dup_qid'), 'dup_rid': d.get('dup_rid'), 'dup_stem': d.get('dup_stem') or '',
        })
    res = db.q1('SELECT * FROM resources WHERE id=?', (rid,)) or {}
    return render_template('review_one.html', u=current_user(), row=row, res=res,
                           items=items, nq=row['nq'] or len(qs))


@app.route('/teacher/review/<int:rid>/confirm', methods=['POST'])
@teacher_required
def teacher_review_confirm(rid):
    r = ingest.confirm_pending(rid)
    flash('已入库 %d 题（卷 %d）' % (r.get('count', 0), rid) if r.get('ok') else r.get('msg', '确认失败'))
    return redirect(url_for('teacher_review'))


@app.route('/teacher/review/<int:rid>/reject', methods=['POST'])
@teacher_required
def teacher_review_reject(rid):
    r = ingest.reject_pending(rid)
    flash('已放弃入库（卷 %d），不会再自动重跑' % rid if r.get('ok') else r.get('msg', '操作失败'))
    return redirect(url_for('teacher_review'))


@app.route('/teacher')
@teacher_required
def teacher():
    u = current_user()
    students = db.qall(
        """SELECT u.id,u.name,u.username,u.grade,u.subjects,u.last_login,u.disabled,u.disabled_at,
                  COUNT(e.id) exams, AVG(NULLIF(e.score,-1)) avg_score, MAX(e.score) best,
                  MAX(e.created_at) last_exam
           FROM users u LEFT JOIN exams e ON e.user_id=u.id AND e.status='done'
           WHERE u.role='student' GROUP BY u.id ORDER BY last_exam DESC""")
    pairs = recent_pairs_teacher()
    tags = analyzer.tag_report(pairs)[:12]
    bank = bank_stats()
    try:
        pending_review = db.q1("SELECT COUNT(*) c FROM ingest_pending WHERE status='wait'")['c']
    except Exception:
        pending_review = 0
    return render_template('teacher.html', u=u, students=students, tags=tags, bank=bank,
                           pending_review=pending_review, wl=warm_left(),
                           fill=fill_state(), st=ingest.stats(), warm=warm_status_dict(),
                           bk=backup_mod.info(), codes=_codes_stat(),
                           newips=_new_ip_alerts(),
                           logs=db.qall('SELECT * FROM parse_jobs ORDER BY id DESC LIMIT 10'))


def _new_ip_alerts(limit=8):
    """还没看过的"新 IP 首次登录"记录；表没建好也不影响老师页"""
    try:
        return db.qall("""SELECT l.id, l.ip, l.ua, l.ts, u.name, u.username, u.role, u.grade
                          FROM login_events l JOIN users u ON u.id=l.user_id
                          WHERE l.seen=0 ORDER BY l.id DESC LIMIT ?""", (limit,))
    except Exception:
        return []


@app.route('/teacher/newip-seen', methods=['POST'])
@teacher_required
def teacher_newip_seen():
    db.execute('UPDATE login_events SET seen=1 WHERE seen=0')
    flash('这几条登录提示已标记为看过')
    return redirect(url_for('teacher'))


def _codes_stat():
    """卡密通道统计；表还没建时返回 0，不影响老师页"""
    try:
        return redeem._code_stat()
    except Exception:
        return {'total': 0, 'unused': 0, 'used': 0}


def fill_state():
    return db.get_setting('fill_state', '')


def _pid_alive(pid):
    try:
        import psutil
        return psutil.pid_exists(int(pid))
    except Exception:
        return False


@app.route('/teacher/fill-answers', methods=['POST'])
@teacher_required
def teacher_fill_answers():
    """后台用同题答案回填无答案题"""
    import subprocess
    import sys
    pid = db.get_setting('fill_pid')
    if pid and _pid_alive(pid):
        flash('已经有一个回填任务在跑，等它跑完再来（看下面上次状态）')
        return redirect(url_for('teacher'))
    db.set_setting('fill_state', '排队中 ' + time.strftime('%H:%M'))
    log = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'fill.log'), 'w', encoding='utf-8')
    p = subprocess.Popen([sys.executable, 'fill_answers.py'], cwd=os.path.dirname(os.path.abspath(__file__)),
                         stdout=log, stderr=log)
    db.set_setting('fill_pid', str(p.pid))
    flash('已在后台回填答案，跑完刷新本页看可判分比例')
    return redirect(url_for('teacher'))


def recent_pairs_teacher(limit=400):
    # 只算真正交过卷的作答：未交卷的 answers 行 verdict 为空，混进来会把掌握度算成 0%
    rows = db.qall('SELECT q.*, a.verdict, a.final_score, a.auto_score FROM answers a '
                   'JOIN questions q ON a.question_id=q.id JOIN exams e ON a.exam_id=e.id '
                   "WHERE e.status='done' AND a.verdict IN ('right','wrong','partial','pending','blank') "
                   'ORDER BY a.id DESC LIMIT ?', (limit,))
    out = []
    for r in rows:
        r['tag_list'] = json_loads(r.get('points'), [])
        out.append((r, r['verdict'], r['final_score'] if r['final_score'] is not None else (r['auto_score'] or 0)))
    return out


@app.route('/teacher/student/<int:uid>/reset_pwd', methods=['POST'])
@teacher_required
def teacher_reset_pwd(uid):
    stu = db.q1("SELECT * FROM users WHERE id=? AND role='student'", (uid,))
    if not stu:
        flash('没有这个学员')
        return redirect(url_for('teacher'))
    pwd = (request.form.get('pwd') or '').strip()
    if not pwd:
        flash('请填写新密码')
        return redirect(url_for('teacher'))
    if len(pwd) < 6:
        flash('密码至少 6 位')
        return redirect(url_for('teacher'))
    db.execute('UPDATE users SET password_hash=? WHERE id=?', (generate_password_hash(pwd), uid))
    flash('已重置 %s（%s）的密码：%s —— 请让学生用新密码登录' % (stu['name'], stu['username'], pwd))
    return redirect(url_for('teacher'))


@app.route('/teacher/student/<int:uid>/disable', methods=['POST'])
@teacher_required
def teacher_disable_user(uid):
    """停用账号：登录被拒，已登录的下个请求就被踢出；成绩、答题、试卷全部保留"""
    stu = db.q1("SELECT * FROM users WHERE id=? AND role='student'", (uid,))
    if not stu:
        flash('没有这个学员')
        return redirect(url_for('teacher'))
    if stu['disabled']:
        flash('%s 已经是停用状态' % stu['name'])
        return redirect(url_for('teacher'))
    db.execute('UPDATE users SET disabled=1, disabled_at=? WHERE id=?', (now_str(), uid))
    flash('已停用 %s（%s）。他下次请求会被退出登录，之后无法再登录；成绩和记录都还在，随时可以恢复。'
          % (stu['name'], stu['username']))
    return redirect(url_for('teacher'))


@app.route('/teacher/student/<int:uid>/enable', methods=['POST'])
@teacher_required
def teacher_enable_user(uid):
    stu = db.q1("SELECT * FROM users WHERE id=? AND role='student'", (uid,))
    if not stu:
        flash('没有这个学员')
        return redirect(url_for('teacher'))
    db.execute('UPDATE users SET disabled=0, disabled_at=NULL WHERE id=?', (uid,))
    flash('已恢复 %s（%s），现在可以正常登录了' % (stu['name'], stu['username']))
    return redirect(url_for('teacher'))


@app.route('/teacher/warmup', methods=['POST'])
@teacher_required
def teacher_warmup():
    n = _int(request.form.get('n'), 200)
    mode = request.form.get('mode') or 'default'
    k = warm_status_dict()
    if k.get('running'):
        flash('已有解析任务在运行（%s / %s），请等它跑完。' % (k.get('done'), k.get('target')))
        return redirect(url_for('teacher'))
    import subprocess, sys
    log = open(os.path.join(config.DATA_DIR, 'warm_job.log'), 'a', encoding='utf-8')
    flags = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    subprocess.Popen([sys.executable, 'warm_job.py', mode, str(n)],
                     cwd=os.path.dirname(os.path.abspath(__file__)),
                     stdout=log, stderr=subprocess.STDOUT,
                     creationflags=flags, close_fds=True)
    db.set_setting('warm_running', '1')
    db.set_setting('warm_done', '0')
    db.set_setting('warm_target', str(n))
    db.set_setting('warm_heartbeat', str(time.time()))
    _WARM_LEFT.update(ts=0.0, data={})   # 剩余份数缓存作废，页面刷新时重算
    label = {'math_mid': '初中数学解析版', 'answer_docx': '全学科解析版'}.get(mode, '试卷')
    flash('已开始后台解析%s %d 份（独立进程，关掉服务也会继续跑）' % (label, n))
    return redirect(url_for('teacher'))


_WARM_LEFT = {'ts': 0.0, 'data': {}}
_WARM_DEFAULT_SQL = ("SELECT id FROM resources WHERE dup_of IS NULL AND is_exam=1 "
                     "AND parse_status IN ('pending','failed') AND ext IN ('.docx','.doc','.pdf')")


def warm_left(force=False):
    """各解析模式「还剩多少份」：按 ingest.MODES 的选卷 SQL 直接数，带 5 分钟缓存。
    页面上的按钮用这个数字当 n，点下去就把这一类剩下的全排进后台，不用再猜份数。"""
    now = time.time()
    if not force and _WARM_LEFT['data'] and now - _WARM_LEFT['ts'] < 300:
        return _WARM_LEFT['data']
    out = {}
    modes = ('math_mid', 'answer_docx', 'answer_all_docx', 'answer_all_doc',
             'stem_doc', 'stem_pdf_ans', 'stem_pdf_rest', 'all_doc')
    for mode in modes:
        sql = ingest.MODES.get(mode)
        if not sql:
            continue
        try:
            out[mode] = db.q1('SELECT COUNT(*) c FROM (' + sql + ')')['c']
        except Exception:
            out[mode] = 0
    try:
        out['default'] = db.q1('SELECT COUNT(*) c FROM (' + _WARM_DEFAULT_SQL + ')')['c']
    except Exception:
        out['default'] = 0
    _WARM_LEFT.update(ts=now, data=out)
    return out


_BANK_CACHE = {'ts': 0.0, 'data': {}}


def bank_stats(force=False):
    """题库口径统计：一次全表扫算出全部数字（原来是 4 条 COUNT，加起来 1.7 秒），缓存 60 秒。
    导入/删除题之后想立刻看到新数字，调 bank_stats(force=True) 或等一分钟。"""
    now = time.time()
    if not force and _BANK_CACHE['data'] and now - _BANK_CACHE['ts'] < 60:
        return _BANK_CACHE['data']
    row = db.q1("""SELECT COUNT(*) total,
                          SUM(CASE WHEN pickable=1 THEN 1 ELSE 0 END) pool,
                          SUM(CASE WHEN pickable=1 AND has_answer=1 THEN 1 ELSE 0 END) pool_gradable,
                          SUM(CASE WHEN pickable=1 AND COALESCE(has_answer,0)=0 THEN 1 ELSE 0 END) pool_noans,
                          SUM(CASE WHEN has_answer=1 AND COALESCE(opts_bad,0)=0
                                    AND COALESCE(cond_bad,0)=0 THEN 1 ELSE 0 END) gradable,
                          SUM(COALESCE(opts_bad,0)=1) opts_bad,
                          SUM(COALESCE(cond_bad,0)=1) cond_bad,
                          SUM(COALESCE(has_answer,0)=0) no_answer
                   FROM questions""")
    total = row['total'] or 0
    gradable = row['gradable'] or 0
    pool = row['pool'] or 0
    blocked = 0
    try:
        blocked = db.q1('SELECT COUNT(*) c FROM manual_block')['c']
    except Exception:
        pass
    data = {'total': total, 'gradable': gradable,
            'rate': round(100.0 * gradable / total, 1) if total else 0.0,
            'pool': pool, 'out_pool': max(0, total - pool),
            'pool_gradable': row['pool_gradable'] or 0,
            'pool_noans': row['pool_noans'] or 0,
            'pool_rate': round(100.0 * pool / total, 1) if total else 0.0,
            'manual_block': blocked,
            'out_by_rule': max(0, (row['no_answer'] or 0) - (row['pool_noans'] or 0)),
            'opts_bad': row['opts_bad'] or 0,
            'cond_bad': row['cond_bad'] or 0,
            'no_answer': row['no_answer'] or 0,
            'blank_docs': db.q1("SELECT COUNT(*) c FROM resources WHERE answer_count=0 AND question_count>0")['c']}
    _BANK_CACHE.update(ts=now, data=data)
    return data


def warm_status_dict():
    """优先读独立进程写进 settings 的进度，回落到进程内线程状态"""
    st = dict(ingest.WARM_STATE)
    try:
        g = {r['key']: r['value'] for r in db.qall(
            "SELECT key,value FROM settings WHERE key LIKE 'warm_%'")}
    except Exception:
        g = {}
    def num(k, d=0):
        try:
            return int(float(g.get(k, d)))
        except Exception:
            return d
    alive = (g.get('warm_running') == '1' and
             time.time() - float(g.get('warm_heartbeat', 0) or 0) < 180)
    if alive or g.get('warm_running') == '1':
        st.update(running=alive, done=num('warm_done'), target=num('warm_target'),
                  q_gain=num('warm_q_gain'), current=g.get('warm_current', ''),
                  mode=g.get('warm_mode', st.get('mode', '')),
                  started=g.get('warm_started', ''), finished=g.get('warm_finished', ''))
    return st


@app.route('/teacher/reindex', methods=['POST'])
@teacher_required
def teacher_reindex():
    import catalog
    st = catalog.build_catalog()
    flash('索引完成：%d 个文件，用时 %ss' % (st['files'], st['seconds']))
    return redirect(url_for('teacher'))


@app.route('/api/warmup/status')
def warmup_status():
    st = warm_status_dict()
    # 进度轮询只要 running/done/target，不必每 3 秒把整库统计重算一遍
    if request.args.get('stats') in ('1', 'all'):
        st['stats'] = ingest.stats()
    return jsonify(st)


@app.route('/api/topics')
@login_required
def api_topics():
    grade = request.args.get('grade') or ''
    subject = request.args.get('subject') or ''
    return jsonify([{'tag': t, 'n': c} for t, c in topic_options(grade, subject)])


# ---------------- 培训计划与费用 ----------------
@app.route('/plans')
@teacher_required
def plans():
    ps, sums = billing.plan_list()
    students = db.qall("SELECT id,name,grade,subjects FROM users WHERE role='student' ORDER BY name")
    return render_template('plans.html', u=current_user(), plans=ps, sums=sums, students=students,
                           stages=config.STAGES, prices=config.PRICES)


@app.route('/plan/new', methods=['POST'])
@teacher_required
def plan_new():
    sid = _int(request.form.get('student_id'), 0)
    if not sid:
        flash('请选择学员')
        return redirect(url_for('plans'))
    s = db.q1('SELECT * FROM users WHERE id=?', (sid,))
    grade = request.form.get('grade') or (s['grade'] if s else '') or ''
    stage = config.GRADE_STAGE.get(grade, '') or request.form.get('stage') or ''
    lessons = float(request.form.get('total_lessons') or 0)
    price = request.form.get('price') or config.PRICES.get(stage, 0)
    title = request.form.get('title') or ('%s%s培训' % (s['name'], request.form.get('subject') or ''))
    pid = billing.create_plan(sid, title, stage, grade, request.form.get('subject') or '',
                              lessons, price, request.form.get('start_date') or '', request.form.get('note') or '')
    flash('已建立培训计划：%s（%s，每次 %s 元）' % (title, stage, price))
    return redirect(url_for('plan_detail', pid=pid))


@app.route('/plan/<int:pid>', methods=['GET', 'POST'])
@teacher_required
def plan_detail(pid):
    p = db.q1('SELECT * FROM plans WHERE id=?', (pid,))
    if not p:
        abort(404)
    if request.method == 'POST':
        act = request.form.get('action')
        date = request.form.get('date') or ''
        note = request.form.get('note') or ''
        if act == 'lesson':
            hours = float(request.form.get('hours') or 2)
            billing.add_record(pid, 'lesson', date, hours, note=note)
            flash('已登记上课 %s 课时，应收 %s 元' % (hours, round(hours * p['price'], 2)))
            if request.form.get('pay_now') == '1':
                amt = float(request.form.get('pay_amount') or hours * p['price'])
                billing.add_record(pid, 'payment', date, amount=amt, note='上课同时收款')
                flash('同时登记收款 %s 元' % amt)
        elif act in ('payment', 'refund'):
            amt = float(request.form.get('amount') or 0)
            if amt > 0:
                billing.add_record(pid, act, date, amount=amt, note=note)
                flash('已登记%s %s 元' % ('收款' if act == 'payment' else '退费', amt))
        elif act == 'adjust':
            amt = float(request.form.get('amount') or 0)
            billing.add_record(pid, 'adjust', date, amount=amt, note=note or '手工调整')
            flash('已调整应收 %s 元' % amt)
        elif act == 'close':
            db.execute("UPDATE plans SET status=?, note=? WHERE id=?", ('closed', p['note'] or '', pid))
            flash('计划已结束')
        elif act == 'reopen':
            db.execute("UPDATE plans SET status=? WHERE id=?", ('active', pid))
            flash('计划已重新激活')
        elif act == 'attend':
            val = request.form.get('attend') or '参加'
            if val not in ('参加', '已完成', '未参加'):
                val = '参加'
            db.execute("UPDATE plans SET attend=?, status=? WHERE id=?",
                       (val, 'active' if val == '参加' else 'closed', pid))
            flash('已把「%s」的培训状态设为「%s」' % (p['title'], val))
        elif act == 'edit':
            title = (request.form.get('title') or '').strip() or p['title']
            subject = (request.form.get('subject') or '').strip() or (p['subject'] or '')
            grade = request.form.get('grade') or p['grade'] or ''
            stage = config.GRADE_STAGE.get(grade, '') or p['stage'] or ''
            try:
                lessons = float(request.form.get('total_lessons') or p['total_lessons'] or 0)
            except ValueError:
                lessons = float(p['total_lessons'] or 0)
            try:
                price = float(request.form.get('price') or p['price'] or 0)
            except ValueError:
                price = float(p['price'] or 0)
            start_date = request.form.get('start_date') or p['start_date'] or ''
            note = request.form.get('note') or ''
            db.execute("""UPDATE plans SET title=?, subject=?, grade=?, stage=?, total_lessons=?, price=?,
                          start_date=?, note=? WHERE id=?""",
                       (title, subject, grade, stage, lessons, price, start_date, note, pid))
            flash('计划已修改：%s（%s%s，共 %s 课时，每次 %s 元）' % (
                title, stage, (' ' + grade) if grade else '', lessons, price))
        elif act == 'delete':
            db.execute('DELETE FROM plan_records WHERE plan_id=?', (pid,))
            db.execute('DELETE FROM schedules WHERE plan_id=?', (pid,))
            db.execute('DELETE FROM plans WHERE id=?', (pid,))
            flash('已删除计划：%s（连同该计划的流水与排课）' % p['title'])
            return redirect(url_for('plans'))
        return redirect(url_for('plan_detail', pid=pid))
    p.update(billing.plan_totals(p))
    recs = db.qall('SELECT * FROM plan_records WHERE plan_id=? ORDER BY date DESC, id DESC', (pid,))
    s = db.q1('SELECT * FROM users WHERE id=?', (p['student_id'],))
    return render_template('plan_detail.html', u=current_user(), p=p, s=s, recs=recs,
                           sched=billing.plan_schedules(pid), week_names=billing.WEEK_NAMES,
                           today=datetime.date.today().strftime('%Y-%m-%d'))


@app.route('/myplan')
@login_required
def myplan():
    u = current_user()
    if u['role'] == 'teacher':
        return redirect(url_for('plans'))
    return render_template('myplan.html', u=u, plans=billing.student_plans(u['id']), prices=config.PRICES)


# ---------------- 每周排课日历 ----------------
@app.route('/plan/calendar')
@teacher_required
def plan_calendar():
    week = request.args.get('week') or ''
    mon, days = billing.week_schedule(week)
    plans = db.qall("""SELECT p.*, u.name uname FROM plans p JOIN users u ON p.student_id=u.id
                       WHERE p.status='active' ORDER BY u.name""")
    prev = (mon - datetime.timedelta(days=7)).isoformat()
    nxt = (mon + datetime.timedelta(days=7)).isoformat()
    total = sum(len(d['slots']) for d in days)
    total_hours = round(sum(float(s['hours'] or 0) for d in days for s in d['slots']), 1)
    pre_w = request.args.get('w') or ''
    pre_t = request.args.get('t') or ''
    per_student = {}
    for d in days:
        for s in d['slots']:
            per_student[s['uname']] = per_student.get(s['uname'], 0) + 1
    return render_template('calendar.html', u=current_user(), days=days, mon=mon.isoformat(),
                           week_end=(mon + datetime.timedelta(days=6)).isoformat(),
                           prev=prev, nxt=nxt, plans=plans, total=total, total_hours=total_hours,
                           per_student=per_student, pre_w=pre_w, pre_t=pre_t,
                           week_names=billing.WEEK_NAMES, today=datetime.date.today().isoformat())


@app.route('/plan/calendar/add', methods=['POST'])
@teacher_required
def plan_calendar_add():
    pid = _int(request.form.get('plan_id'), 0)
    weekdays = request.form.getlist('weekday') or [request.form.get('weekday') or '1']
    start_time = request.form.get('start_time') or '16:00'
    hours = float(request.form.get('hours') or 2)
    note = request.form.get('note') or ''
    start_week = request.form.get('start_week') or ''
    week = request.form.get('week') or ''
    if not pid:
        flash('先选学员的培训计划')
        return redirect(url_for('plan_calendar', week=week))
    n = 0
    for wd in weekdays:
        try:
            billing.add_schedule(pid, int(wd), start_time, hours, start_week, note)
            n += 1
        except Exception:
            continue
    flash('已排入 %d 个时段：%s 起每周 %s %s，每次 %s 课时' % (
        n, start_week or '本周', '、'.join(billing.WEEK_NAMES[int(x) - 1] for x in weekdays if str(x).isdigit()),
        start_time, hours))
    return redirect(url_for('plan_calendar', week=week))


@app.route('/plan/calendar/del', methods=['POST'])
@teacher_required
def plan_calendar_del():
    sid = _int(request.form.get('sid'), 0)
    week = request.form.get('week') or ''
    if sid:
        billing.del_schedule(sid)
        flash('已取消这个固定时段')
    return redirect(url_for('plan_calendar', week=week))


@app.route('/plan/calendar/done', methods=['POST'])
@teacher_required
def plan_calendar_done():
    sid = _int(request.form.get('sid'), 0)
    week = request.form.get('week') or ''
    s = db.q1('SELECT * FROM schedules WHERE id=?', (sid,))
    if not s:
        flash('没有这个排课时段')
        return redirect(url_for('plan_calendar', week=week))
    date = request.form.get('date') or datetime.date.today().isoformat()
    hours = float(request.form.get('hours') or s['hours'] or 2)
    billing.add_record(s['plan_id'], 'lesson', date, hours, note=s['note'] or '按排课登记')
    flash('已登记 %s 上课 %s 课时' % (date, hours))
    if request.form.get('pay_now') == '1':
        p = db.q1('SELECT price FROM plans WHERE id=?', (s['plan_id'],))
        amt = round(hours * float(p['price'] or 0), 2)
        billing.add_record(s['plan_id'], 'payment', date, amount=amt, note='上课同时收款')
        flash('同时登记收款 %s 元' % amt)
    return redirect(url_for('plan_calendar', week=week))


# ---------------- 计算训练 ----------------
# 初中计算模块：展示顺序按教材进度，识别顺序按关键词精确度（先专有词，后泛词）
CALC_MOD_ORDER = ['有理数', '整式化简求值', '一元一次方程', '一元一次不等式',
                  '多元一次方程组', '分式与分式方程', '二次根式', '一元二次方程',
                  '勾股定理', '综合提升']
CALC_MOD_RULES = [
    ('有理数', ('有理数',)),
    ('二次根式', ('二次根式', '根式')),
    ('分式与分式方程', ('分式',)),
    ('一元二次方程', ('一元二次方程',)),
    ('多元一次方程组', ('方程组',)),
    ('一元一次不等式', ('不等式',)),
    ('一元一次方程', ('一元一次方程',)),
    ('整式化简求值', ('整式的加减', '整式的乘除', '整式', '幂运算')),
    ('勾股定理', ('勾股定理',)),
]


def calc_module(name):
    for mod, keys in CALC_MOD_RULES:
        if any(k in name for k in keys):
            return mod
    return '综合提升'


@app.route('/calc')
@login_required
def calc():
    u = current_user()
    rows = db.qall("""SELECT id,name,stage,grade,ext,parse_status,question_count,answer_count,quality,dup_of
                      FROM resources WHERE is_calc=1 AND name NOT LIKE '%答案%'
                      ORDER BY CASE stage WHEN '小学' THEN 0 ELSE 1 END,
                               CASE grade WHEN '一年级' THEN 1 WHEN '二年级' THEN 2 WHEN '三年级' THEN 3
                                     WHEN '四年级' THEN 4 WHEN '五年级' THEN 5 WHEN '六年级' THEN 6
                                     WHEN '七年级' THEN 7 WHEN '八年级' THEN 8 WHEN '九年级' THEN 9 ELSE 99 END,
                               name""")
    # 与资料库里已有文件重复的条目：直接复用母本的题干/答案（同一份文件，不重复解析）
    need = [r['dup_of'] for r in rows if r['dup_of']]
    masters = {}
    if need:
        for m in db.qall("SELECT id,parse_status,question_count,answer_count,quality FROM resources WHERE id IN (%s)"
                         % ','.join(str(int(x)) for x in set(need))):
            masters[m['id']] = m
    # 同一份文件被登记了多行（不同目录 / 中外重复），只留“最能做”的那条
    best = {}
    for r in rows:
        m = masters.get(r['dup_of']) if r['dup_of'] else None
        item = dict(r)
        item['target'] = r['dup_of'] or r['id']
        if m:
            for k in ('parse_status', 'question_count', 'answer_count', 'quality'):
                item[k] = m[k]
        item['gradable'] = (item['answer_count'] or 0) >= 1
        item['groups'] = max(1, ((item['answer_count'] or 0) + 19) // 20)
        old = best.get(item['name'])
        if old is None or (item['answer_count'] or 0) > (old['answer_count'] or 0):
            best[item['name']] = item
    out = list(best.values())
    for x in out:
        x['module'] = calc_module(x['name'])
    primary = [x for x in out if x['stage'] == '小学']
    junior = [x for x in out if x['stage'] != '小学']
    primary.sort(key=lambda x: (x['grade'] or '通用', x['name']))
    # 初中按模块分组，模块内按资料名排序
    junior_groups = []
    for mod in CALC_MOD_ORDER:
        items = sorted([x for x in junior if x['module'] == mod], key=lambda x: x['name'])
        if not items:
            continue
        junior_groups.append({
            'name': mod,
            'items': items,
            'count': len(items),
            'ready': sum(1 for x in items if x['gradable']),
            'questions': sum((x['question_count'] or 0) for x in items),
        })
    junior_groups.sort(key=lambda g: CALC_MOD_ORDER.index(g['name']))
    # 待解析队列与上次解析结果（让“后台解析”按钮有明确反馈）
    row = db.q1("""SELECT COUNT(*) AS n FROM resources
                   WHERE dup_of IS NULL AND is_calc=1
                     AND parse_status IN ('pending','failed')""")
    calc_todo = row['n'] if row else 0
    cp = {r['key']: r['value'] for r in db.qall(
        "SELECT key,value FROM settings WHERE key LIKE 'cp_%'")}
    return render_template('calc.html', u=u, primary=primary, junior=junior,
                           junior_groups=junior_groups, calc_todo=calc_todo,
                           calc_last=cp.get('cp_finished', ''), calc_gain=cp.get('cp_gain', '0'),
                           calc_target=cp.get('cp_target', '0'),
                           ready=sum(1 for x in out if x['gradable']), total=len(out))


@app.route('/calc/parse', methods=['POST'])
@teacher_required
def calc_parse_start():
    import subprocess, sys
    k = warm_status_dict()
    if k.get('running'):
        flash('已有解析任务在运行（%s / %s），等它跑完再试。' % (k.get('done'), k.get('target')))
        return redirect(url_for('calc'))
    row = db.q1("""SELECT COUNT(*) AS n FROM resources
                   WHERE dup_of IS NULL AND is_calc=1
                     AND parse_status IN ('pending','failed')""")
    todo_n = row['n'] if row else 0
    if not todo_n:
        flash('没有待解析的计算资料：其余都已入库；若还有解析不出的，多为扫描版 PDF（无文字层，需要 OCR，当前不处理）。')
        return redirect(url_for('calc'))
    log = open(os.path.join(config.DATA_DIR, 'calc_parse.log'), 'a', encoding='utf-8')
    subprocess.Popen([sys.executable, 'calc_parse.py'], cwd=os.path.dirname(os.path.abspath(__file__)),
                     stdout=log, stderr=subprocess.STDOUT, creationflags=0x00000008 | 0x00000200, close_fds=True)
    db.set_setting('warm_running', '1')
    db.set_setting('warm_mode', 'calc')
    db.set_setting('warm_heartbeat', str(time.time()))
    flash('已开始后台解析计算训练资料（学生版+教师版自动配对抄答案），稍后刷新看结果。')
    return redirect(url_for('calc'))


# ---------------- 压轴题挑战 ----------------
@app.route('/challenge')
@login_required
def challenge():
    u = current_user()
    bg, bs = best_grade_subject()
    grade = request.args.get('grade') or (u['grade'] if u['role'] == 'student' else bg) or bg
    subject = request.args.get('subject') or ((u['subjects'] or '').split(',')[0] if u['subjects'] else bs)
    topic = request.args.get('topic') or ''
    avg = None
    if u['role'] == 'student':
        row = db.q1("""SELECT AVG(NULLIF(score,-1)) a, COUNT(*) n FROM exams
                       WHERE user_id=? AND status='done'""", (u['id'],))
        avg = round(row['a'], 1) if row and row['a'] is not None else None
    topics = hard_topics(grade, subject)
    if topic and topic not in [t for t, _ in topics]:
        topic = ''
    cond, args = '', []
    if topic:
        cond = " AND (q.points LIKE ? OR q.points LIKE ?)"
        args = ['%"' + topic + '"%', '%' + topic + '%']
    gc, ga = grade_cond(grade)
    hard = db.q1("""SELECT COUNT(*) n FROM questions q JOIN resources r ON q.resource_id=r.id
                    WHERE (""" + (gc or '1=0') + """) AND r.subject=? AND q.has_answer=1 AND r.dup_of IS NULL
                      AND q.is_final=1 AND q.pickable=1""" + cond, tuple(list(ga) + [subject] + args))['n']
    return render_template('challenge.html', u=u, grades=config.GRADES, subjects=config.SUBJECTS,
                           grade=grade, subject=subject, topic=topic, topics=topics,
                           star_ok=diffscore.subj_scored(subject),
                           avg=avg, hard=hard)


@app.route('/exam/start/challenge', methods=['POST'])
@login_required
def start_challenge():
    u = current_user()
    grade = request.form.get('grade') or u['grade']
    subject = request.form.get('subject') or '数学'
    topic = request.form.get('topic') or ''
    n = max(1, min(60, _int(request.form.get('count'), 10)))
    # 用题级压轴标记（卷内难度排前 1/6、题面有嚼头、有答案）挑，不再用按文件名猜的卷级「难」
    qs = pick_questions(u['id'], grade, subject, topic, n, '', final_only=True)
    seen = set(int(x['id']) for x in qs)
    relaxed = False

    def _fill(more):
        """按顺序补题，去重、够数就停；返回实际补进来的条数"""
        got = 0
        for x in more:
            if int(x['id']) in seen:
                continue
            seen.add(int(x['id']))
            qs.append(x)
            got += 1
            if len(qs) >= n:
                break
        return got

    if len(qs) < n:
        # 评级够的压轴题不够：先放宽评级补同知识点压轴
        if _fill(pick_questions(u['id'], grade, subject, topic, n - len(qs), '',
                                strict=False, exclude_ids=list(seen), final_only=True)):
            relaxed = True
    if len(qs) < 5:
        # 该知识点压轴本来就少：先用同一知识点的普通题补，再补四五星题
        extra = pick_questions(u['id'], grade, subject, topic, max(3, n - len(qs)), '') if topic else []
        extra += pick_questions(u['id'], grade, subject, '', n - len(qs), '', stars=[4, 5])
        _fill(extra)
    if len(qs) < n:
        # 还差：放开知识点，全册放宽评级补四五星
        if _fill(pick_questions(u['id'], grade, subject, '', n - len(qs), '',
                                strict=False, exclude_ids=list(seen), stars=[4, 5])):
            relaxed = True
    if not qs:
        flash('这个年级科目的压轴题还不够，换个年级、科目或知识点试试。')
        return redirect(url_for('challenge', grade=grade, subject=subject, topic=topic))
    if relaxed and len(qs) >= n:
        flash('压轴题不够，已用四五星题补足（都已过「有答案、题干完整」过滤），预览时看着不合适就换掉。')
    title = '压轴题挑战 · %s %s%s' % (grade, subject, (' · ' + topic) if topic else '')
    # 同样先出草稿卷：预览、逐题换，确认后才真正开考
    cfg = {'mode': 'challenge', 'topic': topic, 'final_only': True}
    did = db.execute(
        'INSERT INTO paper_drafts(user_id,title,grade,subject,config,question_ids,created_at) VALUES(?,?,?,?,?,?,?)',
        (u['id'], title[:60], grade, subject, json.dumps(cfg),
         json.dumps([r['id'] for r in qs]), now_str()))
    return redirect(url_for('practice_draft', did=did))


# ---------------- 知识点地图 ----------------
@app.route('/topics')
@login_required
def topics():
    u = current_user()
    bg, bs = best_grade_subject()
    grade = request.args.get('grade') or (u['grade'] if u['role'] == 'student' else bg) or bg
    subject = request.args.get('subject') or ((u['subjects'] or '').split(',')[0] if u['subjects'] else bs)
    kw = (request.args.get('kw') or '').strip()[:30]
    avail = dict(topic_options(grade, subject))
    stats = {}
    if u['role'] == 'student':
        rows = db.qall("""SELECT q.points, a.verdict, a.score, q.score qs FROM answers a
                          JOIN questions q ON a.question_id=q.id JOIN exams e ON a.exam_id=e.id
                          JOIN resources r ON q.resource_id=r.id
                          WHERE e.user_id=? AND e.status='done' AND r.grade=? AND r.subject=?""",
                       (u['id'], grade, subject))
        for r in rows:
            for t in json_loads(r['points'], []):
                st = stats.setdefault(t, {'n': 0, 'ok': 0})
                st['n'] += 1
                full = r['qs'] or 1
                if r['verdict'] == 'right' or (r['score'] or 0) >= full - 0.01:
                    st['ok'] += 1
    cards = []
    for t, cnt in avail.items():
        if kw and kw not in t:
            continue
        st = stats.get(t)
        rate = round(100.0 * st['ok'] / st['n']) if st and st['n'] else None
        cards.append({'tag': t, 'n': cnt, 'mine': st['n'] if st else 0, 'rate': rate})
    cards.sort(key=lambda c: (c['rate'] is None, c['rate'] if c['rate'] is not None else 0, -c['n']))
    weak = [c for c in cards if c['rate'] is not None and c['rate'] < 60]
    return render_template('topics.html', u=u, grades=config.GRADES, subjects=config.SUBJECTS,
                           grade=grade, subject=subject, kw=kw, cards=cards, weak=weak[:8])


# ---------------- 文件 ----------------
_MEDIA_PREFIX_RE = re.compile(r'^(?:p|g|fix_)(\d{1,7})_')


def _media_resolve(rid, fn):
    """在 media/<rid>/ 下找文件；找不到时回退到文件名里的数字前缀目录。

    背景（D160）：同一份试卷的 docx / pdf 两个版本，图只切在一版目录下，
    另一版的题却引用了它（全库 1,412 张图 / 367 题 / 291 卷）。
    这些图真实存在，只是前缀指向姊妹卷目录，原先一律 404 破图。
    返回绝对路径，找不到返回 None。路径穿越防护沿用原逻辑。
    """
    cands = [str(rid)]
    m = _MEDIA_PREFIX_RE.match(os.path.basename(fn))
    if m and m.group(1) != str(rid):
        cands.append(m.group(1))
    for r in cands:
        base = os.path.realpath(os.path.join(config.MEDIA_DIR, r))
        target = os.path.realpath(os.path.join(base, fn))
        if target != base and not target.startswith(base + os.sep):
            continue
        if os.path.isfile(target):
            return target
    return None


@app.route('/media/<int:rid>/<path:fn>')
@login_required
def media(rid, fn):
    """题目里的图片/附件。必须登录，且只能取该资源目录内的文件（防 ../ 穿越）"""
    target = _media_resolve(rid, fn)
    if not target:
        abort(404)
    resp = send_file(target, conditional=True)
    ext = os.path.splitext(target)[1].lower()
    if ext in ('.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg'):
        # 题目图按「资源目录 + 文件名」寻址，内容稳定：长缓存 + 条件请求兜住偶发替换
        resp.headers['Cache-Control'] = 'public, max-age=604800, immutable'
    else:
        # 附件类（pdf/doc/wmf 等）可能被教研替换，短缓存即可
        resp.headers['Cache-Control'] = 'private, max-age=3600'
    return resp


@app.route('/download/<int:rid>')
@login_required
def download(rid):
    u = current_user()
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r or not os.path.exists(r['path']):
        abort(404)
    if r['internal_only'] and u['role'] == 'student':
        abort(404)
    # 原卷下载与导出 Word 一个口径：学员要老师开通（approved=1）。在线做题不受这条限制
    if u['role'] != 'teacher' and not u.get('approved'):
        flash('下载原卷要老师在「账号审核」里开通这个账号，开通后就能下载；在线做题现在就能用。')
        return redirect(request.referrer or url_for('index'))
    return send_file(r['path'], as_attachment=True, download_name=r['name'])


@app.errorhandler(403)
def forbidden(e):
    return render_template('error.html', code=403, msg='没有权限访问这个页面'), 403


@app.errorhandler(404)
def notfound(e):
    return render_template('error.html', code=404, msg='页面不存在'), 404


def seed_teacher():
    if not db.q1('SELECT id FROM users WHERE username=?', ('teacher',)):
        init_pw = os.environ.get('NETCLASS_TEACHER_PASSWORD')
        if not init_pw:
            init_pw = secrets.token_urlsafe(12)
            print('未设置 NETCLASS_TEACHER_PASSWORD，本次随机生成教师初始口令：%s（请立即保存并登录后修改）' % init_pw)
        db.execute('INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at) VALUES(?,?,?,?,?,?,?)',
                   ('teacher', generate_password_hash(init_pw), '金老师', 'teacher', '', '',
                    now_str()))
        print('已创建老师账号 teacher（初始口令见上方打印；可用 NETCLASS_TEACHER_PASSWORD 覆盖）')


def bootstrap():
    db.init_db()
    seed_teacher()
    if not db.q1('SELECT id FROM resources LIMIT 1'):
        print('首次运行：正在扫描资料库 D:\\资料库 ...')
        import catalog
        print(catalog.build_catalog())


# ---------------- 导出可打印试卷（Word） ----------------
import export_doc
import backup as backup_mod


def _export_blocked(u, back):
    """导出 Word 要老师开通（approved=1），老师不受限；被挡时 flash + 跳回去"""
    if u['role'] == 'teacher' or u.get('approved'):
        return None
    flash('导出 Word 需要老师在「账号审核」里开通这个账号，开通后即可下载。')
    return redirect(back)


def _qs_by_ids_checked(ids):
    """按当前组卷闸门校验题号：缺失/出池/不合闸题明确剔除并返回 dropped。"""
    ids = [int(i) for i in (ids or []) if str(i).isdigit()]
    qmap = _fetch_questions_checked(ids)
    kept, dropped = paper_consistency.split_valid_ids(ids, qmap, _draft_validator)
    return [qmap[qid] for _idx, qid in kept], dropped


def _qs_by_ids(ids):
    return _qs_by_ids_checked(ids)[0]


def _send_doc(path):
    return send_file(path, as_attachment=True, download_name=os.path.basename(path),
                     mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')


@app.route('/export/exam/<int:eid>', methods=['POST'])
@login_required
def export_exam(eid):
    u = current_user()
    e = db.q1('SELECT * FROM exams WHERE id=?', (eid,))
    if not e:
        abort(404)
    if e['user_id'] != u['id'] and u['role'] != 'teacher':
        abort(403)                       # 别人的卷子不给导
    blocked = _export_blocked(u, url_for('result', eid=eid))
    if blocked:
        return blocked
    qs, dropped = _qs_by_ids_checked(json_loads(e['question_ids'], []))
    if not qs:
        flash('这场考试没有题，导不出来')
        return redirect(url_for('exam', eid=eid))
    if dropped:
        flash('本场考试有 %d 道题已失效或已不在组卷池，已从导出卷剔除。' % len(dropped))
    smap = _exam_scores(e)
    for q in qs:
        if q['id'] in smap:
            q['score'] = smap[q['id']]
    ans = (request.form.get('answers') == '1' or request.args.get('answers') == '1') \
        and u['role'] != 'student'
    sub = '%s %s %s' % (e['stage'] or '', e['grade'] or '', e['subject'] or '')
    if dropped:
        sub += ' · 已剔除 %d 道失效题' % len(dropped)
    path = export_doc.build(qs, e['title'] or '试卷', ans,
                            subtitle=sub)
    export_doc.cleanup()
    return _send_doc(path)


@app.route('/export/paper/<int:rid>', methods=['POST'])
@login_required
def export_paper(rid):
    u = current_user()
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r:
        abort(404)
    if r['internal_only'] and u['role'] == 'student':
        flash('这份资料暂不对外提供。')
        return redirect(url_for('library'))
    blocked = _export_blocked(u, url_for('paper', rid=rid))
    if blocked:
        return blocked
    qs = db.qall('SELECT * FROM questions WHERE resource_id=? ORDER BY seq', (rid,))
    if not qs:
        flash('这份资料还没解析出题目，先到老师端解析一下')
        return redirect(url_for('paper', rid=rid))
    # 学员只能拿学生版：不让通过 ?answers=1 导出带答案的整卷
    ans = (request.form.get('answers') == '1' or request.args.get('answers') == '1') \
        and u['role'] != 'student'
    title = os.path.splitext(r['name'])[0]
    path = export_doc.build(qs, title, ans, subtitle='%s %s %s' % (r['stage'] or '', r['grade'] or '', r['subject'] or ''))
    export_doc.cleanup()
    return _send_doc(path)


@app.route('/export/drill', methods=['POST'])
@login_required
def export_drill():
    u = current_user()
    blocked = _export_blocked(u, url_for('drill', grade=request.form.get('grade') or u['grade'] or '',
                                         subject=request.form.get('subject') or '数学'))
    if blocked:
        return blocked
    grade = request.form.get('grade') or u['grade'] or ''
    subject = request.form.get('subject') or '数学'
    topic = request.form.get('topic') or ''
    n = max(1, min(60, _int(request.form.get('count'), 20)))
    stars = [int(s) for s in (request.form.getlist('stars') or []) if s.isdigit()]
    final_only = bool(request.form.get('only_final'))
    if final_only:
        stars = []
    qs, _notes = _drill_pick(u['id'], grade, subject, topic, n, stars, final_only)
    if not qs:
        flash('这个条件没组出题，换个知识点或年级再试')
        return redirect(url_for('drill'))
    ans = (request.form.get('answers') == '1' or request.args.get('answers') == '1') and u['role'] != 'student'
    title = '%s %s %s' % (grade, subject, (topic + ' ') if topic else '') + '专项训练'
    path = export_doc.build(qs, title, ans, subtitle='专项训练 · 共 %d 题' % len(qs))
    export_doc.cleanup()
    return _send_doc(path)


@app.route('/export/challenge', methods=['POST'])
@login_required
def export_challenge():
    u = current_user()
    blocked = _export_blocked(u, url_for('challenge', grade=request.form.get('grade') or u['grade'] or '',
                                         subject=request.form.get('subject') or '数学'))
    if blocked:
        return blocked
    grade = request.form.get('grade') or u['grade'] or ''
    subject = request.form.get('subject') or '数学'
    topic = request.form.get('topic') or ''
    n = max(1, min(60, _int(request.form.get('count'), 10)))
    qs = pick_questions(u['id'], grade, subject, topic, n, '', final_only=True)
    if len(qs) < 3:
        qs += [q for q in pick_questions(u['id'], grade, subject, topic, n - len(qs), '', stars=[4, 5])]
    if not qs:
        flash('这个知识点还没攒够题')
        return redirect(url_for('challenge', grade=grade, subject=subject, topic=topic))
    ans = (request.form.get('answers') == '1' or request.args.get('answers') == '1') and u['role'] != 'student'
    title = '%s %s%s 压轴题' % (grade, subject, (' · ' + topic) if topic else '')
    path = export_doc.build(qs, title, ans, subtitle='压轴题挑战 · 共 %d 题' % len(qs))
    export_doc.cleanup()
    return _send_doc(path)


@app.route('/export/draft/<int:did>', methods=['POST'])
@login_required
def export_draft(did):
    """智能组卷草稿预览页直接导出 Word：生成试卷后、确认开考之前即可下载学生版/答案版"""
    u = current_user()
    d = _load_draft(did, u)
    blocked = _export_blocked(u, url_for('practice_draft', did=did))
    if blocked:
        return blocked
    cfg = json_loads(d['config'], {}) or {}
    mode = cfg.get('mode') or 'paper'
    ids = json_loads(d['question_ids'], [])
    ids, cfg, dropped = _clean_draft_payload(d, ids, cfg)
    if dropped:
        db.execute('UPDATE paper_drafts SET question_ids=?, config=? WHERE id=?',
                   (json.dumps(ids), json.dumps(cfg, ensure_ascii=False), did))
        flash('本卷有 %d 道题已失效或已出池，已自动剔除并重算分值，请核对预览后再导出。' % len(dropped))
        return redirect(url_for('practice_draft', did=did))
    qs = _draft_questions(ids, mode, cfg.get('scores') or None)
    if not qs:
        flash('这张草稿卷里已经没有可用的题了，请重新组卷。')
        return redirect(url_for('practice_draft', did=did))
    for q in qs:
        q['score'] = q['plan_score']
    ans = (request.form.get('answers') == '1' or request.args.get('answers') == '1') \
        and u['role'] != 'student'
    mode_cn = {'drill': '专项训练', 'challenge': '压轴题挑战'}.get(mode, '智能组卷')
    title = d['title'] or '%s %s %s' % (d['grade'] or '', d['subject'] or '', mode_cn)
    subtitle = '%s %s %s · 共 %d 题' % (d['grade'] or '', d['subject'] or '', mode_cn, len(qs))
    path = export_doc.build(qs, title, ans, subtitle=subtitle)
    export_doc.cleanup()
    return _send_doc(path)


# ---------------- 作业布置与完成追踪 ----------------
@app.route('/homework', methods=['GET'])
@login_required
def homework():
    u = current_user()
    if u['role'] == 'teacher':
        rows = db.qall("""SELECT h.*, s.name sname, s.grade sgrade, s.subjects ssubjects, p.title ptitle
                          FROM homework h JOIN users s ON h.student_id=s.id
                          LEFT JOIN plans p ON h.plan_id=p.id
                          ORDER BY h.status='done', h.due_date, h.id DESC""")
        students = db.qall("SELECT id,name,grade,subjects FROM users WHERE role='student' ORDER BY name")
        return render_template('homework.html', u=u, rows=rows, students=students,
                               grades=config.GRADES, subjects=config.SUBJECTS,
                               today=datetime.date.today().isoformat())
    rows = db.qall("""SELECT * FROM homework WHERE student_id=? ORDER BY status='done', due_date, id DESC""",
                   (u['id'],))
    return render_template('homework_mine.html', u=u, rows=rows,
                           today=datetime.date.today().isoformat())


@app.route('/homework/new', methods=['POST'])
@teacher_required
def homework_new():
    sid = _int(request.form.get('student_id'), 0)
    if not sid:
        flash('先选学员')
        return redirect(url_for('homework'))
    s = db.q1("SELECT * FROM users WHERE id=? AND role='student'", (sid,))
    if not s:
        flash('学员不存在')
        return redirect(url_for('homework'))
    grade = request.form.get('grade') or s['grade'] or ''
    subject = request.form.get('subject') or '数学'
    topic = (request.form.get('topic') or '').strip()
    n = max(1, min(60, _int(request.form.get('qcount'), 10)))
    diff = request.form.get('difficulty') or ''
    due = request.form.get('due_date') or ''
    note = request.form.get('note') or ''
    plan = db.q1("SELECT id FROM plans WHERE student_id=? AND status='active' ORDER BY id DESC", (sid,))
    title = request.form.get('title') or ('%s%s%s' % (grade, subject, (' ' + topic) if topic else '') + ' %d 题' % n)
    hid = db.execute(
        'INSERT INTO homework(student_id,plan_id,title,grade,subject,topic,qcount,difficulty,due_date,note,status,created_at)'
        " VALUES(?,?,?,?,?,?,?,?,?,?,'todo',?)",
        (sid, plan['id'] if plan else None, title, grade, subject, topic, n, diff, due, note, now_str()))
    flash('已布置作业：%s · %s（%s 前完成）' % (s['name'], title, due or '不限'))
    return redirect(url_for('homework'))


@app.route('/homework/<int:hid>/start', methods=['POST'])
@login_required
def homework_start(hid):
    u = current_user()
    h = db.q1('SELECT * FROM homework WHERE id=?', (hid,))
    if not h:
        abort(404)
    if u['role'] == 'student' and h['student_id'] != u['id']:
        abort(403)
    if h['status'] == 'done':
        flash('这份作业已经交了')
        if h['exam_id']:
            return redirect(url_for('result', eid=h['exam_id']))
        return redirect(url_for('homework'))
    if h['exam_id']:
        e = db.q1('SELECT * FROM exams WHERE id=?', (h['exam_id'],))
        if e and e['status'] != 'done':
            return redirect(url_for('exam', eid=e['exam_id']))
    qs = pick_questions(h['student_id'], h['grade'] or '', h['subject'] or '', h['topic'] or '',
                        int(h['qcount'] or 10), h['difficulty'] or '')
    if not qs:
        flash('这个条件的题不够，跟老师说一下换个知识点')
        return redirect(url_for('homework'))
    stage = config.GRADE_STAGE.get(h['grade'] or '', '')
    # 卷子永远归学员本人：老师代点开始，也不能建出一张老师名下的考试
    owner = db.q1('SELECT * FROM users WHERE id=?', (h['student_id'],)) or u
    eid = create_exam(owner, 'homework', qs, h['title'], stage, h['grade'] or '', h['subject'] or '',
                      h['topic'] or '作业')
    db.execute("UPDATE homework SET status='doing', exam_id=? WHERE id=?", (eid, hid))
    return redirect(url_for('exam', eid=eid))


@app.route('/homework/<int:hid>/del', methods=['POST'])
@teacher_required
def homework_del(hid):
    db.execute('DELETE FROM homework WHERE id=?', (hid,))
    flash('作业已删除')
    return redirect(url_for('homework'))


@app.route('/backup/now', methods=['POST'])
@teacher_required
def backup_now():
    try:
        p = backup_mod.backup_once()
        flash('已备份到 %s' % p)
    except Exception as e:
        flash('备份失败：%s' % e)
    return redirect(url_for('teacher'))


# ---------------- 拼多多卡密 → 自动组卷 ----------------
import redeem
redeem.setup(app, db=db, qkind=qkind, PAPER_KINDS=PAPER_KINDS, KIND_SCORE=KIND_SCORE,
             export_doc=export_doc, current_user=current_user)


def _warm_pools():
    """启动后预热常用组合的选题池，免得第一个组卷的人等两三秒"""
    try:
        time.sleep(25)
    except Exception:
        pass
    for g, s in (('九年级', '数学'), ('八年级', '数学'), ('九年级', '物理'), ('九年级', '化学')):
        for k in ('choice', 'fill', 'calc', 'solve'):
            try:
                _pick_pool(g, s, k, '', '', True)
            except Exception:
                pass


if __name__ == '__main__':
    bootstrap()
    try:
        import backup
        backup.start(24)
    except Exception as _e:
        print('备份线程未启动：%s' % _e)
    try:
        import threading
        threading.Thread(target=_warm_pools, daemon=True).start()
    except Exception:
        pass
    host = os.environ.get('NETCLASS_HOST') or '0.0.0.0'
    try:
        port = int(os.environ.get('NETCLASS_PORT') or '8000')
    except ValueError:
        port = 8000
    print('=' * 50)
    print('金老师网校已启动： http://127.0.0.1:%d' % port)
    print('老师账号：teacher（初始口令见使用说明 / NETCLASS_TEACHER_PASSWORD）')
    print('=' * 50)
    app.run(host=host, port=port, debug=False, threaded=True)
