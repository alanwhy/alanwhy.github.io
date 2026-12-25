import bpy, os, random, math, sys, json
from mathutils import Vector,Quaternion
from math import pi,cos,sin,sqrt
import numpy as np
D=os.path.dirname(os.path.abspath(__file__))
O=os.path.abspath(D+'/../../outputs/木间四版')
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.unit_settings.system='METRIC'
rng=random.Random(415)
u=rng.uniform
def pt(x,y,z): return Vector((x,-y,z))
def rgb(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])
def collection(t):
    global coll
    coll=bpy.data.collections.get(t)
    if not coll:
        coll=bpy.data.collections.new(t); S.collection.children.link(coll)
def obj(n,d,pos):
    o=bpy.data.objects.new(n,d);coll.objects.link(o);o.location=pt(*pos);return o
def geom(n,v,f,m,pos=(0,0,0),smooth=False):
    d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();d.materials.append(m)
    if smooth:
        for p in d.polygons:p.use_smooth=True
    return obj(n,d,pos)
def box(n,x,y,z,a,b,c,m,r=0,ang=0):
    A=a/2;B=b/2;C=c/2
    v=[(-A,-B,-C),(A,-B,-C),(A,B,-C),(-A,B,-C),(-A,-B,C),(A,-B,C),(A,B,C),(-A,B,C)]
    f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=geom(n,v,f,m,(x,y,z));o.rotation_euler.z=ang
    if m.get('tex'):
        uv=o.data.uv_layers.new();i=0;du=u(0,1);dv=u(0,1)
        for j,face in enumerate(f):
            k,l=[(0,1),(0,1),(0,2),(1,2),(0,2),(1,2)][j]
            if [a,b,c][k]<[a,b,c][l]:k,l=l,k
            for h in face:
                uv.data[i].uv=(v[h][k]/2.25+du,v[h][l]/1.34+dv);i+=1
    if r:
        mod=o.modifiers.new('圆角','BEVEL');mod.width=min(r,.49*min(a,b,c));mod.segments=4 if r>.025 else 2;mod.harden_normals=True
        o.modifiers.new('法线','WEIGHTED_NORMAL')
    return o
def panel(n,x1,y1,x2,y2,bot,top,m,r=0):
    return box(n,(x1+x2)/2,(y1+y2)/2,(bot+top)/2,x2-x1,y2-y1,top-bot,m,r)
def lathe(n,x,y,z,prof,m,N=32):
    v=[];f=[]
    for j,(h,r) in enumerate(prof):
        for i in range(N):
            t=2*pi*i/N;v.append((r*cos(t),r*sin(t),h))
            if j:
                a=(j-1)*N+i;b=(j-1)*N+(i+1)%N;f.append((a,b,b+N,a+N))
    f+=[tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))]
    o=geom(n,v,f,m,(x,y,z),True)
    for p in o.data.polygons[-2:]:p.use_smooth=False
    return o
def cyl(n,x,y,z,r,h,m,N=32,bevel=0):
    t=min(bevel,r*.45,h*.45)
    return lathe(n,x,y,z,[(-h/2,r-t),(-h/2+t,r),(h/2-t,r),(h/2,r-t)] if t else [(-h/2,r),(h/2,r)],m,N)
def rod(n,p,q,r,m,R=None,N=12):
    v=pt(*q)-pt(*p);o=lathe(n,*p,[(0,r),(v.length,R if R!=None else r)],m,N);o.rotation_mode='QUATERNION';o.rotation_quaternion=v.to_track_quat('Z','Y');return o
def sp(a,e):return math.copysign(abs(a)**e,a)
def soft(n,x,y,z,a,b,c,m,e=.54,angle=0,tilt=0,N=32,wr=0):
    v=[];f=[];M=N//2
    for j in range(M+1):
        t=pi*(j/M-.5)
        for i in range(N):
            p=2*pi*i/N;d=sp(cos(t),e)
            X=d*sp(cos(p),e);Y=d*sp(sin(p),e);Z=sp(sin(t),e)
            z1=c*Z/2+wr*(sin(X*19+Y*4)+.5*sin(28*Y-X*5))*(abs(X*Y)+.18)
            v.append((a*X/2,b*Y/2,z1))
            if j:
                k=(j-1)*N+i;l=(j-1)*N+(i+1)%N;f.append((k,l,l+N,k+N))
    o=geom(n,v,f,m,(x,y,z),True);o.rotation_euler=(tilt,0,angle);return o
def ball(n,x,y,z,a,b,c,m,angle=0):return soft(n,x,y,z,a,b,c,m,1,angle,N=20)
def mat(n,col,rough=.56,metal=0,emit=0,tex=None,bump=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;nodes=m.node_tree.nodes;link=m.node_tree.links.new
    p=nodes.get('Principled BSDF');bs=p.inputs
    m.diffuse_color=(*rgb(col),1);bs['Base Color'].default_value=m.diffuse_color
    bs['Roughness'].default_value=rough;bs['Metallic'].default_value=metal
    if emit:bs['Emission Color'].default_value=m.diffuse_color;bs['Emission Strength'].default_value=emit
    if tex:
        image=nodes.new('ShaderNodeTexImage');image.image=tex;link(image.outputs['Color'],bs['Base Color']);m['tex']=1
    if bump:
        texco=nodes.new('ShaderNodeTexCoord');noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=bump
        link(texco.outputs['Object'],noise.inputs['Vector']);b=nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.24;b.inputs['Distance'].default_value=.003
        link(noise.outputs[0],b.inputs['Height']);link(b.outputs['Normal'],bs['Normal'])
    return m
def wood(n,h):
    N=768; y,x=np.mgrid[:N,:N]/N*2*pi
    v=y+.011*np.sin(x*2+y*4)+.005*np.cos(x*3-y*11)+.012*np.sin(x+y*8)
    f=1+.035*np.sin(v*42)+.018*np.sin(v*123)+.045*np.sin(v*15)+.018*np.sin(v*249)+.014*np.cos(y*6)
    f-=.066*(np.sin(66*v+np.sin(13*v)*4)>.77)
    f+=np.random.default_rng(474).normal(0,.021,(N,N))
    p=np.ones((N,N,4),np.float32);p[:,:,:3]=np.clip(f[:,:,None]*np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]),0,1)
    im=bpy.data.images.new(n,N,N,alpha=False);im.pixels.foreach_set(p.ravel());im.pack()
    return mat(n,h,.48,tex=im)
H=2.70
wall=mat('米灰石膏','f1ebdf',bump=95);white=mat('暖白烤漆','f6f3e9',.42);cream=mat('羊绒白','e4dbca')
grey=mat('砂岩','beb4a2',bump=65);base=mat('剖面','92897c');dark=mat('碳黑','302f2a',.33);black=mat('玻璃黑','161a1e',.21)
oak=wood('白橡','c39768');ash=wood('浅橡','dfbd93');nut=wood('烟熏木','986746')
linen=mat('亚麻','eee3cf',.85,bump=370);oat=mat('麦芽','cfbea5',.8,bump=360);moss=mat('鼠尾草','88947b',.83,bump=320);green=mat('橄榄叶','4e6446');lightgreen=mat('新叶','86985a')
rust=mat('赤陶','b46140',.66,bump=180);honey=mat('蜜糖','d99846');blue=mat('雾蓝','78969c');gold=mat('古铜','bd915a',.34,.66);steel=mat('拉丝银','aaa99f',.29,.68);tile=mat('岩板','dfdcd1',.38,bump=47)
lamp=mat('乳白灯罩','ffdea3',.54,emit=3);lit=mat('暖灯带','ffd089',emit=6);sky=mat('窗外天光','ecf4ff',emit=2.8)
glass=mat('清玻','b5cdcc',.15);glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.14
books=[moss,honey,cream,blue,rust,nut,white,grey]
def area(n,p,q,w,size,col=(1,.85,.66),h=0):
    l=bpy.data.lights.new(n,'AREA');l.energy=w;l.shape='DISK' if not h else 'RECTANGLE';l.size=size;l.color=col
    if h:l.size_y=h
    o=obj(n,l,p);o.rotation_euler=(pt(*q)-pt(*p)).to_track_quat('-Z','Y').to_euler();return o
def point(x,y,z,w,r=.16):
    l=bpy.data.lights.new('柔光','POINT');l.energy=w;l.shadow_soft_size=r;l.color=(1,.66,.36);return obj('柔光',l,(x,y,z))
def vase(x,y,z,s,m=cream,leaves=False):
    lathe('陶器',x,y,z,[(0,.077*s),(.045*s,.10*s),(.14*s,.103*s),(.19*s,.083*s),(.225*s,.04*s),(.26*s,.036*s),(.265*s,.032*s),(.22*s,.029*s)],m)
    if leaves:
        for i in range(6):
            a=i*2.4;h=u(.41,.68)*s;t=u(.08,.22)*s
            X=x+t*cos(a);Y=y+t*sin(a)
            rod('枝',(x,y,z+.223*s),(X,Y,z+h),.002*s,green)
            for j in range(3):
                k=j*.21;v=a+(-1)**j
                o=ball('叶',X-k*t*cos(a)+.036*s*cos(v),Y-k*t*sin(a)+.036*s*sin(v),z+h-k*(h-.225*s),.104*s,.044*s,.009*s,green if j%2 else lightgreen,-v)
                o.rotation_euler.y=-.45
def stack(x,y,z,s=1,count=3):
    for i in range(count):
        a=u(-.16,.16);m=rng.choice(books)
        box('书封',x,y,z+.017*s,.28*s,.20*s,.034*s,m,.004,a)
        box('书页',x+.004*s,y+.005*s,z+.017*s,.278*s,.192*s,.024*s,linen,.001,a);z+=.035*s
def art(x,y,z,w,h,side=1):
    # Artwork on a wall, facing the front or the back of the plan
    box('橡木画框',x,y,z,w,.044,h,nut,.009)
    box('画纸',x,y+side*.024,z,w-.032,.008,h-.032,linen)
    def spot(dx,dz,a,b,m,k):
        ball('拼色版画',x+dx*w,y+side*(.029+.003*k),z+dz*h,w*a,.004,h*b,m)
    spot(.16,.20,.32,.32*w/h,honey,0);spot(-.13,-.016,.48,.56,moss,1);spot(.10,-.17,.50,.35,rust,2);spot(-.1,-.254,.44,.20,oak,3)
    for i in range(6):rod('画线',(x+(.12+i*.03)*w,y+side*.046,z-.31*h),(x+(.12+i*.03)*w,y+side*.046,z+.008*h),.0035,nut)
def shade(x,y,z,r):
    rod('吊线',(x,y,H),(x,y,z+.12),.005,dark)
    cyl('顶盘',x,y,H-.015,.076,.03,cream)
    lathe('吊灯',x,y,z,[(0,r),(.017,r),(.033,r*.91),(.063,r*.75),(.111,r*.53),(.14,r*.33),(.15,r*.12)],white,56)
    cyl('柔光面',x,y,z-.003,r*.94,.009,lamp,48)
    cyl('木灯头',x,y,z+.17,.04,.085,nut,32,.008);point(x,y,z-.08,22)
def curtain(x,y,width,side=1):
    N=84;v=[];f=[]
    for j in range(13):
        t=j/12
        for i in range(N+1):
            a=i/N;k=2*pi*a*7+.25*sin(6*a+4*t)
            v.append((x+side*(.056*cos(k)+.012*sin(2*k)+.018*t),-y-(a-.5)*width*(1+.16*t),H-.04-t*(H-.094+.014*cos(k))))
            if j and i:
                b=j*(N+1)+i;f.append((b-N-2,b-N-1,b,b-1))
    geom('落地棉麻帘',v,f,linen,smooth=True)
collection('01 地面与轮廓')
def slab(x,y,X,Y):
    panel('基座',x,y,X,Y,-.17,-.025,base,.008)
slab(-.15,-.18,11.92,4.73);slab(-.15,4.73,8.68,5.66);slab(-.15,5.66,7.12,5.9);slab(-.15,5.9,4.61,7.19)
def planks(a,b,c,d):
    y=b
    while y<d-.0001:
        e=min(d,y+.184);x=a;end=x+u(.44,1.74)
        while x<c-.001:
            end=min(c,end)
            if c-end<.13:end=c
            panel('橡木地板',x+.0005,y+.0005,end-.0005,e-.0005,-.025,0,rng.choice([ash,ash,ash,oak]),.0007)
            x=end;end+=1.8
        y=e
planks(0,0,6.84,3.39);planks(8.56,0,11.78,2.97);planks(0,3.39,6.84,5.55);planks(0,5.55,4.43,7.01)
def tiles(a,b,c,d):
    x=a
    while x<c:
        y=b
        while y<d:
            panel('石纹砖',x+.001,y+.001,min(x+.60,c)-.001,min(y+.60,d)-.001,-.025,0,tile,.001);y+=.6
        x+=.6
tiles(6.84,0,8.59,5.55);tiles(8.59,2.97,11.78,4.56)
collection('02 墙体与洞口')
def W(a,b,c,d,z=0,h=H,m=wall):
    if z<1.03:panel('W_墙体',a,b,c,d,z,min(h,1.03),m,0)
    if h>1.03:panel('U_墙体',a,b,c,d,max(1.03,z),h,m,0)
def door(a,b,c,d):
    W(a,b,c,d,2.23)
    if c-a>d-b:
        for x in (a+.02,c-.02):box('U_门套',x,(b+d)/2,1.115,.04,d-b+.035,2.23,oak,.004)
    else:
        for y in (b+.02,d-.02):box('U_门套',(a+c)/2,y,1.115,c-a+.035,.04,2.23,oak,.004)
    panel('U_门楣',a,b,c,d,2.19,2.24,oak)
frame=mat('钛灰铝材','535453',.32,.32)
glaze=mat('窗玻璃','b2d5e1',.09);glaze.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.17
def window(a,b,c,d,sill,dx,dy,power):
    W(a,b,c,d,0,sill-.032);W(a,b,c,d,2.43)
    x=(a+c)/2;y=(b+d)/2;h=2.43-sill;z=2.43-h/2;L=max(c-a,d-b)
    def part(n,t,Z,w,H,m,offset=0,depth=.06):
        return box(n,x+t*abs(dy)-dx*offset,y+t*abs(dx)-dy*offset,Z,w if dy else depth,depth if dy else w,H,m,.002)
    N=2 if L>.76 else 1
    for t in [-L/2+.025,L/2-.025]+([0] if N==2 else []):part('U_窗框',t,z,.05,h-.104,frame)
    for t in [sill+.026,2.404]:part('U_横框',0,t,L,.052,frame)
    for k in range(N):
        t=L/N*(k+.5)-L/2
        o=part('U_中空玻璃',t,z,L/N-.046,h-.101,glaze,.006,.009);o.visible_shadow=False
        for j in [-1,1]:
            part('U_压条',t+j*(L/N*.5-.039),z,.021,h-.105,frame,-.024,.036)
            part('U_压条',t,z+j*(h/2-.064),L/N-.066,.02,frame,-.025,.032)
        if k==0:
            r=t+L/N/2-.048
            part('U_执手座',r,z,.028,.082,steel,-.055,.036)
            part('U_窗把手',r,z-.038,.017,.133,dark,-.082,.022)
    part('U_窗景',0,z,L,h,sky,.116,.014).visible_shadow=False
    area('窗光',(x+dx*.135,y+dy*.135,z),(x+dx*2,y+dy*2,z-.52),power,L,(1,.94,.83),h)
    panel('W_窗台',a-.031,b-.031,c+.031,d+.031,sill-.032,sill,ash,.005)
    part('W_下窗框',0,sill+.006,L,.012,frame,0,.086)
W(-.15,-.18,4.86,0);window(4.86,-.18,6.28,0,.84,0,1,250);W(6.28,-.18,6.98,0);window(6.98,-.14,7.65,0,1.45,0,1,64);W(7.65,-.14,11.92,0)
W(-.15,0,.68,.40);window(-.15,.40,.04,2.15,.45,1,0,350);W(-.15,2.15,.68,3.98);W(-.15,3.98,0,4.4)
window(-.15,4.4,0,6.41,.35,1,0,470);W(-.15,6.41,0,7.19);W(0,7.01,4.61,7.19)
W(11.78,0,11.92,.66);window(11.78,.66,11.92,2.08,.71,-1,0,228);W(11.78,2.08,11.92,3.82);window(11.78,3.82,11.92,4.31,1.01,-1,0,94);W(11.78,4.31,11.92,4.73)
W(8.69,4.56,11.78,4.73);W(8.49,4.46,8.69,5.66);W(4.43,5.55,7.36,5.9);W(4.43,5.90,4.61,7.01);W(8.40,5.55,8.49,5.66)
door(7.36,5.55,8.4,5.67);panel('U_入户门',7.39,5.58,8.37,5.63,.01,2.2,nut,.008)
box('门锁',8.26,5.54,1.04,.07,.04,.31,dark,.012)
W(4.255,0,4.45,3.48);W(.68,3.25,3.25,3.48);door(3.25,3.25,4.255,3.48)
W(6.73,0,6.93,3.48);W(4.45,3.25,4.53,3.48);W(4.53,3.25,6.73,3.48,2.34)
W(8.49,0,8.69,1.91);door(8.49,1.91,8.69,2.876);W(8.49,2.876,11.78,3.065);W(8.49,3.065,9.21,3.47);door(8.49,3.47,8.69,4.46)
W(6.93,1.765,7.63,1.90);door(7.63,1.765,8.49,1.90)
for x,y,w,s in [(.78,.305,.48,1),(.78,2.29,.59,1)]:curtain(x,y,w,s)
collection('03 顶面')
for x,y,X,Y in [(0,0,11.78,4.56),(0,4.56,8.49,5.55),(0,5.55,4.43,7.01)]:
    panel('C_吊顶',x,y,X,Y,H,H+.04,white)
collection('04 客厅 · 亲子区')
# continuous low storage, ribbed oak strip and inset television
panel('电视木饰面',.69,3.482,1.22,3.54,0,H,oak)
for i in range(19):box('细格栅',.705+i*.027,3.55,1.35,.014,.023,H,nut,.002)
panel('电视基层',1.22,3.49,3.235,3.566,.19,2.38,cream,.015)
box('灯槽',2.224,3.55,2.387,1.98,.02,.012,lit)
area('洗墙灯',(2.21,3.58,2.42),(2.21,3.5,2.7),15,1.95,(1,.65,.35),.045)
box('电视',2.11,3.611,1.29,1.467,.066,.842,dark,.019)
box('屏幕',2.11,3.648,1.295,1.442,.01,.812,black,.006)
box('落地电视柜',1.94,3.71,.24,2.49,.377,.48,oak,.009)
for x in [1.017,1.632,2.247,2.862]:box('抽面',x,3.908,.255,.61,.024,.417,ash,.005)
box('音响',2.11,3.78,.523,.68,.085,.074,dark,.026);stack(2.91,3.75,.48,.88)
# Sofa wall: 1.56 m for the dock, 2.25 m for seating, .62 m for reading
box('地毯',2.70,5.235,.009,2.28,1.964,.018,oat,.008)
box('圈绒',2.70,5.235,.018,2.23,1.911,.006,linen,.003)
for i in range(5):
    for x in [1.62,3.78]:box('地毯编纹',x+(.012*i if x<2 else -.012*i),5.235,.022,.006,1.875,.002,oat)
    for y in [4.34,6.13]:box('地毯编纹',2.70,y+(.014*i if y<5 else -.014*i),.022,2.165,.006,.002,oat)
for x in [1.716,3.654]:
    for y in [6.29,6.78]:cyl('圆脚',x,y,.081,.045,.162,nut)
soft('沙发底座',2.685,6.50,.224,2.25,.93,.28,oat,.32)
soft('沙发靠背',2.685,6.859,.575,2.25,.251,.748,linen,.37)
for x in [1.635,3.735]:soft('扶手',x,6.48,.431,.15,.91,.54,linen,.44)
for x in [2.1975,3.1725]:
    soft('坐垫',x,6.393,.429,.979,.79,.244,linen,.39,N=44,wr=.005)
    soft('背包',x,6.665,.757,.98,.253,.633,linen,.47,tilt=.18,N=40,wr=.007)
for x,y,z,m,a in [(1.976,6.38,.755,moss,-.31),(2.28,6.39,.69,oat,.12),(3.413,6.36,.743,rust,.29)]:
    soft('靠枕',x,y,z,.433,.221,.45 if m!=oat else .285,m,.66,a,.23,36,.014)
art(2.685,6.976,1.827,1.18,.95,-1)
collection('14 窗侧 · X1S PRO')
# Bottom of shade kept clear of floor
for i in range(6):box('U_上收罗马帘',.082+.008*i,5.405,2.5-.069*i,.068,2.151,.109,linen,.031)
dock=mat('玄铁','38393d',.32,.23)
lid=mat('钛灰盖板','515153',.36,.27)
ice=mat('回充信号','a5dbfc',emit=3)
x=.78
box('基站托盘',x,6.712,.013,.45,.534,.026,dock,.012)
box('基站背板',x,6.921,.312,.445,.107,.58,dock,.035)
for t in [-1,1]:box('回洗仓',x+t*.207,6.79,.097,.036,.345,.16,dock,.013)
box('集尘盒',x,6.787,.242,.45,.37,.158,dock,.024)
box('分缝',x,6.79,.322,.438,.359,.013,black,.006)
box('水箱仓',x,6.79,.454,.45,.37,.256,dock,.028)
box('铜色提手',x,6.599,.337,.263,.012,.009,gold,.004)
box('箱盖收边',x,6.79,.583,.445,.364,.009,gold,.004)
box('上翻箱盖',x,6.79,.598,.45,.37,.025,lid,.012)
for i in [-1,0,1]:cyl('触控键',x+.035*i,6.654,.612,.009,.003,ice if not i else steel)
box('状态灯',x,6.6,.527,.061,.01,.004,ice,.001)
cyl('扫地机',x,6.598,.064,.181,.081,black,64,.009)
cyl('机身腰线',x,6.598,.092,.182,.005,gold,64)
cyl('主机顶盖',x,6.598,.106,.176,.012,lid,64,.005)
cyl('雷达',x,6.575,.123,.047,.023,black,48,.004)
cyl('雷达顶盖',x,6.575,.135,.044,.003,gold,48)
box('避障模组',x,6.418,.068,.089,.014,.036,dock,.006)
rod('镜头',(x,6.412,.071),(x,6.404,.071),.012,black)
collection('15 沙发端座 · 阅读角')
# Open front two-level side table
for z in [.067,.382,.694]:box('圆角橡木书几',4.11,6.46,z,.50,.40,.032,oak,.015)
for xx in [3.878,4.342]:box('书几侧板',xx,6.46,.38,.028,.391,.61,ash,.012)
box('书几背板',4.11,6.647,.38,.432,.014,.599,nut,.004)
for j,Z in enumerate([.083,.398]):
    a=3.897
    for i,w in enumerate([.034,.043,.028,.035,.021,.041,.038,.024,.03,.042,.03,.029][:6 if j else 12]):
        h=u(.18,.259);d=u(.153,.20);m=rng.choice(books)
        box('读物',a+w/2,6.321+d/2,Z+h/2,w-.001,d,h,m,.003)
        box('书脊烫线',a+w/2,6.32,Z+h*.778,w*.85,.004,.004,gold,.001)
        a+=w
stack(4.215,6.46,.398,.67,4)
stack(4.21,6.521,.71,.79,2)
cyl('杯垫',3.977,6.389,.715,.077,.010,nut,48,.003)
lathe('陶杯',3.977,6.389,.72,[(0,.034),(.008,.041),(.092,.044),(.093,.041),(.013,.038)],cream,56)
cyl('咖啡',3.977,6.389,.802,.041,.002,nut,48)
for i in range(14):
    def arc(k):return (3.939-.03*sin(k*pi/14),6.389,.769+.028*cos(k*pi/14))
    rod('杯把',arc(i),arc(i+1),.005,cream)
cyl('落地灯座',4.193,6.84,.021,.136,.042,dark,48,.009)
rod('立杆',(4.193,6.84,.036),(4.193,6.84,1.581),.014,dark)
rod('黄铜灯臂',(4.217,6.86,1.534),(3.697,6.52,1.694),.012,gold)
ball('万向节',4.193,6.84,1.54,.054,.054,.054,gold)
rod('灯头',(3.697,6.52,1.696),(3.697,6.52,1.618),.021,dark)
lathe('阅读灯罩',3.697,6.52,1.486,[(0,.144),(.026,.141),(.059,.126),(.095,.098),(.131,.054),(.14,.02)],dark,56)
cyl('灯口包边',3.697,6.52,1.486,.144,.008,gold,56)
cyl('阅读光源',3.697,6.52,1.48,.138,.005,lamp,56)
point(3.696,6.52,1.43,6,.104)
area('读书灯',(3.687,6.51,1.457),(3.216,6.21,.72),12,.21,(1,.65,.36))
collection('04 客厅 · 亲子区')
def blocks(x,y,z):
    for i in range(6):
        a=i*2.4;box('积木',x+.20*cos(a),y+.15*sin(a),z+.042,.082,.082,.084,books[i],.009,a)
    for i in range(3):cyl('搭塔',x,y,z+i*.06+.03,.07-i*.012,.06,[rust,honey,ash][i],24,.007)
    ball('木球',x,y,z+.218,.076,.076,.076,moss)
blocks(2.7,5.15,.024)
collection('05 餐厅 · 玄关')
box('卡座',5.384,5.312,.216,1.742,.455,.429,oak,.024)
soft('长坐垫',5.384,5.294,.453,1.741,.48,.099,oat,.39)
soft('靠背',5.384,5.468,.754,1.741,.14,.532,moss,.39)
for i in range(3):box('卡座柜门',4.81+i*.574,5.078,.216,.57,.024,.336,ash,.007)
box('置物搁板',5.38,5.424,1.441,1.604,.24,.045,oak,.008)
art(5.53,5.488,1.84,.52,.724,-1);stack(5.986,5.4,1.465,.94,4)
def chair(x,y):
    for i in [-1,1]:
        for j in [-1,1]:rod('椅腿',(x+i*.21,y+j*.20,.01),(x+i*.151,y+j*.142,.434),.019,nut,.028)
        rod('椅背',(x+i*.168,y-.144,.427),(x+i*.18,y-.213,.821),.018,nut)
    soft('椅垫',x,y,.447,.487,.46,.106,oat,.50)
    soft('曲木椅背',x,y-.203,.77,.487,.092,.176,oak,.52)
def sidechair(x,y):
    before=set(coll.objects)
    chair(x,y)
    for o in set(coll.objects)-before:
        v=o.location-pt(x,y,0);o.location=pt(x,y,0)+Vector((-v.y,v.x,v.z));o.rotation_euler.z+=pi/2
sidechair(4.445,4.775)
soft('圆角餐桌',5.346,4.786,.752,1.438,.745,.071,oak,.27,N=56)
for x in [4.805,5.885]:
    for y in [4.567,5.005]:rod('餐桌腿',(x,y,.01),(x,y,.731),.036,oak,.052)

for x,y in [(4.94,4.624),(5.764,4.624),(5.78,4.939)]:
    lathe('餐盘',x,y,.79,[(0,.07),(.024,.124),(.029,.12),(.008,.076)],white)
    cyl('杯',x+.156,y,.837,.039,.096,cream,32,.004)
shade(5.346,4.79,1.656,.294)
mirror=mat('银镜','eae7e0',.055,.97)
box('入户鞋柜背板',6.823,5.523,1.35,1.049,.044,H,oak,.003)
for x in [6.306,7.33]:box('鞋柜侧板',x,5.363,1.35,.025,.37,H,ash,.003)
for z,h in [(.601,.752),(2.078,1.231)]:
    box('鞋柜柜体',6.819,5.374,z,1,.331,h,ash,.005)
    for x in [6.563,7.073]:box('鞋柜门',x,5.19,z,.503,.028,h-.006,cream,.005)
box('玄关台面',6.82,5.351,.992,1.038,.37,.033,oak,.006)
box('玄关照明',6.82,5.262,1.454,1,.02,.012,lit)
box('鞋柜底灯',6.82,5.262,.219,1,.02,.012,lit)
area('玄关灯',(6.82,5.275,1.438),(6.82,5.367,.99),6,.961,(1,.655,.348),.024)
cyl('钥匙盘',6.809,5.33,1.029,.113,.041,nut,32,.013)
for x in [6.48,6.615,6.964,7.096]:
    soft('常穿鞋',x,5.315,.075,.112,.271,.11,linen if x<6.8 else dark,.62)
    ball('鞋口',x,5.246,.122,.076,.105,.016,grey)
box('全身镜框',8.458,5.014,1.109,.049,.792,1.992,oak,.019)
box('出门镜',8.427,5.014,1.109,.017,.742,1.938,mirror,.007)
collection('06 主卧')
def wardrobe(x,y,L,side):
    box('衣柜柜体',x,y,H/2,.558,L,H,oak,.006)
    for i in range(4):
        Y=y-L/2+L*(i+.5)/4
        box('衣柜门',x+side*.288,Y,1.37,.024,L/4-.005,2.637,cream,.004)
        box('木拉手',x+side*.32,Y+(-1)**i*(L/8-.049),1.11,.034,.023,.535,nut,.008)
wardrobe(3.966,1.087,2.15,-1)
def bed(x,y,w,l,h,child=False):
    frame=ash if child else oak
    box('床身',x,y+l/2,h*.376,w+.075,l+.06,h*.75,frame,.041)
    soft('床垫',x,y+l/2,h*.836,w,l,h*.4,linen,.31)
    soft('床品',x,y+l*.635,h+.067,w+.055,l*.762,.18,linen,.36,N=60,wr=.017)
    soft('翻边',x,y+l*.325,h+.161,w+.075,.262,.12,oat if not child else moss,.45,N=48,wr=.009)
    soft('搭毯',x,y+l*.814,h+.162,w+.1,l*.293,.107,moss if not child else honey,.41,N=48,wr=.015)
    for i in range(0):
        soft('织带',x,y+l*.89+i*.017,h+.211,w-.06,.009,.01,linen,.45,N=36,wr=.004)
    for xx in ([x] if child else [x-w*.238,x+w*.238]):
        for j in range(2):
            soft('枕头',xx,y+.24+j*.106,h+.167+j*.077,.65 if child else .762,.415,.186,linen if j else oat,.61,u(-.07,.07),-.24,40,.009)
    if child:
        for dx in [-.49,.49]:
            box('低床床边',x+dx,y+.498,.30,.039,.984,.33,ash,.013)
        box('床头',x,y,.293,w+.094,.066,.57,ash,.019)
box('床头护墙',2.167,.062,.541,2.955,.119,1.082,oak,.012)
box('床头线灯',2.18,.051,1.09,2.911,.033,.012,lit)
area('向上漫射',(2.18,.067,1.12),(2.18,0,1.62),31,2.89,(1,.67,.4),.055)
soft('软包床头',2.185,.165,.642,1.947,.167,.818,oat,.37)
box('卧室地毯',2.161,1.837,.015,2.715,1.749,.03,oat,.014)
bed(2.18,.208,1.8,2,.498)
for x in [1.084,3.315]:
    cyl('床头几',x,.435,.272,.187,.54,ash,40,.016)
    cyl('桌面',x,.435,.551,.208,.032,nut,40,.006)
stack(3.308,.43,.57,.837,2);vase(1.09,.418,.57,.722,white,False)
shade(1.092,.448,1.255,.16);shade(3.329,.448,1.255,.16)
art(2.193,.034,1.788,.797,.894)
collection('07 男孩房')
cloud=mat('雾灰','abb3bc',.67,bump=170);slate=mat('岩灰','586371',.78,bump=225);red=mat('信号红','ca402c')
box('男孩衣柜',9.049,.301,H/2,.701,.586,H,ash,.006)
for x in [8.874,9.224]:
    box('衣柜门',x,.607,1.37,.346,.022,2.646,white,.004)
    box('拉手',x+(.149 if x<9 else -.149),.631,1.166,.013,.021,.393,slate,.003)
box('U_入门挂板',8.708,1.274,1.14,.036,.952,1.339,cloud,.006)
for y in [.964,1.271,1.589]:
    rod('U_书包挂钩',(8.715,y,1.233),(8.804,y,1.233),.015,oak)
    ball('U_挂钩头',8.799,y,1.233,.042,.041,.054,nut)
box('浅灰下墙',10.53,.023,.599,2.45,.041,1.197,cloud,.004)
box('浅灰下墙压条',10.53,.047,1.206,2.45,.036,.028,slate,.003)
box('储物单床',10.516,.623,.162,2.068,1.08,.324,ash,.022)
box('床头板',9.465,.624,.401,.063,1.079,.801,ash,.021)
soft('灰织物床头',9.52,.624,.624,.098,1.016,.42,slate,.42)
soft('床垫',10.554,.623,.369,2,1.0,.178,white,.341)
soft('格纹被套',10.771,.628,.489,1.602,1.057,.156,cloud,.37,N=48,wr=.009)
soft('白枕',9.805,.622,.558,.463,.752,.21,white,.55,wr=.012)
soft('深灰毯',11.198,.627,.575,.473,1.078,.081,slate,.31,wr=.007)
for x in [10.006,11.022]:
    box('床底抽',x,1.172,.168,1.005,.025,.268,white,.007)
    box('内扣手',x,1.187,.251,.18,.012,.019,slate,.004)
box('可拆护栏',9.901,1.177,.601,.817,.037,.301,ash,.017)
for j in range(5):
    for i in range(2):
        box('方格旗',10.021+j*.085,.056,1.495+i*.086,.085,.019,.086,slate if (i+j)%2 else white)
def car(x,y,z,s):
    box('赛车底盘',x,y,z,.47*s,.097*s,.063*s,red,.021*s)
    soft('赛车座舱',x-.029*s,y,z+.04*s,.191*s,.088*s,.094*s,dark,.48)
    box('尾翼',x-.211*s,y,z+.073*s,.057*s,.165*s,.02*s,red,.005)
    for k in [-1,1]:
        a=x+k*.147*s
        rod('赛车轮',(a,y-.083*s,z-.012*s),(a,y+.083*s,z-.012*s),.063*s,black,N=24)
        rod('轮毂',(a,y-.087*s,z-.012*s),(a,y+.087*s,z-.012*s),.031*s,steel,N=24)
box('赛车画框',10.919,.064,1.722,.924,.047,.48,dark,.009)
box('赛车画心',10.919,.091,1.722,.895,.017,.453,white)
car(10.91,.128,1.712,1.35)
box('书柜',9.794,2.704,1.340,.514,.317,2.678,ash,.009)
for z in [.403,2.362]:box('书柜门',9.794,2.529,z,.51,.024,.62,white,.008)
for k in range(4):
    z=.736+k*.326
    box('书架层板',9.793,2.485,z,.507,.125,.028,oak,.004)
    if k==2: car(9.795,2.48,z+.073,.76);continue
    for j in range(7):
        h=u(.183,.288)
        box('图书',9.605+j*.048,2.465,z+.015+h/2,.044,.14,h,[slate,cloud,white,ash,red][(k+j)%5],.003)
box('学习桌',10.852,2.54,.723,1.49,.635,.046,ash,.012)
for x in [10.204,11.490]:
    box('升降桌腿',x,2.534,.374,.068,.092,.68,white,.012)
    box('桌脚',x,2.534,.035,.104,.553,.07,slate,.012)
box('洞洞板',10.84,2.85,1.205,1.377,.031,.711,cloud,.006)
for i in range(16):
    for j in range(6):rod('圆孔',(10.237+i*.08,2.834,.974+.089*j),(10.237+i*.08,2.828,.974+.089*j),.007,slate,N=8)
stack(10.331,2.625,.748,1.13,3)
box('作业本',10.843,2.455,.753,.39,.288,.016,white,.003,-.12)
cyl('灯底',11.381,2.672,.768,.103,.042,slate)
rod('灯臂',(11.384,2.677,.773),(11.384,2.668,1.287),.014,slate)
box('阅读灯',11.163,2.668,1.279,.485,.068,.028,slate,.008)
box('阅读灯罩',11.163,2.668,1.263,.469,.048,.009,lamp)
soft('学习椅',10.865,2.014,.441,.449,.423,.099,slate,.44)
soft('学习椅背',10.865,1.823,.707,.465,.077,.39,cloud,.50)
for x in [10.69,11.04]:
    for y in [1.856,2.147]:rod('椅架',(x,y,0),(x,y,.427),.019,steel)
    rod('支撑',(x,1.856,.376),(x,1.821,.737),.019,steel)
box('平织地毯',10.082,1.779,.009,1.401,.942,.018,cloud,.006)
graphite=mat('石墨灰','343539',.58)
carbon=mat('深灰织物','252631',.76,bump=310)
violet=mat('紫光','a881ff',emit=4)
cyan=mat('冰蓝','56bdff',emit=4)
night=mat('深蓝桌面','25377c',emit=.86)
collection('08 双人电竞房')
box('通长工作台',6.373,1.578,.747,.695,3.042,.058,nut,.013)
for y in [.165,1.577,2.993]:
    box('桌下收纳',6.401,y,.363,.592,.201,.719,oak,.012)
for y in [.863,2.306]:
    box('支架',6.483,y,.785,.191,.29,.021,steel,.009)
    box('支柱',6.518,y,.936,.048,.058,.302,steel,.008)
    box('显示器',6.423,y,1.153,.059,.684,.403,dark,.019)
    box('屏幕',6.391,y,1.156,.009,.662,.378,night,.004)
    box('桌垫',6.235,y,.782,.344,.823,.009,carbon,.004)
    box('键盘',6.212,y-.029,.799,.139,.412,.023,graphite,.008)
    for j in range(0):box('键帽',6.158+j*.027,y-.029,.814,.021,.393,.008,cream,.002)
    ball('鼠标',6.169,y+.291,.808,.107,.065,.041,carbon)
    x=5.634
    cyl('椅柱',x,y,.279,.037,.382,dark)
    for j in range(5):
        a=j*2*pi/5;X=x+.285*cos(a);Y=y+.285*sin(a)
        rod('五星脚',(x,y,.169),(X,Y,.082),.021,dark);ball('脚轮',X,Y,.052,.077,.074,.088,dark)
    soft('坐面',x,y,.468,.523,.537,.129,carbon,.51)
    soft('椅背',x-.23,y,.824,.137,.521,.761,carbon,.55)
    for Y in [y-.245,y+.245]:
        box('扶手',x,Y,.658,.274,.052,.055,dark,.021)
        box('支架',x-.041,Y,.565,.038,.037,.198,dark,.01)
panel('电竞墙板',6.685,.01,6.728,3.244,.77,H,graphite)
for i in range(48):
    y=.035+i*.066
    box('吸音木条',6.666,y,1.622,.027,.031,1.66,carbon,.004)
box('线性灯',6.493,1.58,1.904,.032,3.019,.024,cyan,.004)
box('线性灯',6.525,1.58,.703,.026,3.019,.021,violet,.004)
for i in range(6):
    box('设备吊柜',6.541,.314+i*.503,2.307,.326,.498,.757,graphite,.01)
    box('设备柜门',6.363,.314+i*.503,2.307,.026,.496,.753,nut if i in [0,5] else graphite,.004)
for i,y in enumerate([.863,2.306]):
    m=[violet,cyan][i];cy=[.258,2.889][i]
    box('侧透机箱',6.365,cy,1.021,.477,.231,.473,graphite,.018)
    box('机箱面板',6.119,cy,1.021,.018,.202,.432,black,.009)
    for j in range(3):
        z=.883+j*.138
        rod('风扇光环',(6.105,cy,z),(6.111,cy,z),.0615,m,N=40)
        rod('风扇轴',(6.10,cy,z),(6.104,cy,z),.052,carbon,N=36)
        rod('风扇圆心',(6.096,cy,z),(6.102,cy,z),.017,m,N=24)
    for j in range(7):
        box('背光键列',6.156+j*.019,y-.029,.811,.014,.392,.01,cyan if j<3 else violet,.002)
        for k in range(11):
            box('机械键帽',6.156+j*.019,y-.207+k*.035,.82,.014,.03,.012,graphite,.003)
    for j in range(5):
        Y=y-.293+j*.122
        rod('屏幕光带',(6.382,Y,1.086+.033*j),(6.382,Y+.119,1.251+.013*j),.0028,m)
    soft('电竞椅头枕',5.364,y,1.181,.149,.37,.216,carbon,.48)
    for Y in [y-.211,y+.211]:
        soft('椅背侧翼',5.448,Y,.855,.191,.081,.56,graphite,.47)
        box('椅背缝线',5.354,Y,.844,.009,.012,.38,m,.003)
    box('键鼠长垫',6.238,y,.779,.363,.862,.006,m,.002)
    area('电竞氛围灯',(6.504,y,1.796),(6.316,y,.846),37,.97,[(.195,.23,1),(.459,.109,1)][i],.153)
    area('电竞背光',(6.528,y,1.277),(6.67,y,1.385),22,.65,[(.37,.115,1),(.045,.402,1)][i],.256)
# slim storage behind seats, at entrance end
box('外设柜',4.59,1.282,H/2,.267,2.478,H,graphite,.01)
for i in range(5):
    Y=.298+.493*i
    for z,h in [(.443,.806),(2.165,1.051)]:
        box('外设柜门',4.732,Y,z,.024,.485,h,nut if z<1 else graphite,.006)
    box('外设展示格',4.748,Y,1.238,.032,.481,.754,carbon,.003)
    for j in range(5):
        box('游戏盒',4.799,Y-.182+.043*j,.993,.083,.039,.253,books[(i+j)%7],.002)
box('展示格板',4.779,1.282,.854,.18,2.464,.03,nut,.004)
area('补光蓝',(4.954,1.479,1.946),(4.53,1.479,1.207),31,2.03,(.228,.22,1),.164)
collection('09 厨房')
panel('橱柜',9.22,3.071,11.096,3.639,.082,.847,ash,.012)
panel('踢脚',9.255,3.071,11.088,3.59,0,.088,nut)
panel('石英石',9.214,3.067,11.102,3.676,.847,.89,white,.011)
for i in range(4):
    x=9.455+i*.468
    for z,h in [(.307,.44),(.689,.306)]:box('地柜抽面',x,3.652,z,.463,.029,h,ash,.006)
    box('吊柜',x,3.245,2.125,.461,.35,1.139,cream,.01)
panel('厨墙砖',9.21,3.068,11.098,3.084,.889,1.549,tile)
box('橱下灯',10.164,3.356,1.544,1.846,.031,.014,lit)
area('操作灯',(10.17,3.394,1.527),(10.17,3.432,.884),26,1.831,(1,.87,.69),.04)
box('油烟机',9.625,3.304,1.587,.708,.462,.116,steel,.012)
box('灶具',9.626,3.389,.91,.574,.414,.039,black,.018)
for x in [9.489,9.759]:
    cyl('炉圈',x,3.384,.935,.12,.012,steel);cyl('面板',x,3.384,.945,.115,.016,dark)
cyl('锅',9.489,3.384,1.017,.11,.144,slate,40,.019);cyl('锅盖',9.489,3.384,1.09,.114,.023,cream,40,.009);cyl('把手',9.489,3.384,1.121,.031,.048,nut)
box('水槽',10.728,3.403,.897,.526,.429,.019,steel,.009);box('槽内',10.728,3.403,.907,.486,.36,.012,dark,.006)
rod('龙头',(10.728,3.136,.89),(10.728,3.136,1.19),.018,steel);rod('出水',(10.728,3.136,1.19),(10.728,3.325,1.19),.018,steel)
box('砧板',10.186,3.348,.91,.365,.293,.034,oak,.014)
box('冰箱',11.438,3.383,1.004,.6,.563,1.977,steel,.018)
for z,h in [(.412,.742),(1.402,1.202)]:box('冰箱门',11.438,3.694,z,.596,.072,h,cloud,.016)
box('冰箱显示',11.44,3.733,1.58,.147,.012,.054,black,.005)
box('冰箱顶柜',11.438,3.373,2.387,.645,.586,.61,cream,.01)
collection('10 卫浴 · 洗衣')
for z in [.448]:
    box('洗衣机',7.25,2.373,z,.607,.601,.851,white,.024)
    for x,r,m in [(7.56,.236,dark),(7.577,.204,steel),(7.594,.179,black)]:rod('舱门',(x,2.373,z-.044),(x+.022,2.373,z-.044),r,m,N=48)
    box('控制面板',7.564,2.269,z+.316,.017,.293,.069,black,.006)
    rod('旋钮',(7.553,2.531,z+.316),(7.584,2.531,z+.316),.041,steel,N=32)
for y in [2.041,2.704]:box('洗衣侧板',7.25,y,H/2,.641,.026,H,ash,.005)
box('洗衣台',7.25,2.375,.90,.642,.64,.045,white,.006)
box('清洁柜',7.123,2.372,2.052,.381,.643,1.271,cream,.009)
for y in [2.212,2.532]:box('上柜门',7.32,y,2.05,.025,.314,1.258,ash,.003)
panel('淋浴区',6.94,.01,8.48,.772,0,.029,grey,.01)
box('玻璃挡水',7.306,.766,1.014,.747,.019,2.01,glass)
box('包边',7.678,.766,1.015,.017,.028,2.01,steel)
rod('花洒',(7.971,.044,.858),(7.971,.044,2.153),.016,steel)
rod('花洒',(7.971,.044,2.153),(7.971,.388,2.153),.014,steel)
cyl('顶喷',7.971,.388,2.137,.117,.026,steel)
soft('马桶',7.227,1.313,.222,.532,.381,.441,white,.62)
soft('盖板',7.25,1.313,.46,.535,.393,.056,white,.68)
box('水箱',7.006,1.313,.614,.147,.373,.39,white,.049)
matGreen=mat('青釉','92a394',.24)
for i in range(15):
    x=6.982+i*.104
    for j in range(9):
        z=.15+j*.3
        if 1.45<z<2.43 and x<7.66:continue
        box('淋浴小砖',x,.009,z,.102,.017,.298,moss if i%3 else matGreen,.003)
rod('恒温阀',(7.788,.072,.991),(8.142,.072,.991),.033,steel,N=24)
rod('手持喷头',(7.805,.085,1.289),(7.805,.125,1.528),.022,steel,N=24)
ball('花洒盘',7.805,.127,1.528,.108,.041,.108,steel)
box('石材搁板',7.283,.096,1.16,.552,.172,.036,white,.009)
for i in range(3):
    x=7.135+i*.121;h=.156+.033*i
    cyl('沐浴露',x,.096,1.181+h/2,.042,h,[nut,white,cream][i],24,.007)
    cyl('瓶口',x,.096,1.19+h,.017,.034,dark,24)
box('地漏',7.741,.191,.031,.428,.083,.005,steel,.002)
for i in range(11):box('槽',7.56+i*.036,.191,.034,.014,.064,.002,dark,.001)
collection('13 新增收纳')
# Master bay occupies the recess within the two piers only
panel('飘窗基座',.038,.402,.676,2.147,0,.414,cream,.006)
panel('飘窗石材',.038,.401,.71,2.149,.414,.452,tile,.011)
soft('飘窗亚麻垫',.405,1.275,.497,.526,1.625,.093,oat,.38)
for y,m in [(.659,moss),(1.891,linen)]:
    soft('飘窗抱枕',.441,y,.713,.39,.194,.408,m,.55,.15,.09,32,.008)
stack(.432,1.427,.552,.81,2)
for i in range(2):
    x=2.185+(i-.5)*.91
    box('上掀床箱分缝',x,2.244,.185,.891,.012,.311,ash,.004)
    box('上掀床拉带',x,2.252,.307,.102,.009,.026,nut,.003)
# media wall
# 5 adjustable display tiers
box('展示柜背板',.957,3.573,1.326,.532,.035,1.702,nut,.004)
for x in [.708,1.207]:
    box('展示侧板',x,3.735,1.318,.032,.374,1.694,oak,.004)
    box('展示立框',x,3.931,1.319,.017,.022,1.69,dark,.002)
box('展示柜玻璃',.958,3.923,1.322,.476,.009,1.684,glass,.002)
box('展示顶柜',.953,3.701,2.435,.529,.408,.523,ash,.005)
for j in range(5):
    z=.489+j*.336
    box('展示层板',.958,3.751,z,.48,.325,.016,ash,.003)
    box('层板灯',.958,3.864,z+.31,.442,.015,.009,lit)
    area('展柜灯',(.958,3.86,z+.306),(.958,3.699,z+.119),1.2,.391,(1,.77,.49),.042)
    for k in range(3):
        x=.808+k*.15;y=3.733+.041*(k%2);m=[slate,red,blue,honey,white,steel][(k+j*2)%6]
        a=[1.02,.91,1.18,.85][(k+j)%4]
        cyl('手办底座',x,y,z+.018,.06,.018,dark)
        for b in [-1,1]:
            box('模型脚',x+.026*b,y,z+.055*a,.035,.055,.059*a,m,.007)
            ball('肩甲',x+b*.047,y,z+.112*a,.039,.048,.065*a,m)
        soft('机体',x,y,z+.112*a,.083,.079,.093*a,m,.42,N=16)
        soft('头盔',x,y,z+.188*a,.103,.091,.087*a,m,.57,N=16)
        soft('面罩',x,y+.041,z+.184*a,.086,.026,.041*a,black,.51,N=16)
        for b in [-1,1]:ball('眼灯',x+.019*b,y+.055,z+.183*a,.013,.004,.01,cyan)
panel('电视顶储',1.227,3.485,3.225,3.83,2.17,H,oak,.008)
for k in range(4):box('电视顶柜',1.48+k*.496,3.841,2.44,.49,.024,.504,cream,.005)
box('柜底灯',2.222,3.803,2.16,1.932,.024,.012,lit)
area('电视墙氛围光',(2.224,3.776,2.14),(2.225,3.574,1.733),9,1.9,(1,.63,.37),.041)
# dining storage
box('餐边顶柜',5.38,5.394,2.464,1.737,.307,.463,ash,.009)
for k in range(4):box('餐柜门',4.732+k*.432,5.23,2.466,.427,.018,.45,cream,.004)
box('餐柜灯',5.382,5.294,2.226,1.699,.015,.012,lit)
for x in [6.947,7.526]:box('外盆侧板',x,3.046,.413,.027,.631,.826,ash,.004)
box('外盆背板',7.236,2.748,.408,.563,.025,.816,oak,.004)
box('浴室柜踢脚',7.235,3.053,.04,.548,.584,.08,nut,.003)
box('外置台盆柜',7.24,3.051,.433,.557,.622,.707,ash,.008)
for z in [.199,.437,.675]:box('洗漱抽屉',7.525,3.052,z,.028,.616,.231,cream,.005)
box('外盆台面',7.258,3.059,.824,.633,.679,.066,white,.014)
basin=lathe('陶瓷面盆',7.309,3.051,.853,[(0,.161),(.008,.177),(.028,.199),(.059,.216),(.094,.22),(.099,.218),(.101,.212),(.098,.202),(.086,.197),(.042,.182),(.024,.154),(.019,.092),(.017,.019)],white,64)
basin.scale.y=1.32
cyl('下水盖',7.309,3.051,.873,.022,.005,steel,32,.001)
rod('外盆龙头',(7.038,3.052,.851),(7.038,3.052,1.105),.018,steel)
rod('外盆龙头',(7.038,3.052,1.105),(7.217,3.052,1.105),.017,steel)
box('外置镜柜',7.011,3.051,1.585,.152,.645,.894,oak,.016)
box('镜面',7.094,3.051,1.585,.017,.615,.858,mirror,.004)
box('镜柜灯',7.066,3.051,1.127,.044,.605,.012,lit)
area('镜前灯',(7.124,3.052,1.131),(7.247,3.052,.871),6,.51,(1,.823,.608),.071)
collection('11 照明')
for x,y,w,r in [(2.391,5.291,116,2.21),(5.092,4.24,63,1.8),(7.898,4.264,54,1.14),(7.97,2.64,28,.69),(7.65,.89,58,1.21),(10.47,4.059,64,1.05),(10.158,1.595,77,1.68),(2.301,1.614,86,1.95),(5.496,1.841,55,1.35)]:
    area('漫射补光',(x,y,2.642),(x,y,0),w,r,(1,.91,.81))
    cyl('C_吸顶灯',x,y,2.67,min(.339,r*.137),.057,lamp,48,.012)
for x,y in [(1.521,3.982),(2.731,3.982),(1.81,6.484),(2.56,6.484)]:
    cyl('C_射灯',x,y,2.674,.046,.051,lamp)
    area('射灯',(x,y,2.621),(x,y+(.519 if y>5 else -.50),1.537),9,.174)
world=bpy.data.worlds.new('日光');world.use_nodes=True;S.world=world
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(1,.973,.943,1);bg.inputs[1].default_value=.65
sun=bpy.data.lights.new('斜阳','SUN');sun.energy=9.0;sun.angle=.079;sun.color=(1,.845,.598)
obj('斜阳',sun,(-2,4,5)).rotation_euler=pt(1,.273,-.68).to_track_quat('-Z','Y').to_euler()
collection('12 取景')
views=[
('客厅',(4.534,3.906,1.461),(1.73,5.668,1.136),19),
('男孩房',(9.353,1.914,1.356),(10.909,1.393,1.023),13),
('电竞房',(4.821,3.222,1.505),(6.23,1.545,1.262),15),
('主卧',(3.506,3.277,1.445),(1.84,.98,1.097),17),
('餐厅',(3.027,3.823,1.466),(5.58,4.986,1.215),21),
('厨房',(8.601,4.363,1.487),(10.59,3.455,1.281),18),
('客厅反向',(.432,6.426,1.331),(2.332,3.853,1.161),17),
('外置洗手台',(8.397,3.845,1.404),(7.306,2.674,1.144),15),
('卫生间',(7.961,1.933,1.55),(7.616,.517,1.114),13),
('全屋',(4.28,13.6,19.8),(5.73,3.38,.58),16.15),
('水箱基站',(1.597,5.315,1.06),(.765,6.7,.475),28),
('飘窗',(2.697,2.786,1.423),(.466,1.257,1.078),22),
('玄关',(7.321,3.571,1.4),(7.527,5.545,1.231),16),
('展示柜',(1.583,5.257,1.293),(1.22,3.789,1.296),17),
('沙发两侧',(2.213,3.856,1.28),(2.213,6.63,1.15),17),
('阅读角',(3.042,4.984,1.304),(3.77,6.51,.912),26)]
for name,p,q,f in views:
    data=bpy.data.cameras.new(name);o=obj(name,data,p);o.rotation_euler=(pt(*q)-pt(*p)).to_track_quat('-Z','Y').to_euler()
    data.lens=f;data.clip_start=.035
    if name=='全屋':data.type='ORTHO';data.ortho_scale=f
S.camera=bpy.data.objects['客厅'];S.render.engine='CYCLES';S.cycles.samples=32;S.cycles.use_denoising=True
S.cycles.max_bounces=6;S.cycles.diffuse_bounces=4;S.cycles.sample_clamp_indirect=3;S.render.resolution_percentage=100
S.render.resolution_x=1440;S.render.resolution_y=960;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=-1.69
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
for ob in bpy.data.objects:
    if ob.type=='MESH':
        ob['layer']=ob.users_collection[0].name[:2]
        if ob.name.startswith(('出门镜','全身镜框','赛车画','赛车底盘','赛车座舱','尾翼','赛车轮','轮毂','方格旗','电视顶','餐边顶','餐柜','柜底灯','恒温阀','手持喷头','花洒盘','石材搁板','瓶口','沐浴露','淋浴小砖','镜面','落地棉','吊线','顶盘','灯槽','吊柜','油烟机','橱下灯','橡木画框','画纸','拼色版画','画线','太阳','光线','云朵','细格栅','电视木饰面','窗帘','门锁','灯带','藏书','书架','烫印','工作灯','软木板','便签','图钉','花洒','顶喷','镜柜')) or (ob['layer'] in ['08','05','06'] and ob.location.z>1.385 and not ob.name.startswith(('冰箱','衣柜','鞋柜'))):
            ob['upper']=True
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            spc=a.spaces.active;spc.overlay.show_overlays=False;spc.shading.color_type='MATERIAL';spc.region_3d.view_distance=12.9;spc.region_3d.view_location=(5.82,-3.46,.53);spc.region_3d.view_rotation=Quaternion((.955,.29,0,0))
if 'save' in sys.argv:
    S.render.filepath='//模型视图/';S.render.use_file_extension=True
    S.render.use_overwrite=True
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.export_scene.gltf(filepath=O+'/木间.glb',export_format='GLB',export_apply=True,export_extras=True,export_animations=False)
    for ob in S.objects:
        if ob.name.startswith(('U_','C_')) or ob.get('upper'):ob.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=O+'/木间.blend',compress=True)
    for ob in S.objects:ob.hide_set(False)
    with open(D+'/views.json','w') as file:json.dump(views,file,ensure_ascii=False)
def render(i,size,samples):
    name=views[i][0];S.camera=bpy.data.objects[name];bird=name=='全屋'
    for ob in S.objects:
        if ob.name.startswith(('C_','U_')) or ob.get('upper'):ob.hide_render=bird
        if ob.type=='LIGHT':ob.hide_render=bird
    if bird:
        S.view_settings.exposure=-.32;bg.inputs[1].default_value=1.08;S.render.film_transparent=False;box('地台',5,3,-.231,140,140,.12,mat('背景','e9eae5',.83))
        area('天光',(-1,4,10),(5,3,0),1220,6,(1,.95,.85))
    if name=='电竞房':
        for o in S.objects:
            if o.type=='LIGHT' and o.name.startswith('窗光') and 4.6<o.location.x<6.4:o.data.energy=27
            if o.type=='LIGHT' and o.name.startswith('漫射补光') and abs(o.location.x-5.496)<.05:o.data.energy=9
    S.render.resolution_x=size;S.render.resolution_y=int(size/1.5);S.cycles.samples=samples
    S.render.filepath=(D+'/check' if size<1000 else O+'/模型视图/')+name+'.png'
    bpy.ops.render.render(write_still=True)
if '--' in sys.argv:
    for arg in sys.argv[sys.argv.index('--')+1:]:
        if arg in ['save']:continue
        if arg=='gpu':
            c=bpy.context.preferences.addons["cycles"].preferences;c.compute_device_type="METAL";c.refresh_devices()
            for d in c.devices:d.use=d.type=='METAL'
            S.cycles.device='GPU';continue
        render(*map(int,arg.split(',')))
