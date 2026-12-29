# -*- coding: utf-8 -*-
"""app.py 加缺图兜底（不再输出裂图，改灰底占位）+ app.css 样式"""
import io, os, shutil, time

ROOT = r'E:\jin\netclass'
APP = os.path.join(ROOT, 'app.py')
CSS = os.path.join(ROOT, 'static', 'css', 'app.css')
stamp = time.strftime('%Y%m%d_%H%M%S')

shutil.copy2(APP, os.path.join(ROOT, 'data', 'backup', 'app_%s.py' % stamp))
shutil.copy2(CSS, os.path.join(ROOT, 'data', 'backup', 'app_css_%s.css' % stamp))

src = io.open(APP, encoding='utf-8-sig').read()
OLD = """    def _img(m):
        fn = m.group(1)
        name = _media_name(fn)
        kind = _img_kind(rid, fn)"""
NEW = """    def _img(m):
        fn = m.group(1)
        name = _media_name(fn)
        # 图实体不在盘上：不要再输出 <img>（浏览器会显示裂图，看不出是「缺图」还是「加载中」），
        # 统一换成灰底占位，页面和 Word 导出都能一眼认出这里缺图。
        if not os.path.exists(os.path.join(config.MEDIA_DIR, str(rid), name)):
            return ('<span class="img-miss" title="缺图 %s">〔缺图〕</span>' % name)
        kind = _img_kind(rid, fn)"""
if OLD not in src:
    raise SystemExit('锚点没找到（app.py _img 开头）')
if 'img-miss' in src:
    print('已经加过了，跳过 app.py')
else:
    src = src.replace(OLD, NEW, 1)
    io.open(APP, 'w', encoding='utf-8-sig').write(src)
    print('app.py 已改')

css = io.open(CSS, encoding='utf-8').read()
BLOCK = """
/* 缺图占位：题干/解析里的图实体不存在时显示，不显示裂图 */
.img-miss{display:inline-block;padding:0 6px;margin:2px 4px;border:1px dashed #d0b6b6;
  border-radius:4px;background:#fbf4f4;color:#b4544e;font-size:12px;line-height:1.9;
  vertical-align:middle;font-style:normal}
"""
if '.img-miss' in css:
    print('css 已有，跳过')
else:
    io.open(CSS, 'w', encoding='utf-8').write(css.rstrip() + '\n' + BLOCK)
    print('app.css 已加 .img-miss')
