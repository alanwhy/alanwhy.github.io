import * as T from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const $=s=>document.querySelector(s), id=s=>$('#'+s), stage=id('stage'), marks=id('marks'), still=id('still'), footer=$('footer');
const data=[
['客厅','留出一块游戏场','米白布沙发贴墙，视线穿过地毯直达电视。平时软墩放在窗边，读绘本时可以挪到地毯上。','地毯|约 2.83 × 1.96 m|沙发|约 2.65 m|电视|约 65 英寸','客厅面积按原图约 26.56 ㎡，包含餐厅和部分通道。图中的积木仅为摆位示意。'],
['儿童房','矮床和绘本角','床头靠实墙，衣柜放在门侧。床下两只抽屉收换季床品，绘本架底部用三只分类盒放积木和玩具。','原图面积|8.89 ㎡|床垫|0.94 × 1.90 m|绘本架高|约 1.02 m','床沿、窗台、窗帘与家具的实际间距待量房确认。'],
['电竞房','白天办公，晚上开黑','胡桃木长桌分成两个独立机位，主机靠两端，显示器侧对窗。深灰吊柜收起备用线材，椅背后的窄柜放手柄和游戏盒。进入三维看房可切换灯光。','原图面积|7.41 ㎡|桌面|3.04 × 0.70 m|每人桌宽|约 1.52 m','两把椅子同时拉开会占用过道，外设柜采用薄柜。现有玻璃移门和轨道规格待核对。'],
['主卧','从床头到窗边','浅木护墙连起两边的小圆几，吊灯腾出台面。床下改为上掀式床箱，右侧保留通顶衣柜。窗边凹位留给阅读坐台。','原图面积|12.7 ㎡|床垫|1.80 × 2.00 m|衣柜长|约 2.15 m','图示床右侧至衣柜约 54 厘米，比较紧。若更看重通行，可将床宽改为 1.6 米。'],
['餐厅','三个人的卡座','靠墙坐两人，桌端放一把单椅。卡座抽屉收餐垫和纸巾，餐边顶柜收节日餐具。冰箱放在卡座右侧，靠近厨房。','桌面|1.44 × 0.75 m|卡座宽|约 1.74 m|桌边至电竞房墙线|约 0.93 m','冰箱按窄机身估位，具体门铰方向、散热间隙和入户转角需结合机型复核。'],
['厨房','一字型操作台','从右侧水槽往左，依次是备菜台和灶具。整排吊柜集中收纳，入口旁的凸墙按原图保留。','原图面积|约 4.41 ㎡|操作台长|约 2.55 m|柜前通道|约 0.88 m','按实际用途设计为厨房，进深按图形估算。水槽、灶具和烟机位置需对照实际管线和烟道。'],
['电视墙','从窗边看向餐厅','四只低抽屉放玩具，靠窗一侧的高柜收杂物。电视上方的四格吊柜放低频用品，卧室门口保留直通路线。','电视柜宽|约 2.49 m|柜体深度|约 0.38 m|柜底离地|约 0.16 m','电视、悬柜和墙内走线的安装方式待核实墙体条件。'],
['洗烘区','利用卫浴外的凹位','把洗衣机与烘干机上下叠放，旁边通顶家政柜收长柄工具和清洁耗材。机器面向儿童房门口，开舱时会临时占用过道。','过道原宽|约 1.56 m|柜体预留深|约 0.65 m|关门净宽|约 0.88–0.91 m','此处仅是候选位置。需要确认进排水、电源、背管和开门空间，实际机身深度会影响通行。'],
['卫生间','紧凑的湿区','淋浴沿窗布置，用半幅玻璃挡水。坐便器和小台盆分列两边，保留中间通道。','原图面积|约 2.76 ㎡|淋浴进深|约 0.76 m|台盆宽|约 0.59 m','门扇以打开状态示意。卫生间门、马桶坑距、玻璃分隔和排水待现场核对。'],
['全屋','三口之家的日常','从玄关进来，右手是厨房，往左是卡座和客厅。两个工位安排在独立电竞房。选择收纳或窗位，可在全屋图上逐一查看。','布局|两卧 · 电竞房 · 一厨一卫|主材|浅橡木、棉麻、米白墙|暂定净高|2.70 m','根据所给平面图建立的概念方案，方向与原图一致。门窗、梁柱及管线未经实测，尺寸仅供布局讨论。'],
['充电位','让扫地机自己回家','洗烘旁家政柜的底部不设门槛，充电座靠后，插座放在内侧。扫地机向餐厅一侧直行，避开洗烘机和儿童房门。','预留净宽|约 55 cm|净深 × 净高|约 60 × 25 cm|正前方直线空间|约 1.49 m','按直径约 35 厘米的普通扫地机示意，仅安排充电座。下单前用现有机器试跑，核对回充所需的两侧留空。'],
['飘窗','窗边留一个座位','保留主卧外墙两侧的凸墙，在中间凹位加石材窗台、亚麻薄坐垫和可移动靠枕。两扇玻璃窗均按原图开口建模。','窗宽|约 1.75 m|坐台进深|暂按 0.63 m|窗台高|暂按 0.45 m','飘窗结构、实际窗扇分格与开启方式待量房。室外树木和楼景是氛围示意。']
];
const order=[9,0,6,4,2,3,11,1,5,7,10,8], roomTags=[[0,2.22,5.25],[4,5.31,4.78],[3,2.15,1.54],[2,5.41,1.51],[1,10.42,1.51],[8,7.73,.83],[7,7.72,2.68],[5,10.48,3.97]];
const storageTags=[[6,1.87,3.66,'电视收纳墙'],[4,5.39,5.24,'餐柜与卡座'],[3,2.72,1.27,'床箱与衣柜'],[1,10.6,1.63,'童床抽屉'],[2,5.38,1.36,'外设柜'],[10,7.32,3.1,'家政柜 · 回充'],[5,10.56,3.57,'厨房吊柜']];
const windowTags=[[11,.41,1.26,'主卧飘窗'],[2,5.57,0,'电竞房窗'],[8,7.32,.01,'卫生间窗'],[1,11.78,1.36,'儿童房窗'],[5,11.78,4.06,'厨房窗'],[0,.08,5.4,'客厅窗']];
let labels=roomTags,night=true,accents=[],hemi,fill;
let index=0,mode='photo',ready=false,failed=false,showTags=true,plan=false,renderer,scene,house,ortho,persp,ctrl,cam,light,shadow,zoom=1,yaw,pitch,drag,req=0;
const photosrc=i=>photos[i];
for(let i of order){
 let b=document.createElement('button');b.innerHTML='<img alt=""><span>'+data[i][0]+'</span>';b.firstChild.src=thumbs[i];b.onclick=()=>select(i);footer.append(b)
}
function mark(){
marks.replaceChildren();
for(let [i,x,z,name] of labels){let b=document.createElement('button');b.className='tag';b.textContent=name||data[i][0];b.onclick=()=>select(i);marks.append(b)}
for(let [idn,set] of [['storage',storageTags],['window',windowTags],['tags',roomTags]])id(idn).classList.toggle('sel',set===labels&&showTags);
}
mark();
let map=[...document.querySelectorAll('#map path[data-i]')];for(let el of map){el.onclick=()=>select(+el.dataset.i);el.innerHTML='<title>'+data[el.dataset.i][0]+'</title>'}
function select(i,how=mode==='orig'?'photo':mode){
 index=i;mode=failed&&how==='live'?'photo':how; const k=order.indexOf(i),d=data[i],photo=mode==='photo',orig=mode==='orig',live=mode==='live';
 for(let name of ['live','photo','orig'])id(name).classList.toggle('on',mode===name);
 $('aside').classList.remove('open');$('aside').scrollTop=0;
 id('page').textContent=orig?'户型底图':d[0]+'　/　'+String(k+1).padStart(2,'0')+' · 12';
 id('mobtitle').textContent=orig?'原始户型':d[0]+' · '+d[1];
 $('h1').textContent=orig?'原始户型':d[1];id('copy').textContent=orig?'右下方按厨房布置，上方中间为卫生间。保留原图方向和主要开口，左上为主卧，右上为儿童房。':d[2];
 let a=(orig?'比例依据|图中标注与轮廓|净高|暂按 2.70 m|图纸性质|原始截图':d[3]).split('|');$('dl').innerHTML=[0,2,4].map(j=>'<div><dt>'+a[j]+'</dt><dd>'+a[j+1]+'</dd></div>').join('');
 id('note').textContent=orig?'截图的面积和部分边长不完全对应。三维模型保留近似关系，不能据此下单施工。':d[4];
 map.forEach(el=>el.classList.toggle('active',!orig&&+el.dataset.i===(i===6?0:i===10?7:i===11?3:i)));
 document.querySelectorAll('#map text').forEach((t,j)=>t.classList.toggle('active',map[j].classList.contains('active')));
 id('eye').style.display=(orig||i===9)?'none':'';id('eye').setAttribute('cx',20*views[i][1][0]);id('eye').setAttribute('cy',20*views[i][1][1]);
 [...footer.children].forEach((el,j)=>el.classList.toggle('on',j===k&&!orig));
 let item=footer.children[k];if(item.offsetLeft<footer.scrollLeft||item.offsetLeft+item.offsetWidth>footer.clientWidth+footer.scrollLeft)footer.scrollLeft=item.offsetLeft-footer.clientWidth/2+item.offsetWidth/2;
 $('.tools').hidden=!live;still.hidden=live;id('large').hidden=live||!stage.requestFullscreen;
 if(!live){still.src=orig?original:photosrc(i);still.alt=orig?'用户提供的原图':d[0]+'效果图'}
 id('tip').hidden=!live&&!failed;id('tip').textContent=failed?'当前未启用 WebGL，展示离线效果图':i===9?'拖动旋转 · 滚轮缩放 · 点击房间进入':'拖动环顾 · 滚轮缩放 · 点击鸟瞰返回全屋';
 marks.hidden=!live||i!==9||!showTags;for(let t of ['storage','window','tags'])id(t).hidden=i!==9;
 id('day').hidden=i!==2;id('info').hidden=!photo;
 id('info').textContent=i===9?'Blender 轴测图':'AI 写实效果图 · 细节以三维模型为准';
 if(i===9)mark();
 id('bird').classList.toggle('sel',i===9&&!plan);id('topview').classList.toggle('sel',i===9&&plan);
 if(live&&!ready)marks.hidden=true;if(ready){ctrl.enabled=live&&i===9;if(live)reset()}
}
function step(n){select(order[(order.indexOf(index)+n+order.length)%order.length])}
id('prev').onclick=()=>step(-1);id('next').onclick=()=>step(1);
id('live').onclick=()=>select(index,'live');id('all').onclick=()=>{plan=false;labels=roomTags;showTags=true;select(9,'live')};id('orig').onclick=()=>select(index,'orig');id('photo').onclick=()=>select(index,'photo');
id('details').onclick=()=>$('aside').classList.toggle('open');id('close').onclick=()=>$('aside').classList.remove('open');
id('large').onclick=()=>stage.requestFullscreen();id('bird').onclick=()=>{plan=false;select(9,'live')};id('topview').onclick=()=>{plan=true;select(9,'live')};
for(let [button,set] of [['tags',roomTags],['window',windowTags],['storage',storageTags]])id(button).onclick=()=>{
showTags=set!==labels||!showTags;labels=set;marks.hidden=!showTags;mark();draw()};
id('day').onclick=()=>{night=!night;lighting();draw()};
function lighting(){
 const gaming=index===2&&night;id('day').textContent=gaming?'切换办公灯':'切换电竞灯';
 if(!ready)return;
 light.intensity=gaming?.21:index===9?1.84:1.72;hemi.intensity=gaming?.61:1.67;fill.intensity=gaming?.12:.66;
 accents.forEach(x=>x.visible=gaming);
 let done=new Set();
 house.traverse(o=>{if(!o.isMesh||done.has(o.material))return;let m=o.material;done.add(m);
 if(/紫光|冰蓝/.test(m.name))m.emissiveIntensity=night?3.2:.02;
 if(m.name.includes('窗外天光')){m.emissiveIntensity=gaming?.2:2.6;m.color.setHex(gaming?0x1a3155:0xeaf0fc);m.emissive.setHex(gaming?0x284b9b:0xf7f7ff)}
 });
}
id('reset').onclick=()=>{if(ready)reset()};id('plus').onclick=()=>magnify(1.16);id('minus').onclick=()=>magnify(.86);
window.onkeydown=e=>{if(e.key==='ArrowLeft')step(-1);if(e.key==='ArrowRight')step(1);if(e.key==='Escape'&&!document.fullscreenElement)select(9,'live')};
function draw(){
 if(!ready||mode!=='live'||req)return;
 req=requestAnimationFrame(()=>{req=0;if(mode!=='live')return;renderer.render(scene,cam);
 if(!marks.hidden)labels.forEach(([,x,z],k)=>{let v=new T.Vector3(x,.83,z).project(cam),el=marks.children[k];el.style.left=50*(1+v.x)+'%';el.style.top=50*(1-v.y)+'%'})})
}
function resize(){
 if(!ready)return;let w=stage.clientWidth,h=stage.clientHeight,aspect=w/h;
 renderer.setSize(w,h,false);
 let width=Math.max(plan?13.5:14.95,(plan?8.72:10.3)*aspect);
 ortho.left=-width/2;ortho.right=width/2;ortho.top=width/aspect/2;ortho.bottom=-ortho.top;ortho.updateProjectionMatrix();
 persp.aspect=aspect;persp.fov=Math.min(94,2*Math.atan(18/Math.max(13,views[index][3])/Math.min(aspect,1.5))*180/Math.PI);persp.updateProjectionMatrix();draw()
}
function reset(){
 let all=index===9;cam=all?ortho:persp;
 house.traverse(o=>{if(o.isMesh)o.visible=!all||(!o.userData.upper&&!/^[UC]_/.test(o.name))});
 lighting();light.castShadow=all;shadow.visible=all;renderer.shadowMap.needsUpdate=true;
 cam.zoom=1;cam.updateProjectionMatrix();
 if(all){ctrl.target.set(5.87,.45,3.5);ortho.position.set(...(plan?[5.87,24,3.5001]:[3.4,21,14]));ctrl.enableRotate=!plan;ctrl.update()}
 else{
 const [,p,q]=views[index];persp.position.set(p[0],p[2],p[1]);let dir=new T.Vector3(q[0],q[2],q[1]).sub(persp.position).normalize();
 yaw=Math.atan2(-dir.x,-dir.z);pitch=Math.asin(dir.y);turn()}
 resize()
}
function turn(){persp.rotation.set(pitch,yaw,0,'YXZ');draw()}
function magnify(r){if(!ready||mode!=='live')return;cam.zoom=T.MathUtils.clamp(cam.zoom*r,.72,cam===ortho?5:2.5);cam.updateProjectionMatrix();draw()}
function fail(e){console.error(e);failed=true;ready=false;id('loading').hidden=true;select(index,mode)}
async function start(){
 try{
 renderer=new T.WebGLRenderer({alpha:true,antialias:true});renderer.setPixelRatio(Math.min(2,devicePixelRatio));renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.shadowMap.autoUpdate=false;
 const c=renderer.domElement;stage.appendChild(c);
 scene=new T.Scene();ortho=new T.OrthographicCamera(-7,7,5,-5,.01,120);persp=new T.PerspectiveCamera(68,1,.022,65);
 ctrl=new OrbitControls(ortho,c);ctrl.enabled=false;ctrl.minZoom=.72;ctrl.maxZoom=5;ctrl.minPolarAngle=.00001;ctrl.maxPolarAngle=1.34;ctrl.addEventListener('change',draw);
 light=new T.DirectionalLight(0xfff0d9,2.19);light.position.set(-1,13,7.5);light.target.position.set(5,0,3.5);
 light.shadow.mapSize.set(2048,2048);Object.assign(light.shadow.camera,{left:-8,right:8,top:8,bottom:-8,near:.5,far:32});light.shadow.camera.updateProjectionMatrix();light.shadow.bias=-.00018;light.shadow.normalBias=.012;light.shadow.radius=3.5;
 fill=new T.DirectionalLight(0xfff6ee,.66);fill.position.set(4,4,-6);
 scene.add(light,light.target,fill,hemi=new T.HemisphereLight(0xfffefa,0xe8dace,1.67));
 shadow=new T.Mesh(new T.PlaneGeometry(80,80),new T.ShadowMaterial({color:0x182b21,opacity:.17}));shadow.rotation.x=-Math.PI/2;shadow.position.y=-.18;shadow.receiveShadow=true;scene.add(shadow);
 for(let [x,y,z,col,p] of [[6.24,1.57,.802,0x226dff,1.72],[6.21,1.39,2.26,0xa12fff,1.26],[5.16,1.89,1.89,0x873fff,.88]]){let lamp=new T.PointLight(col,p,2.5);lamp.position.set(x,y,z);lamp.visible=false;accents.push(lamp);scene.add(lamp)}
 const loader=new GLTFLoader();house=(model?await loader.parseAsync(Uint8Array.from(atob(model),c=>c.charCodeAt(0)).buffer,''):await loader.loadAsync('./home.glb')).scene;
 house.traverse(o=>{if(!o.isMesh)return;o.receiveShadow=true;o.castShadow=!o.material.transparent;o.material.side=T.DoubleSide;if(o.material.transparent)o.material.depthWrite=false;if(o.material.metalness>.45)o.material.metalness=.34});
 scene.add(house);ready=true;id('loading').hidden=true;
 new ResizeObserver(resize).observe(stage);c.addEventListener('webglcontextlost',()=>fail('WebGL context lost'));
 c.onpointerdown=e=>{if(index===9)return;c.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,yaw,pitch]};
 c.onpointermove=e=>{if(!drag||index===9)return;yaw=drag[2]+(e.clientX-drag[0])*.0048/cam.zoom;pitch=T.MathUtils.clamp(drag[3]+(e.clientY-drag[1])*.0048/cam.zoom,-1.42,1.42);turn()};
 c.onpointerup=c.onpointercancel=()=>{drag=null};c.addEventListener('wheel',e=>{if(index===9)return;e.preventDefault();magnify(Math.exp(-.0012*e.deltaY))},{passive:false});
 select(index,mode)
 }catch(e){fail(e)}
}
const initial=views.findIndex(v=>v[0]===decodeURIComponent(location.hash.slice(1)));select(initial<0?0:initial,'photo');start();
