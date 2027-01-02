from pathlib import Path as P
from html import escape as esc
from urllib.parse import quote, unquote, urljoin
from collections import Counter
import re, hashlib, json, subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
from markdown_it import MarkdownIt

ARTICLE_ASSET_VER = '6'
HOME_ASSET_VER = '10'
md = MarkdownIt('commonmark', {'html': False}).enable(['table', 'strikethrough'])

PROJECTS = [
    {
        'id': 'tesla-yearbook',
        'href': './tesla-yearbook/?v=5',
        'title': '把日子，开成风景。',
        'desc': '从春日的樱花大道，到冬夜亮着灯的木屋。跟着银灰色 Model 3 驶过四季，回看这一年的 890 次出发。',
        'badge': '2026 · 三维用车年鉴',
        'meta': '桌面端 · 四季跟拍 · 交互足迹地图',
        'span': 'featured',
        'art': '''<div class="work-stage stage-yearbook" aria-hidden="true">
<img src="./media/tesla-yearbook.png?v=5" alt="" loading="lazy" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center">
</div>''',
    },
    {
        'id': 'mujian',
        'href': './mujian/?v=6',
        'title': '木间 · 三维住宅设计',
        'desc': '从原始户型走进三口之家的原木小家。体验落地窗前的日光和傍晚的暖光，拉上双层窗帘，试试电动晾衣架。',
        'badge': 'Blender · Three.js',
        'meta': '18 个室内视角 · 全屋交互漫游',
        'span': 'featured',
        'art': '''<div class="work-stage stage-mujian" aria-hidden="true">
<img src="./mujian/images/evening.jpg?v=6" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 54%">
</div>''',
    },
    {
        'id': 'avengers5-earth-collision',
        'href': './avengers5-earth-collision/',
        'title': '复联5：多元宇宙地球对撞',
        'desc': '基于自定义 GLSL 地壳裂变着色器、极薄瑞利大气散射与程序化 IMAX 声场的双地球对撞至彻底解体湮灭演示。',
        'badge': 'Three.js · GLSL 着色器',
        'meta': '四大导演机位与行星粉碎模拟',
        'span': 'featured',
        'art': '''<div class="work-stage stage-incursion" aria-hidden="true">
<svg viewBox="0 0 520 184" fill="none" xmlns="http://www.w3.org/2000/svg">
<defs>
<radialGradient id="gi-bg" cx="50%" cy="50%" r="56%"><stop offset="0%" stop-color="#f97316" stop-opacity=".22"/><stop offset="45%" stop-color="#ef4444" stop-opacity=".09"/><stop offset="100%" stop-color="#080b12" stop-opacity="0"/></radialGradient>
<radialGradient id="gi-e1" cx="62%" cy="44%" r="56%"><stop offset="0%" stop-color="#38bdf8" stop-opacity=".42"/><stop offset="68%" stop-color="#0f294a" stop-opacity=".85"/><stop offset="100%" stop-color="#060d1a" stop-opacity=".96"/></radialGradient>
<radialGradient id="gi-e2" cx="38%" cy="52%" r="56%"><stop offset="0%" stop-color="#fb923c" stop-opacity=".40"/><stop offset="66%" stop-color="#3b1520" stop-opacity=".88"/><stop offset="100%" stop-color="#090812" stop-opacity=".96"/></radialGradient>
<linearGradient id="gi-ring" x1="260" y1="22" x2="260" y2="162" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#fde68a" stop-opacity=".9"/><stop offset="50%" stop-color="#fb923c" stop-opacity=".95"/><stop offset="100%" stop-color="#ef4444" stop-opacity=".75"/></linearGradient>
</defs>
<rect width="520" height="184" fill="url(#gi-bg)"/>
<g fill="#e2e8f0">
<circle cx="48" cy="36" r="1.1" opacity=".55"/><circle cx="92" cy="24" r=".9" opacity=".4"/><circle cx="64" cy="142" r="1.2" opacity=".5"/>
<circle cx="452" cy="34" r="1.2" opacity=".6"/><circle cx="484" cy="82" r=".9" opacity=".4"/><circle cx="436" cy="148" r="1.1" opacity=".5"/>
<circle cx="204" cy="24" r="1" opacity=".45"/><circle cx="318" cy="160" r="1" opacity=".45"/>
</g>
<g class="incursion-earth-left">
<circle cx="176" cy="94" r="60" fill="url(#gi-e1)" stroke="#38bdf8" stroke-opacity=".55" stroke-width="1.3"/>
<path d="M148 56 Q168 64 164 82 Q158 98 176 112 Q162 126 142 118 Q130 96 148 56 Z" fill="#38bdf8" fill-opacity=".18"/>
<path d="M214 66 L225 78 L234 76 M208 94 L224 92 L236 96 M212 118 L226 110" stroke="#fb923c" stroke-width="1.5" stroke-linecap="round"/>
<path d="M222 76 L235 84 M220 94 L236 93" stroke="#fef08a" stroke-width="1.1" stroke-linecap="round"/>
</g>
<g class="incursion-earth-right">
<circle cx="344" cy="90" r="58" fill="url(#gi-e2)" stroke="#fb923c" stroke-opacity=".55" stroke-width="1.3"/>
<path d="M356 50 Q338 64 348 84 Q362 102 344 122 Q370 124 380 98 Q382 68 356 50 Z" fill="#f97316" fill-opacity=".16"/>
<path d="M306 66 L293 76 L286 75 M310 92 L294 90 L286 92 M306 116 L292 108" stroke="#fb923c" stroke-width="1.5" stroke-linecap="round"/>
<path d="M298 76 L287 82 M298 91 L286 92" stroke="#fef08a" stroke-width="1.1" stroke-linecap="round"/>
</g>
<g class="incursion-shock">
<ellipse cx="260" cy="92" rx="16" ry="64" transform="rotate(8 260 92)" stroke="url(#gi-ring)" stroke-width="1.6" stroke-dasharray="16 5 4 5"/>
<ellipse cx="260" cy="92" rx="8" ry="42" transform="rotate(8 260 92)" stroke="#fef08a" stroke-opacity=".8" stroke-width="1.2"/>
<circle cx="260" cy="92" r="5.5" fill="#fff7ed"/>
<circle cx="260" cy="92" r="13" fill="#fb923c" fill-opacity=".28"/>
<g fill="#fde68a">
<polygon points="246,56 250,53 249,59"/><polygon points="274,126 278,123 276,129"/>
<circle cx="252" cy="74" r="1.6"/><circle cx="269" cy="108" r="1.5"/><circle cx="244" cy="114" r="1.3"/><circle cx="276" cy="68" r="1.4"/>
</g>
</g></svg></div>'''
    },
    {
        'id': 'christmas-tree',
        'href': './christmas-tree/',
        'title': '3D 圣诞树',
        'desc': '光环、极光与冰镜粒子交织的 Three.js 交互式节日三维场景。',
        'badge': 'Three.js · 3D 场景',
        'meta': '实时光效与粒子轨道',
        'span': 'third',
        'art': '''<div class="work-stage stage-tree" aria-hidden="true">
<svg viewBox="0 0 360 156" fill="none" xmlns="http://www.w3.org/2000/svg">
<defs>
<radialGradient id="gt-bg" cx="50%" cy="46%" r="58%"><stop offset="0%" stop-color="#38bdf8" stop-opacity=".28"/><stop offset="55%" stop-color="#818cf8" stop-opacity=".10"/><stop offset="100%" stop-color="#080b12" stop-opacity="0"/></radialGradient>
<linearGradient id="gt-cone" x1="180" y1="26" x2="180" y2="128" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#7dd3fc" stop-opacity=".42"/><stop offset="100%" stop-color="#38bdf8" stop-opacity=".05"/></linearGradient>
<linearGradient id="gt-ring" x1="100" y1="70" x2="260" y2="108" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#fde68a" stop-opacity=".95"/><stop offset="50%" stop-color="#38bdf8" stop-opacity=".95"/><stop offset="100%" stop-color="#a5b4fc" stop-opacity=".8"/></linearGradient>
</defs>
<rect width="360" height="156" fill="url(#gt-bg)"/>
<ellipse cx="180" cy="134" rx="92" ry="11" fill="#38bdf8" fill-opacity=".12"/>
<path d="M180 30 L126 124 Q180 138 234 124 Z" fill="url(#gt-cone)" stroke="#7dd3fc" stroke-opacity=".35" stroke-width="1"/>
<g class="tree-rings" stroke="url(#gt-ring)" stroke-linecap="round">
<ellipse cx="180" cy="112" rx="66" ry="13" transform="rotate(-7 180 112)" stroke-width="1.5" stroke-dasharray="18 6 4 6"/>
<ellipse cx="180" cy="86" rx="48" ry="10" transform="rotate(-7 180 86)" stroke-width="1.5" stroke-dasharray="14 5 3 5"/>
<ellipse cx="180" cy="62" rx="30" ry="7" transform="rotate(-7 180 62)" stroke-width="1.4"/>
</g>
<path class="tree-star" d="M180 14 L183.4 23.2 L192.6 26.6 L183.4 30 L180 39.2 L176.6 30 L167.4 26.6 L176.6 23.2 Z" fill="#fde68a"/>
<g class="tree-sparks" fill="#e0f2fe">
<circle cx="94" cy="48" r="1.8" opacity=".8"/><circle cx="118" cy="30" r="1.2" opacity=".55"/>
<circle cx="256" cy="42" r="2" opacity=".85"/><circle cx="274" cy="76" r="1.5" opacity=".6"/>
<circle cx="84" cy="96" r="1.4" opacity=".5"/><circle cx="242" cy="116" r="1.8" opacity=".7"/>
<circle cx="156" cy="94" r="1.6" fill="#fde68a"/><circle cx="204" cy="74" r="1.6" fill="#fde68a"/>
</g></svg></div>'''
    },
    {
        'id': 'english-journal',
        'href': './english-journal/',
        'title': '英语手账',
        'desc': '回看每日英语课程、阅读练习进度与脱敏批改反馈。',
        'badge': '每日复盘 · 学习看板',
        'meta': '最近 7 日练习追踪',
        'span': 'third',
        'art': '''<div class="work-stage stage-journal" aria-hidden="true">
<svg viewBox="0 0 280 156" fill="none" xmlns="http://www.w3.org/2000/svg">
<defs>
<radialGradient id="gj-bg" cx="48%" cy="48%" r="58%"><stop offset="0%" stop-color="#34d399" stop-opacity=".22"/><stop offset="100%" stop-color="#080b12" stop-opacity="0"/></radialGradient>
</defs>
<rect width="280" height="156" fill="url(#gj-bg)"/>
<g class="journal-card">
<rect x="44" y="22" width="192" height="112" rx="12" fill="currentColor" fill-opacity=".05" stroke="currentColor" stroke-opacity=".18"/>
<rect x="60" y="38" width="54" height="7" rx="3.5" fill="#34d399" fill-opacity=".85"/>
<rect x="60" y="53" width="108" height="5" rx="2.5" fill="currentColor" fill-opacity=".22"/>
<g transform="translate(60 72)">
<rect width="16" height="16" rx="4" fill="#34d399" fill-opacity=".25" stroke="#34d399"/>
<path d="M4.5 8.2 L7 10.7 L11.8 5.6" stroke="#6ee7b7" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="24" y="5" width="96" height="6" rx="3" fill="currentColor" fill-opacity=".26"/>
</g>
<g transform="translate(60 98)">
<rect width="16" height="16" rx="4" fill="#38bdf8" fill-opacity=".2" stroke="#38bdf8"/>
<path d="M4.5 8.2 L7 10.7 L11.8 5.6" stroke="#7dd3fc" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="24" y="5" width="76" height="6" rx="3" fill="currentColor" fill-opacity=".2"/>
</g>
<circle cx="204" cy="48" r="14" stroke="currentColor" stroke-opacity=".16" stroke-width="3"/>
<path d="M204 34 A14 14 0 1 1 191.5 54" stroke="#34d399" stroke-width="3" stroke-linecap="round"/>
</g></svg></div>'''
    },
    {
        'id': 'english-writing',
        'href': './english-writing/',
        'title': '英语二写作复习册',
        'desc': '36 篇双语范文、固定搭配、高分替换表达，支持交互式默写。',
        'badge': '双语范文 · 36 篇',
        'meta': '固定搭配与默写训练',
        'span': 'third',
        'art': '''<div class="work-stage stage-writing" aria-hidden="true">
<svg viewBox="0 0 360 156" fill="none" xmlns="http://www.w3.org/2000/svg">
<defs>
<radialGradient id="gw-bg" cx="54%" cy="50%" r="58%"><stop offset="0%" stop-color="#f59e0b" stop-opacity=".20"/><stop offset="55%" stop-color="#38bdf8" stop-opacity=".10"/><stop offset="100%" stop-color="#080b12" stop-opacity="0"/></radialGradient>
</defs>
<rect width="360" height="156" fill="url(#gw-bg)"/>
<g class="writing-sheet">
<rect x="42" y="22" width="132" height="112" rx="10" fill="currentColor" fill-opacity=".045" stroke="currentColor" stroke-opacity=".18"/>
<rect x="186" y="22" width="132" height="112" rx="10" fill="currentColor" fill-opacity=".045" stroke="currentColor" stroke-opacity=".18"/>
<rect x="56" y="38" width="44" height="6" rx="3" fill="#38bdf8" fill-opacity=".8"/>
<rect x="56" y="54" width="102" height="5" rx="2.5" fill="currentColor" fill-opacity=".24"/>
<rect x="56" y="68" width="66" height="9" rx="3" fill="#38bdf8" fill-opacity=".22" stroke="#38bdf8" stroke-opacity=".45"/>
<rect x="128" y="70" width="30" height="5" rx="2.5" fill="currentColor" fill-opacity=".18"/>
<rect x="56" y="88" width="94" height="5" rx="2.5" fill="currentColor" fill-opacity=".2"/>
<rect x="56" y="102" width="74" height="9" rx="3" fill="#fbbf24" fill-opacity=".22" stroke="#fbbf24" stroke-opacity=".45"/>
<rect x="200" y="38" width="44" height="6" rx="3" fill="#fbbf24" fill-opacity=".85"/>
<rect x="200" y="54" width="100" height="5" rx="2.5" fill="currentColor" fill-opacity=".22"/>
<rect x="200" y="70" width="84" height="5" rx="2.5" fill="currentColor" fill-opacity=".22"/>
<rect x="200" y="86" width="102" height="5" rx="2.5" fill="currentColor" fill-opacity=".18"/>
<rect class="writing-mask" x="200" y="102" width="86" height="9" rx="3" fill="#38bdf8" fill-opacity=".26" stroke="#38bdf8" stroke-opacity=".5" stroke-dasharray="3 2"/>
</g></svg></div>'''
    },
]


def slug(path):
    return hashlib.sha256(str(path).encode()).hexdigest()[:12] + '.html'


THEME_INIT = (
    "<script>"
    "(function(){try{var t=localStorage.getItem('alanwhy-theme');"
    "document.documentElement.dataset.theme=(t==='light'||t==='dark')?t:'dark';"
    "}catch(e){document.documentElement.dataset.theme='dark';}})();"
    "</script>"
)

THEME_BIND = (
    "<script>"
    "(function(){var b=document.getElementById('theme-toggle');if(!b)return;"
    "function sync(){var d=document.documentElement.dataset.theme!=='light';"
    "b.setAttribute('aria-pressed',String(!d));"
    "b.setAttribute('title',d?'切换浅色主题':'切换深色主题');}"
    "b.addEventListener('click',function(){"
    "var next=document.documentElement.dataset.theme==='light'?'dark':'light';"
    "document.documentElement.dataset.theme=next;"
    "try{localStorage.setItem('alanwhy-theme',next);}catch(e){}"
    "sync();window.dispatchEvent(new CustomEvent('alanwhy:theme',{detail:next}));"
    "});sync();})();"
    "</script>"
)


def page(title, body, p='./', page_class=''):
    is_home = page_class == 'page-home'
    show_years = is_home or page_class == 'page-year'
    version = HOME_ASSET_VER if show_years else ARTICLE_ASSET_VER
    year_link = f'<a href="{p}#yearly">年终总结</a>\n' if show_years else ''
    background = f'''<div class="pixel-trail" aria-hidden="true">
<canvas class="pixel-grid"></canvas><canvas class="pixel-path"></canvas>
<img src="./media/globe.svg" width="100" height="100" alt="" draggable="false">
</div>
<script defer src="./pixel-trail.js?v={HOME_ASSET_VER}"></script>''' if is_home else '<div class="bg-grid" aria-hidden="true"></div>'
    cls = f' class="{page_class}"' if page_class else ''
    return f'''<!doctype html><html lang="zh-CN" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · alanwhy</title>{THEME_INIT}<link rel="stylesheet" href="{p}notes.css?v={version}">
<script>if(/^#(?:review$|set-\d{{4}}-|body-bank-)/.test(location.hash))location.replace('{p}english-writing/'+location.hash)</script></head>
<body id="top"{cls}>
{background}
<header class="site-header"><div class="wrap header-inner">
<a class="brand" href="{p}"><span class="brand-dot" aria-hidden="true"></span><b>~/</b>alanwhy</a>
<nav aria-label="主导航">
<a href="{p}#projects">项目</a>
{year_link}<a href="{p}#notes">文章</a>
<a href="https://github.com/alanwhy" target="_blank" rel="noopener">GitHub<svg class="ext-ico" viewBox="0 0 16 16" width="13" height="13" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4.5 11.5 11.5 4.5M5.5 4.5h6v6"/></svg></a>
<button type="button" id="theme-toggle" class="icon-btn" aria-label="切换明暗主题">
<svg class="ico-sun" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><path d="M12 2.5v2M12 19.5v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2.5 12h2M19.5 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
<svg class="ico-moon" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 14.5A8.5 8.5 0 1 1 9.5 3.5a6.8 6.8 0 0 0 11 11Z"/></svg>
</button>
</nav></div></header>
<main class="wrap">{body}</main>
<footer class="site-footer"><div class="wrap footer-inner">
<a href="{p}">© Alan Wu · 前端与 WebGIS 手记</a>
<a class="back-top" href="#top">回到顶部 ↑</a>
</div></footer>{THEME_BIND}</body></html>'''


published = json.loads(P('_tools/published.json').read_text())


def publication(f):
    key = str(f.relative_to(src))
    raw = f.read_text(encoding='utf-8-sig')
    front = re.match(r'^---\n(.*?)\n---', raw, re.S)
    explicit = re.search(r'(?m)^(?:published_at|date):\s*["\x27]?(\d{4}-\d\d-\d\d)', front[1]) if front else None
    prefix = re.match(r'(\d{4}-\d\d-\d\d)', f.stem)
    if explicit or prefix:
        return (explicit or prefix)[1], '文章日期'
    if key in published:
        return published[key], '原博客首次提交'
    stamp = subprocess.check_output(['git', 'log', '--follow', '--format=%at', '--', str(f)], text=True).splitlines()
    if not stamp:
        raise ValueError(f'请给新文章 {key} 加上 YYYY-MM-DD 日期前缀或 date 字段')
    return datetime.fromtimestamp(int(stamp[-1]), ZoneInfo('Asia/Shanghai')).isoformat(), '首次提交'


src = P('_notes')
out = P('notes')
out.mkdir(exist_ok=True)
rows = []
topic_counts = Counter()
empty = []
files = sorted(src.rglob('*.md'))
dates = {f: publication(f) for f in files}
files.sort(key=lambda f: dates[f][0], reverse=True)

for f in files:
    stamp, source = dates[f]
    date = f'<time datetime="{stamp}" title="{source} · {stamp[:10]}">{stamp[:10]}</time>'
    path = f.relative_to(src)
    cat = path.parts[0] if len(path.parts) > 1 else ('Three.js' if 'three-' in path.name else '其他')
    cat = esc({'GIS': 'WebGIS', 'macos的各类问题': 'macOS', 'git': 'Git', 'linux': 'Linux'}.get(cat, cat))
    body = re.sub(r'^\s*<!--.*?-->', '', f.read_text(encoding='utf-8-sig'), flags=re.S).strip()
    body = re.sub(r'^---\n.*?\n---\s*', '', body, flags=re.S)
    h = re.match(r'^#\s+([^\n]+)', body)
    title = h[1].strip() if h else re.sub(r'^\d{4}-\d\d-\d\d-?', '', f.stem).replace('-', ' ')
    title = esc(title.replace(chr(96), '').replace('**', ''))
    if h:
        body = body[h.end():].strip()
    if not body:
        empty.append(str(path))
        continue
    tokens = md.parse(body)
    for token in tokens:
        if token.type in ('heading_open', 'heading_close'):
            token.tag = 'h' + str(min(6, int(token.tag[1]) + 1))
        for t in token.children or []:
            if t.type not in ('image', 'link_open'):
                continue
            key = 'src' if t.type == 'image' else 'href'
            v = t.attrGet(key)
            if key == 'src':
                t.attrSet('loading', 'lazy')
                t.attrSet('referrerpolicy', 'no-referrer')
            if v:
                v = re.sub(
                    r'^https?://(?:raw.githubusercontent.com/alanwhy/blog/(?:main|master)|github.com/alanwhy/blog/(?:raw|blob)/(?:main|master))/img/',
                    '/img/',
                    v,
                )
            if not v or re.match(r'^(?:[a-zA-Z]+:|//|#)', v):
                continue
            target = urljoin('/doc/' + quote(str(path)), v)
            dest = P(unquote(target.split('#')[0]).removeprefix('/doc/'))
            if target.startswith('/img/') and P(unquote(target[1:])).is_file():
                v = '..' + target
            elif (src / dest).is_file() and dest.suffix == '.md':
                v = slug(dest)
            elif (P('media') / dest).is_file():
                v = '../media/' + quote(str(dest))
            else:
                v = 'https://' + ('raw.githubusercontent.com/alanwhy/blog/main' if key == 'src' else 'github.com/alanwhy/blog/blob/main') + target
            t.attrSet(key, v)
    html = md.renderer.render(tokens, md.options, {})
    name = slug(path)
    article = (
        f'<article class="post"><div class="meta">'
        f'<a class="back-link" href="../#notes">← 返回文章列表</a>'
        f'<span class="meta-sep">/</span><span class="tag">{cat}</span>'
        f'<span class="meta-sep">·</span>{date}</div>'
        f'<h1>{title}</h1>{html}'
        f'<div class="post-foot"><a href="../#notes">← 返回首页</a>'
        f'<a href="https://github.com/alanwhy/alanwhy.github.io/blob/main/_notes/{quote(str(path))}" target="_blank" rel="noopener">Markdown 原文 ↗</a></div></article>'
    )
    (out / name).write_text(page(title, article, '../', 'page-article'))
    topic_counts[cat] += 1
    rows.append(
        f'<a class="row" data-topic="{cat}" href="./notes/{name}">'
        f'{date}<span class="row-title">{title}</span>'
        f'<span class="tag">{cat}</span>'
        f'<svg class="row-arrow" viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M6 3.5 10.5 8 6 12.5"/></svg></a>'
    )

items = '\n'.join(rows)
sorted_topics = sorted(topic_counts.items(), key=lambda kv: (-kv[1], kv[0]))

# Quick-filter chips: All + top 8 topics by count + WebGIS/Three.js guaranteed visible
quick_names = [k for k, _ in sorted_topics[:7]]
for featured_topic in ('WebGIS', 'SuperMap', 'Three.js'):
    if featured_topic in topic_counts and featured_topic not in quick_names:
        quick_names.append(featured_topic)

quick_chips = ['<button type="button" class="chip active" data-topic="">全部<span class="chip-n">' + str(len(rows)) + '</span></button>']
for name in quick_names:
    quick_chips.append(
        f'<button type="button" class="chip" data-topic="{name}">{name}<span class="chip-n">{topic_counts[name]}</span></button>'
    )

popover_items = [
    f'<button type="button" class="topic-opt active" role="option" aria-selected="true" data-topic="">'
    f'<span class="topic-opt-name">全部主题</span><span class="topic-opt-count">{len(rows)}</span></button>'
]
for name, cnt in sorted_topics:
    popover_items.append(
        f'<button type="button" class="topic-opt" role="option" aria-selected="false" data-topic="{name}">'
        f'<span class="topic-opt-name">{name}</span><span class="topic-opt-count">{cnt}</span></button>'
    )

project_cards = []
for proj in PROJECTS:
    project_cards.append(f'''<a class="work work-{proj['span']}" href="{proj['href']}" data-project="{proj['id']}">
<div class="work-glow" aria-hidden="true"></div>
{proj['art']}
<div class="work-body">
<div class="work-top"><span class="work-badge">{proj['badge']}</span><span class="work-open" aria-hidden="true"><svg viewBox="0 0 16 16" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3.5 12.5 12.5 3.5M4.5 3.5h8v8"/></svg></span></div>
<h3>{proj['title']}</h3>
<p>{proj['desc']}</p>
<div class="work-meta">{proj['meta']}</div>
</div></a>''')

def build_years():
    folder = P('years')
    entries = json.loads((folder / 'index.json').read_text())
    years = sorted(entries, reverse=True)

    def figure(match):
        image, caption = match.groups()
        label = f'<figcaption>{caption}</figcaption>' if caption else ''
        return f'<figure>{image}{label}</figure>'

    links = []
    for year in years:
        info = entries[year]
        title, body = (folder / f'{year}.md').read_text().split('\n', 1)
        title = esc(title.removeprefix('# ').strip())
        tokens = md.parse(body)
        for token in tokens:
            for child in token.children or []:
                if child.type == 'image':
                    child.attrSet('loading', 'lazy')
                    child.attrSet('decoding', 'async')
        html = md.renderer.render(tokens, md.options, {})
        html = re.sub(r'<p>(<img [^>]+>)</p>(?:\n<p><em>(.*?)</em></p>)?', figure, html)
        nav = ''.join(
            f'<span aria-current="page">{y}</span>' if y == year
            else f'<a href="{y}.html">{y}</a>' for y in years
        )
        post = f'''<article class="post">
<div class="meta"><a class="back-link" href="../#yearly">← 年终总结</a>
<span class="meta-sep">/</span><a href="{esc(info['source'])}" target="_blank" rel="noopener">知乎原文 ↗</a></div>
<h1>{title}</h1>
<div class="memoir">{html}</div>
<nav class="post-foot" aria-label="历年回忆录">{nav}</nav>
</article>'''
        (folder / f'{year}.html').write_text(page(title, post, '../', 'page-year'))
        links.append(f'''<a class="year-link" href="./years/{year}.html">
<time datetime="{year}">{year}</time><span>{esc(info['summary'])}</span>
<span aria-hidden="true">→</span></a>''')

    latest = years[0]
    cover = entries[latest]
    return f'''<section id="yearly" class="section" aria-labelledby="yearly-title">
<div class="section-head">
<div class="section-title-group">
<h2 id="yearly-title">年终总结</h2>
<span class="section-count">{len(years):02d}</span>
</div>
</div>
<div class="years">
<a class="year-cover" href="./years/{latest}.html">
<img src="./years/{esc(cover['cover'])}" alt="{esc(cover['alt'])}" loading="lazy">
<div><time datetime="{latest}">{latest}</time><span aria-hidden="true">↗</span></div>
<p>{esc(cover['summary'])}</p>
</a>
<div class="year-list">{''.join(links[1:])}</div>
</div>
</section>'''


project_count_str = f'{len(PROJECTS):02d}'

home = f'''<section class="hero" aria-label="个人简介">
<canvas id="terrain-canvas" class="terrain-canvas" aria-hidden="true"></canvas>
<div class="hero-scrim" aria-hidden="true"></div>
<div class="hero-content">
<div class="hero-main">
<h1>Alan Wu<span class="cursor-bar" aria-hidden="true"></span></h1>
<p class="hero-lead">前端与 WebGIS 工程师，专注地图渲染、WebGL 三维交互与前端工程实践。</p>
<div class="hero-actions">
<a class="btn-primary" href="#projects">探索在线项目</a>
<button type="button" class="btn-ghost" id="jump-search">检索技术手记<kbd>/</kbd></button>
</div>
</div>
<div class="hero-telemetry">
<div class="stat-card"><strong>{project_count_str}</strong><span>在线项目</span></div>
<div class="stat-card"><strong>{len(rows)}</strong><span>技术手记</span></div>
<div class="stat-card"><strong>{len(topic_counts)}</strong><span>专题分类</span></div>
<div class="coord-readout" id="coord-readout" aria-hidden="true">DEM · ELEV 142.0m</div>
</div>
</div>
</section>

<section id="projects" class="section" aria-labelledby="project-title">
<div class="section-head">
<div class="section-title-group">
<h2 id="project-title">项目</h2>
<span class="section-count" id="projects-count">{project_count_str}</span>
</div>
<p class="section-sub">三维渲染实验、年度回忆与日常学习工具</p>
</div>
<div class="works" id="works-grid">
{''.join(project_cards)}
</div>
</section>

{build_years()}

<section id="notes" class="section" aria-labelledby="notes-title">
<div class="section-head">
<div class="section-title-group">
<h2 id="notes-title">文章</h2>
<span class="section-count" id="notes-count" aria-live="polite">{len(rows)}</span>
<span class="filter-status" id="filter-status" hidden></span>
</div>
<button type="button" class="reset-inline" id="reset-inline" hidden>清空筛选</button>
</div>

<div class="control-deck">
<div class="command-bar">
<label class="search-field" for="search-input">
<svg class="search-ico" aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/></svg>
<input id="search-input" type="search" autocomplete="off" spellcheck="false" aria-label="搜索文章标题或主题" placeholder="搜索文章标题、关键词或主题（支持空格多词）">
<button type="button" class="clear-btn" id="search-clear" aria-label="清空搜索" hidden><svg viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 4l8 8M12 4l-8 8"/></svg></button>
<kbd class="shortcut-hint" aria-hidden="true">/</kbd>
</label>

<div class="topic-dropdown" id="topic-dropdown">
<button type="button" class="topic-trigger" id="topic-trigger" aria-haspopup="listbox" aria-expanded="false" aria-controls="topic-popover">
<svg class="filter-ico" viewBox="0 0 16 16" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M2 3.5h12M4.2 8h7.6M6.5 12.5h3"/></svg>
<span class="topic-trigger-label" id="topic-trigger-label">全部主题</span>
<span class="topic-trigger-count" id="topic-trigger-count">{len(rows)}</span>
<svg class="chevron-ico" viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 6 4 4 4-4"/></svg>
</button>
<div class="topic-popover" id="topic-popover" role="listbox" aria-label="筛选主题" hidden>
<div class="popover-head">
<input type="search" id="topic-filter-input" class="popover-search" placeholder="快速查找主题…" aria-label="快速查找主题" autocomplete="off">
</div>
<div class="topic-grid" id="topic-grid">
{''.join(popover_items)}
</div>
</div>
</div>
</div>

<div class="chip-rail" id="chip-rail" role="group" aria-label="常用主题快捷筛选">
{''.join(quick_chips)}
</div>
</div>

<div class="archive-list" id="archive-list">
{items}
</div>

<div id="empty" class="empty-state" hidden>
<p class="empty-title" id="empty-title">没有匹配的文章</p>
<p class="empty-sub">换个关键词试试，或重置当前的主题与搜索筛选。</p>
<button type="button" class="btn-ghost" id="empty-reset">清空全部筛选</button>
</div>

<div class="more-wrap">
<button type="button" class="more-btn" id="more-btn" hidden></button>
</div>
</section>
<script src="./notes.js?v={HOME_ASSET_VER}"></script>'''

assert len(set(re.findall(r'href="./notes/(.*?)"', items))) == len(rows)
assert P('english-journal', 'index.html').exists()
P('index.html').write_text(page('前端与 WebGIS 手记', home, './', 'page-home'))
print(f'Built {len(rows)} notes across {len(topic_counts)} topics and {len(PROJECTS)} projects. Empty: {empty}')
