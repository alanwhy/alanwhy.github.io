from pathlib import Path as P
from html import escape as esc
from urllib.parse import quote,unquote,urljoin
import re,hashlib,math
from markdown_it import MarkdownIt
md=MarkdownIt('commonmark',{'html':False}).enable(['table','strikethrough'])
def slug(path):return hashlib.sha256(str(path).encode()).hexdigest()[:12]+'.html'
def page(title,body,p='./'):
 return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · alanwhy</title><link rel="stylesheet" href="{p}notes.css?v=3">
<script>if(/^#(?:review$|set-\d{{4}}-|body-bank-)/.test(location.hash))location.replace('{p}english-writing/'+location.hash)</script></head>
<body id="top"><header><a class="brand" href="{p}"><b>~/</b>alanwhy</a><nav><a href="{p}#projects">项目</a><a href="{p}#notes">文章</a><a href="https://github.com/alanwhy">GitHub ↗</a></nav></header>
<main>{body}</main><footer><a href="{p}">© Alan Wu</a><a href="#top">回到顶部 ↑</a></footer></body></html>'''
def mesh():
 lines=''
 for j in range(24):
  pts=[]
  for i in range(71):
   x=i*2.6+j*2.3
   y=74+j*2.7-64*math.exp(-((i-40)**2/180+(j-10)**2/62))-32*math.exp(-((i-17)**2/88+(j-15)**2/36))
   pts.append(f'{x:.1f},{y:.1f}')
  lines+='<polyline points="'+' '.join(pts)+'"/>'
 return '<svg class="mesh" viewBox="0 0 240 150" stroke="currentColor" stroke-width=".85" aria-hidden="true" fill="none">'+lines+'</svg>'
import json, subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
published=json.loads(P('_tools/published.json').read_text())
def publication(f):
 key=str(f.relative_to(src))
 raw=f.read_text(encoding='utf-8-sig')
 front=re.match(r'^---\n(.*?)\n---',raw,re.S)
 explicit=re.search(r'(?m)^(?:published_at|date):\s*["\x27]?(\d{4}-\d\d-\d\d)',front[1]) if front else None
 prefix=re.match(r'(\d{4}-\d\d-\d\d)',f.stem)
 if explicit or prefix:
  return (explicit or prefix)[1], '文章日期'
 if key in published:
  return published[key], '原博客首次提交'
 stamp=subprocess.check_output(['git','log','--follow','--format=%at','--',str(f)],text=True).splitlines()
 if not stamp:raise ValueError(f'请给新文章 {key} 加上 YYYY-MM-DD 日期前缀或 date 字段')
 return datetime.fromtimestamp(int(stamp[-1]),ZoneInfo('Asia/Shanghai')).isoformat(),'首次提交'
src=P('_notes')
out=P('notes')
out.mkdir(exist_ok=True)
rows=[]
topics=set()
empty=[]
files=sorted(src.rglob('*.md'))
dates={f:publication(f) for f in files}
files.sort(key=lambda f: dates[f][0], reverse=True)
for f in files:
 stamp,source=dates[f]
 date=f'<time datetime="{stamp}" title="{source} · {stamp[:10]}">{stamp[:10]}</time>'
 path=f.relative_to(src)
 cat=path.parts[0] if len(path.parts)>1 else ('Three.js' if 'three-' in path.name else '其他')
 cat=esc({'GIS':'WebGIS','macos的各类问题':'macOS','git':'Git','linux':'Linux'}.get(cat,cat))
 body=re.sub(r'^\s*<!--.*?-->', '',f.read_text(encoding='utf-8-sig'),flags=re.S).strip()
 body=re.sub(r'^---\n.*?\n---\s*','',body,flags=re.S)
 h=re.match(r'^#\s+([^\n]+)',body)
 title=h[1].strip() if h else re.sub(r'^\d{4}-\d\d-\d\d-?','',f.stem).replace('-',' ')
 title=esc(title.replace(chr(96),'').replace('**',''))
 if h:body=body[h.end():].strip()
 if not body:
  empty.append(str(path))
  continue
 tokens=md.parse(body)
 for token in tokens:
  if token.type in ('heading_open','heading_close'):token.tag='h'+str(min(6,int(token.tag[1])+1))
  for t in token.children or []:
   if t.type not in ('image','link_open'):continue
   key='src' if t.type=='image' else 'href'
   v=t.attrGet(key)
   if key=='src':t.attrSet('loading','lazy');t.attrSet('referrerpolicy','no-referrer')
   if v:
    v=re.sub(r'^https?://(?:raw.githubusercontent.com/alanwhy/blog/(?:main|master)|github.com/alanwhy/blog/(?:raw|blob)/(?:main|master))/img/', '/img/',v)
   if not v or re.match(r'^(?:[a-zA-Z]+:|//|#)',v):continue
   target=urljoin('/doc/'+quote(str(path)),v)
   dest=P(unquote(target.split('#')[0]).removeprefix('/doc/'))
   if target.startswith('/img/') and P(unquote(target[1:])).is_file():v='..'+target
   elif (src/dest).is_file() and dest.suffix=='.md':v=slug(dest)
   elif (P('media')/dest).is_file():v='../media/'+quote(str(dest))
   else:v='https://'+('raw.githubusercontent.com/alanwhy/blog/main' if key=='src' else 'github.com/alanwhy/blog/blob/main')+target
   t.attrSet(key,v)
 html=md.renderer.render(tokens,md.options,{})
 name=slug(path)
 article=f'<article><div class="meta"><a href="../#notes">← 文章</a> / {cat} · {date}</div><h1>{title}</h1>{html}<hr><a href="https://github.com/alanwhy/alanwhy.github.io/blob/main/_notes/{quote(str(path))}">Markdown 原文 ↗</a></article>'
 (out/name).write_text(page(title,article,'../'))
 topics.add(cat)
 rows.append(f'<a class="row" href="./notes/{name}"><span>{title}</span> {date} <span class="tag">{cat}</span></a>')
items='\n'.join(rows)
options=''.join(f'<option>{c}</option>' for c in sorted(topics))
home=f'''<section class="intro"><h1>Alan Wu<i></i></h1><p>前端开发者 / WebGIS · 记录地图渲染与前端工程实践。</p>{mesh()}</section>
<section id="projects" aria-labelledby="project-title">
<h2 id="project-title">项目<span class="count">04</span></h2>
<div class="works">
<a class="work" href="./christmas-tree/">
<svg class="symbol" viewBox="0 0 48 48" width="42" height="42" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M24 9 9 37q15 6 30 0Z" fill="currentColor" fill-opacity=".06" stroke="none"/><path d="M24 37v6m-5 0h10M20 17l-9 16m17-16 9 16" stroke="var(--fg)"/><ellipse cx="24" cy="35" rx="18" ry="4" transform="rotate(-9 24 35)"/><ellipse cx="24" cy="26" rx="13" ry="3" transform="rotate(-9 24 26)"/><ellipse cx="24" cy="18" rx="8" ry="2.3" transform="rotate(-9 24 18)"/><path d="m24 2 1.5 4.5L30 8l-4.5 1.5L24 14l-1.5-4.5L18 8l4.5-1.5Z" fill="currentColor" stroke="none"/><path d="M8 18h.4M39 11h.4M42 23h.4" stroke-width="2.6"/></svg>
<svg class="open" viewBox="0 0 16 16" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 13 13 3M3 3h10v10"/></svg>
<strong>3D 圣诞树</strong><span>光环与粒子的节日场景</span></a>
<a class="work" href="./lab/">
<svg class="symbol" viewBox="0 0 48 48" width="42" height="42" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="m24 5 17 9.5v19L24 43 7 33.5v-19Z" stroke="var(--fg)"/><path d="m7 14.5 17 9.6 17-9.6M24 24v19" stroke="var(--fg)"/><path d="m24 14 9 5v10l-9 5-9-5V19Z" fill="currentColor" fill-opacity=".13"/><path d="m15 19 9 5 9-5m-9 5v10M24 5v9M7 33.5l8-4.5m18 0 8 4.5" stroke-dasharray="2 3"/></svg>
<svg class="open" viewBox="0 0 16 16" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 13 13 3M3 3h10v10"/></svg>
<strong>Three.js 实验室</strong><span>5 个三维场景示例</span></a>
<a class="work" href="./english-journal/">
<svg class="symbol" viewBox="0 0 48 48" width="42" height="42" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M11 39V9a3 3 0 0 1 3-3h23v31H14a3 3 0 0 0 0 6h23m-2-6v6" stroke="var(--fg)"/><path d="M17 6v31" stroke="var(--fg)"/><path d="M25 6v12l4-3 4 3V6" fill="currentColor" fill-opacity=".13"/><path d="m22 27 3 3 7-7"/></svg>
<svg class="open" viewBox="0 0 16 16" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 13 13 3M3 3h10v10"/></svg>
<strong>英语手账</strong><span>回看每日练习与错题</span></a>
<a class="work" href="./english-writing/">
<svg class="symbol" viewBox="0 0 48 48" width="42" height="42" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M29 7H8v35h28V28M14 15h8m-8 6h4m-4 14h15" stroke="var(--fg)"/><path d="m20 30 2-8L38 6q2-2 4 0l2 2q2 2 0 4L28 28Z" fill="currentColor" fill-opacity=".1"/><path d="m22 22 6 6m6-18 6 6"/></svg>
<svg class="open" viewBox="0 0 16 16" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 13 13 3M3 3h10v10"/></svg>
<strong>英语二写作复习册</strong><span>36 篇双语范文，支持默写</span></a>
</div></section>
<section id="notes"><div class="bar"><h2>文章<span class="count" aria-live="polite">{len(rows)}</span></h2>
<label class="search"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="10" cy="10" r="7"/><path d="M15 15L21 21"/></svg><input type="search" aria-label="搜索文章标题或主题" placeholder="搜索文章"><kbd>/</kbd></label>
<select aria-label="筛选主题"><option value="">全部主题</option>{options}</select></div>
{items}
<p id="empty" hidden>没有匹配的文章，按 Esc 清空筛选。</p><button hidden></button></section><script src="./notes.js"></script>'''
assert len(set(re.findall(r'href="./notes/(.*?)"',items)))==len(rows)
assert all(P(d,'index.html').exists() for d in ['english-journal','english-writing'])
P('index.html').write_text(page('前端与 WebGIS 手记',home))
print(len(rows),len(topics),empty)
