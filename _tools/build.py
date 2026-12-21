from pathlib import Path as P
from html import escape as esc
from urllib.parse import quote,unquote,urljoin
import re,hashlib,math
from markdown_it import MarkdownIt
md=MarkdownIt('commonmark',{'html':False}).enable(['table','strikethrough'])
def slug(path):return hashlib.sha256(str(path).encode()).hexdigest()[:12]+'.html'
def page(title,body,p='./'):
 return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · alanwhy</title><link rel="stylesheet" href="{p}notes.css?v=2">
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
<section id="projects"><h2>项目</h2><div class="links"><a href="./christmas-tree/">3D 圣诞树</a><a href="./lab/">Three.js 实验室</a><a href="./english-journal/">英语手账</a><a href="./english-writing/">英语二写作复习册</a></div></section>
<section id="notes"><div class="bar"><h2>文章<span class="count" aria-live="polite">{len(rows)}</span></h2>
<label class="search"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="10" cy="10" r="7"/><path d="M15 15L21 21"/></svg><input type="search" aria-label="搜索文章标题或主题" placeholder="搜索文章"><kbd>/</kbd></label>
<select aria-label="筛选主题"><option value="">全部主题</option>{options}</select></div>
{items}
<p id="empty" hidden>没有匹配的文章，按 Esc 清空筛选。</p><button hidden></button></section><script src="./notes.js"></script>'''
assert len(set(re.findall(r'href="./notes/(.*?)"',items)))==len(rows)
assert all(P(d,'index.html').exists() for d in ['english-journal','english-writing'])
P('index.html').write_text(page('前端与 WebGIS 手记',home))
print(len(rows),len(topics),empty)
