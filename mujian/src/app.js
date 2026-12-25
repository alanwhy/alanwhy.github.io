import {Reflector} from 'three/examples/jsm/objects/Reflector.js';
import * as T from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const $=s=>document.querySelector(s), id=s=>$('#'+s), stage=id('stage'), marks=id('marks'), still=id('still'), footer=$('footer');
const data=[
['客厅','把地毯留给孩子','沙发前留出整块地毯，坐着看孩子搭积木也能照看全场。窗边换上收式罗马帘，帘布不落地，回充路径不穿过游戏区。','地毯|约 2.28 × 1.96 m|沙发宽|约 2.25 m|电视|约 65 英寸','沙发中线相对电视向餐厅偏约 58 cm，靠窗座更正对屏幕。右端座偏向阅读，先试坐确认视角。'],
['男孩房','从玩耍到写作业','沿实墙摆一张两米长的单人床，床下两抽收纳。靠窗的升降桌和独立书柜用到小学高年级，短护栏可拆。白灰配原木，只留赛车挂画和小车模型。','原图面积|8.89 ㎡|床垫|1.00 × 2.00 m|书桌|1.49 × 0.64 m','桌高随孩子身高调整。门边增加书包挂钩，靠床头的小衣柜朝房门开启。'],
['电竞房','白天办公，晚上开黑','胡桃木长桌分成两个独立机位，主机靠两端，显示器侧对窗。深灰吊柜收起备用线材，椅背后的窄柜放手柄和游戏盒。进入三维看房可切换灯光。','原图面积|7.41 ㎡|桌面|3.04 × 0.70 m|每人桌宽|约 1.52 m','两把椅子同时拉开会占用过道，外设柜采用薄柜。入口完全敞开，没有玻璃门和地轨，声音会传到客餐厅。'],
['主卧','从床头到窗边','浅木护墙连起两边的小圆几，吊灯腾出台面。床下改为上掀式床箱，右侧保留通顶衣柜。窗边凹位留给阅读坐台。','原图面积|12.7 ㎡|床垫|1.80 × 2.00 m|衣柜长|约 2.15 m','图示床右侧至衣柜约 54 厘米，比较紧。若更看重通行，可将床宽改为 1.6 米。'],
['餐厅','三个人的卡座','靠墙卡座坐两人，桌端加一把单椅。卡座下收餐垫和纸巾，顶柜收节日餐具。桌子对面直接通往双人电竞房。','桌面|1.44 × 0.75 m|卡座宽|约 1.74 m|桌边至电竞房|约 0.93 m','冰箱移入厨房后，原来的位置整合为玄关鞋柜。'],
['厨房','冰箱也在厨房里','沿同一面墙从入口往里依次安排双眼灶、备菜板、水槽和窄款冰箱。右墙留空，端菜时不用绕开家具。','冰箱机身宽|暂按 60 cm|操作台长|约 1.89 m|备菜净宽|约 55 cm','冰箱前方约 83 厘米。选型前核对开门、抽屉、散热间距和窗扇开启范围，烟道及给排水以实测为准。'],
['电视墙','落地柜与手办墙','靠窗一端做带灯展示柜。下方四只落地抽屉收玩具，电视上方的四个柜子收低频用品，右侧留出卧室门口。','柜宽|约 2.49 m|柜体深度|约 38 cm|柜高|约 48 cm','电视柜底部封闭落地。手办柜采用玻璃门防尘，电竞房入口保持敞开。'],
['外置洗手台','洗漱和洗衣并排','洗手台在卫生间门外，带灯镜柜收牙刷和护肤品。下方改成三抽收纳，旁边只放一台滚筒洗衣机，上方留清洁用品柜。','台面宽|约 68 cm|过道余宽|约 88–91 cm|台面高度|约 86 cm','洗衣机开门或有人洗漱时，会占用通往男孩房的过道。需核对现场给排水、插座及背管。'],
['卫生间','湿区留给淋浴和坐便','洗手台移到门外，室内保留坐便器和靠窗的淋浴区。半幅玻璃挡水，右侧留给进出和擦身。','原图面积|约 2.76 ㎡|淋浴进深|约 76 cm|内宽|约 1.56 m','门扇按打开状态示意。坑距、淋浴隔断和地漏位置待实测。'],
['全屋','三口之家的日常','从玄关进来，右手是厨房，往左是卡座和客厅。两个工位安排在开放式电竞房。选择收纳或窗位，可在全屋图上逐一查看。','布局|两卧 · 电竞房 · 一厨一卫|主材|浅橡木、棉麻、米白墙|暂定净高|2.70 m','根据所给平面图建立的概念方案，方向与原图一致。门窗、梁柱及管线未经实测，尺寸仅供布局讨论。'],
['水箱基站','给回充留一条直路','科沃斯 X1S PRO 放在坐下看电视时的左手边。基站靠墙落地，只留电源，顶部完全敞开，方便掀盖提取清水箱和污水箱。','左、右各留|约 55.5 cm|前方需留|至少 1.50 m|基站宽度|暂按 45 cm','参考说明书第 12 页，左右各留 50 cm，避开直晒。先复尺、试跑回充。切换三维看房，点「查看净空」看预留范围。'],
['飘窗','窗边留一个座位','保留主卧外墙两侧的凸墙，在中间凹位加石材窗台、亚麻薄坐垫和可移动靠枕。两扇玻璃窗均按原图开口建模。','窗宽|约 1.75 m|坐台进深|暂按 0.63 m|窗台高|暂按 0.45 m','飘窗结构、实际窗扇分格与开启方式待量房。室外树木和楼景是氛围示意。'],
['玄关','出门前的最后一步','面向大门，右边是通顶鞋柜，左边是全身镜。鞋柜中段留钥匙盘，底下两双常穿鞋不用开柜就能拿。','鞋柜宽|约 1.05 m|柜深|约 37 cm|全身镜|约 74 × 194 cm','柜体贴墙布置，保留大门门洞。实际鞋码、门套和入户开门方式待核对。'],
['展示柜','电视旁的十五个位置','五层灯光展示柜，每层放三件中小手办。玻璃防尘门和深色背板突出藏品，最上方留封闭柜。','手办陈列|5 层 × 3 件|柜体宽|约 53 cm|层间净高|约 32 cm','模型按 15 件示意，手办造型为原创占位。可按底座和实际高度调整层板，效果图中的款式和数量仅作参考。'],
['沙发两侧','左手换水，右手读书','坐在沙发上看电视，左手靠窗是水箱基站，右手是大人的阅读角。这张图从电视墙拍向沙发，画面左右刚好相反。','窗边预留|1.56 m|窄扶手沙发|2.25 m|阅读角|0.62 m','按墙长 4.43 m 试排。沙发比上一版缩短 40 cm，两扶手之间约 1.95 m。点下方「水箱基站」或「阅读角」看细节。'],
['阅读角','把右端座留给读书','坐下后，右手就能拿到书和杯子。书几分两层，常读的放上层，整套书放下层。灯座藏在书几背后，灯头从右肩上方伸过来。','书几宽 × 深|50 × 40 cm|台面高|71 cm|灯口离地|约 1.48 m','建议选可调光、防眩灯头和稳固底座。孩子玩耍时热饮移到餐桌。三维看房里可以开关阅读灯。']
];
const order=[9,14,10,15,0,6,13,2,1,12,4,5,7,8,3,11], roomTags=[[12,7.8,5.02],[14,2.22,5.25,'客厅'],[4,5.31,4.78],[3,2.15,1.54],[2,5.41,1.51],[1,10.42,1.51],[8,7.73,.83],[7,7.72,2.68],[5,10.48,3.97]];
const storageTags=[[13,1.37,3.61,'手办展示柜'],[12,7.63,5.36,'鞋柜与出门镜'],[4,5.39,5.24,'餐柜与卡座'],[3,2.72,1.27,'床箱与衣柜'],[1,10.6,1.63,'床下双抽'],[2,5.38,1.36,'外设柜'],[10,.78,6.6,'水箱基站'],[15,4.11,6.46,'阅读角'],[5,10.56,3.57,'厨房吊柜']];
const windowTags=[[11,.41,1.26,'主卧飘窗'],[2,5.57,0,'电竞房窗'],[8,7.32,.01,'卫生间窗'],[1,11.78,1.36,'男孩房窗'],[5,11.78,4.06,'厨房窗'],[0,.08,5.4,'客厅窗']];
let mirrors=[],labels=roomTags,night=true,accents=[],hemi,fill;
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
let clearance=false, guides, reading=true, lamp, bulb;
function select(i,how=mode==='orig'?'photo':mode){
 clearance=false;
 index=i;mode=failed&&how==='live'?'photo':how; const k=order.indexOf(i),d=data[i],photo=mode==='photo',orig=mode==='orig',live=mode==='live';
 for(let name of ['live','photo','orig'])id(name).classList.toggle('on',mode===name);
 $('aside').classList.remove('open');$('aside').scrollTop=0;
 id('page').textContent=orig?'户型底图':d[0]+'　/　'+String(k+1).padStart(2,'0')+' · '+order.length;
 id('mobtitle').textContent=orig?'原始户型':d[0]+' · '+d[1];
 $('h1').textContent=orig?'原始户型':d[1];id('copy').textContent=orig?'右下方按厨房布置，上方中间为卫生间。保留原图方向和主要开口，左上为主卧，右上为男孩房。':d[2];
 let a=(orig?'比例依据|图中标注与轮廓|净高|暂按 2.70 m|图纸性质|原始截图':d[3]).split('|');$('dl').innerHTML=[0,2,4].map(j=>'<div><dt>'+a[j]+'</dt><dd>'+a[j+1]+'</dd></div>').join('');
 id('note').textContent=orig?'截图的面积和部分边长不完全对应。三维模型保留近似关系，不能据此下单施工。':d[4];
 map.forEach(el=>el.classList.toggle('active',!orig&&+el.dataset.i===([6,10,13,14,15].includes(i)?0:i===12?7:i===11?3:i)));
 document.querySelectorAll('#map text').forEach((t,j)=>t.classList.toggle('active',map[j].classList.contains('active')));
 id('eye').style.display=(orig||i===9)?'none':'';id('eye').setAttribute('cx',20*views[i][1][0]);id('eye').setAttribute('cy',20*views[i][1][1]);
 [...footer.children].forEach((el,j)=>el.classList.toggle('on',j===k&&!orig));
 let item=footer.children[k];if(item.offsetLeft<footer.scrollLeft||item.offsetLeft+item.offsetWidth>footer.clientWidth+footer.scrollLeft)footer.scrollLeft=item.offsetLeft-footer.clientWidth/2+item.offsetWidth/2;
 $('.tools').hidden=!live;still.hidden=live;id('large').hidden=live||!stage.requestFullscreen;
 if(!live){still.src=orig?original:photosrc(i);still.alt=orig?'用户提供的原图':d[0]+'效果图'}
 id('tip').hidden=!live&&!failed;id('tip').textContent=failed?'当前未启用 WebGL，展示离线效果图':i===9?'拖动旋转 · 滚轮缩放 · 点击房间进入':'拖动环顾 · 滚轮缩放 · 点击鸟瞰返回全屋';
 marks.hidden=!live||i!==9||!showTags;for(let t of ['storage','window','tags'])id(t).hidden=i!==9;
 id('day').hidden=![2,10,14,15,0].includes(i);id('info').hidden=!photo;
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
id('day').onclick=()=>{
 if(index===10){clearance=!clearance;if(ready)reset();return}
 if(index===2)night=!night;else reading=!reading;
 lighting();draw()
};
function floorGuide(){
 const c=document.createElement('canvas');c.width=900;c.height=1260;
 const g=c.getContext('2d');g.scale(600,600);
 g.fillStyle='#198d7544';g.fillRect(.025,.04,1.45,2.034);
 g.strokeStyle='#166251';g.lineWidth=.009;g.setLineDash([.029,.015]);g.strokeRect(.025,.04,1.45,2.034);g.setLineDash([]);
 function line(x,z,X,Z,label){
   g.save();g.translate(x,z);g.rotate(Math.atan2(Z-z,X-x));const L=Math.hypot(X-x,Z-z);
   g.fillStyle='#124d42';g.fillRect(0,-.004,L,.008);
   for(let i of [0,L])g.fillRect(i,-.034,.009,.068);
   g.fillRect(L/2-.157,-.067,.314,.134);
   g.translate(L/2,0);g.scale(1/600,1/600);g.font='bold 43px Arial';g.textAlign='center';g.textBaseline='middle';g.fillStyle='white';g.fillText(label,0,0);g.restore();
 }
 line(.025,1.8,.525,1.8,'50 cm');line(.975,1.8,1.475,1.8,'50 cm');line(.75,.04,.75,1.54,'1.5 m');
 const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;
 const mesh=new T.Mesh(new T.PlaneGeometry(1.5,2.1),new T.MeshBasicMaterial({map:tex,transparent:true,depthWrite:false}));
 mesh.rotation.x=-Math.PI/2;mesh.position.set(.78,.008,5.955);mesh.visible=false;return mesh
}
function lighting(){
 const gaming=index===2&&night;id('day').textContent=index===10?(clearance?'返回基站':'查看净空'):index===2?(gaming?'切换办公灯':'切换电竞灯'):(reading?'关闭阅读灯':'打开阅读灯');
 if(!ready)return;
 light.intensity=gaming?.21:index===9?1.84:1.72;hemi.intensity=gaming?.61:1.67;fill.intensity=gaming?.12:.66;
 accents.forEach(x=>x.visible=gaming);
 lamp.visible=reading&&index!==9&&!clearance;
 if(bulb)bulb.emissiveIntensity=reading?3.5:0;
 if([14,15,0].includes(index)){hemi.intensity=1.14;light.intensity=1;fill.intensity=.43}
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
 if(clearance)width=Math.max(3.1,3.22*aspect);
 ortho.left=-width/2;ortho.right=width/2;ortho.top=width/aspect/2;ortho.bottom=-ortho.top;ortho.updateProjectionMatrix();
 persp.aspect=aspect;persp.fov=Math.min(94,2*Math.atan(18/Math.max(13,views[index][3])/Math.min(aspect,1.5))*180/Math.PI);persp.updateProjectionMatrix();draw()
}
function reset(){
 let all=index===9||clearance;cam=all?ortho:persp;guides.visible=clearance;
 if(index===10)id('tip').textContent=clearance?'建议最小净空 · 绿色区域内不摆杂物':'拖动环顾 · 滚轮缩放 · 查看净空';
 house.traverse(o=>{if(o.isMesh)o.visible=!all||(!o.userData.upper&&!/^[UC]_/.test(o.name))});
 mirrors.forEach((m,k)=>m.visible=k===0?[12,4,5].includes(index):[7].includes(index));lighting();light.castShadow=all;shadow.visible=all;renderer.shadowMap.needsUpdate=true;
 cam.zoom=1;cam.updateProjectionMatrix();
 if(clearance){ortho.position.set(1.20,9,5.8051);ortho.lookAt(1.20,0,5.805)}
 else if(all){ctrl.target.set(5.87,.45,3.5);ortho.position.set(...(plan?[5.87,24,3.5001]:[3.4,21,14]));ctrl.enableRotate=!plan;ctrl.update()}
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
 const loader=new GLTFLoader();house=(model?await loader.parseAsync(Uint8Array.from(atob(model),c=>c.charCodeAt(0)).buffer,''):await loader.loadAsync('./home.glb?v=4')).scene;
 house.traverse(o=>{if(!o.isMesh)return;o.receiveShadow=true;o.castShadow=!o.material.transparent;o.material.side=T.DoubleSide;if(o.material.transparent)o.material.depthWrite=false;if(o.material.metalness>.45)o.material.metalness=.34});
 lamp=new T.PointLight(0xffb566,1.05,1.74);lamp.position.set(3.69,1.394,6.502);
 house.traverse(o=>{if(o.isMesh&&o.name.startsWith('阅读光源')){o.material=o.material.clone();bulb=o.material}});
 guides=floorGuide();scene.add(house,lamp,guides);
 for(let [x,y,z,w,h,a] of [[8.416,1.109,5.014,.742,1.938,-Math.PI/2],[7.107,1.585,3.051,.615,.858,Math.PI/2]]){
 const mirror=new Reflector(new T.PlaneGeometry(w,h),{color:0xe4e6e7,textureWidth:640,textureHeight:800,clipBias:.002,multisample:0});
 mirror.position.set(x,y,z);mirror.rotation.y=a;mirrors.push(mirror);scene.add(mirror)}
 ready=true;id('loading').hidden=true;
 new ResizeObserver(resize).observe(stage);c.addEventListener('webglcontextlost',()=>fail('WebGL context lost'));
 c.onpointerdown=e=>{if(index===9||clearance)return;c.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,yaw,pitch]};
 c.onpointermove=e=>{if(!drag||index===9)return;yaw=drag[2]+(e.clientX-drag[0])*.0048/cam.zoom;pitch=T.MathUtils.clamp(drag[3]+(e.clientY-drag[1])*.0048/cam.zoom,-1.42,1.42);turn()};
 c.onpointerup=c.onpointercancel=()=>{drag=null};c.addEventListener('wheel',e=>{if(index===9)return;e.preventDefault();magnify(Math.exp(-.0012*e.deltaY))},{passive:false});
 select(index,mode)
 }catch(e){fail(e)}
}
const initial=views.findIndex(v=>v[0]===decodeURIComponent(location.hash.slice(1)));select(initial<0?14:initial,'photo');start();