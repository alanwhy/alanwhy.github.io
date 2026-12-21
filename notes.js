const rows=[...document.querySelectorAll('.row')],q=document.querySelector('input'),cat=document.querySelector('select'),more=document.querySelector('button'),count=document.querySelector('.count')
let limit=12
function show(reset){
 if(reset)limit=12
 let n=0,words=q.value.trim().toLowerCase().split(/\s+/)
 for(const row of rows){
 const ok=(!cat.value||row.lastElementChild.textContent===cat.value)&&words.every(w=>row.textContent.toLowerCase().includes(w))
 row.hidden=!ok||++n>limit
 }
 count.textContent=n
 more.hidden=n<=limit
 more.textContent='展开其余 '+(n-limit)+' 篇 ↓'
 document.querySelector('#empty').hidden=n!==0
 const state=new URLSearchParams()
 if(q.value)state.set('q',q.value)
 if(cat.value)state.set('topic',cat.value)
 if(limit>12)state.set('all','1')
 history.replaceState(null,'',location.pathname+(state.size?'?'+state:'')+location.hash)
}
const saved=new URLSearchParams(location.search)
q.value=saved.get('q')||''
cat.value=saved.get('topic')||''
if(saved.has('all'))limit=Infinity
q.oninput=cat.onchange=()=>show(true)
more.onclick=()=>{const next=rows.filter(r=>!r.hidden).at(-1);limit=Infinity;show();rows.slice(rows.indexOf(next)+1).find(r=>!r.hidden)?.focus()}
document.addEventListener('keydown',e=>{
 if(e.key==='/'&&!e.ctrlKey&&!e.metaKey&&e.target!==q){e.preventDefault();q.focus()}
 if(e.key==='Escape'){q.value=cat.value='';show(true);q.blur()}
})
show()