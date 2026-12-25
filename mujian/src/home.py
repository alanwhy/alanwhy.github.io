import bpy, os, random, math, sys, json
from mathutils import Vector,Quaternion
from math import pi,cos,sin,sqrt
import numpy as np
D=os.path.dirname(os.path.abspath(__file__))
O=os.path.abspath(D+'/../../outputs/木间二版')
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
def vase(x,y,z,s,m=cream,leaves=True):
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
for k in range(2):
    x=4.91+.745*k;y=3.32+k*.045
    box('U_书房移门玻璃',x,y,1.17,.708,.012,2.25,glass)
    for xx in [x-.371,x+.371]:box('U_移门边框',xx,y,1.17,.031,.039,2.34,oak,.003)
    for zz in [.034,2.31]:box('U_移门横框',x,y,zz,.743,.04,.054,oak,.003)
box('U_拉手',5.95,3.41,1.06,.018,.033,.38,nut,.004)
for x,y,w,s in [(.22,4.48,.56,1),(.22,6.46,.71,1),(.78,.305,.48,1),(.78,2.29,.59,1),(11.63,.41,.55,-1),(11.63,2.40,.59,-1)]:curtain(x,y,w,s)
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
box('悬空柜',1.94,3.71,.32,2.49,.377,.32,oak,.016)
for x in [1.017,1.632,2.247,2.862]:box('抽面',x,3.908,.32,.61,.024,.283,ash,.005)
box('音响',2.11,3.78,.523,.68,.085,.074,dark,.026);stack(2.91,3.75,.48,.88)
box('地毯',2.18,5.235,.017,2.825,1.964,.034,oat,.017)
box('圈绒',2.18,5.235,.033,2.77,1.911,.013,linen,.006)
for i in range(6):
    for x in [.845,3.515]:box('地毯编纹',x+(.014*i if x<2 else -.014*i),5.235,.041,.006,1.875,.003,oat)
for i in range(4):
    for y in [4.34,6.13]:box('地毯编纹',2.18,y+(.015*i if y<5 else -.015*i),.041,2.695,.006,.003,oat)
for x in [1.01,3.29]:
    for y in [6.21,6.78]:cyl('圆脚',x,y,.081,.048,.162,nut)
soft('沙发底座',2.15,6.50,.224,2.65,.93,.28,oat,.32)
soft('沙发靠背',2.15,6.859,.575,2.65,.251,.748,linen,.37)
for x in [.946,3.354]:soft('扶手',x,6.48,.473,.269,.91,.59,linen,.53)
for x in [1.613,2.687]:
    soft('坐垫',x,6.393,.429,1.081,.79,.244,linen,.39,N=44,wr=.005)
    soft('背包',x,6.665,.757,1.087,.253,.633,linen,.47,tilt=.18,N=40,wr=.007)
for x,y,z,m,a in [(1.32,6.38,.755,moss,-.31),(1.67,6.39,.69,oat,.12),(3,6.36,.743,rust,.29)]:
    soft('靠枕',x,y,z,.478,.221,.45 if m!=oat else .295,m,.66,a,.23,36,.014)
art(2.16,6.976,1.827,1.18,.95,-1)
cyl('边几脚',3.834,6.57,.269,.112,.513,nut,40,.02);cyl('小边几',3.834,6.57,.54,.245,.041,oak,48,.012)
cyl('台灯座',3.848,6.57,.667,.074,.209,cream,32,.014);ball('玻璃台灯',3.848,6.57,.829,.274,.274,.25,lamp);point(3.848,6.55,.88,12)
soft('移动软墩',.984,5.615,.204,.714,.708,.32,moss,.76)
stack(.99,5.62,.367,.91,2)
def blocks(x,y,z):
    for i in range(6):
        a=i*2.4;box('积木',x+.20*cos(a),y+.15*sin(a),z+.042,.082,.082,.084,books[i],.009,a)
    for i in range(3):cyl('搭塔',x,y,z+i*.06+.03,.07-i*.012,.06,[rust,honey,ash][i],24,.007)
    ball('木球',x,y,z+.218,.076,.076,.076,moss)
blocks(2.55,5.15,.044)
# floor plant
lathe('花盆',.491,4.147,0,[(0,.154),(.305,.204),(.32,.208),(.32,.191),(.295,.19)],grey)
for i in range(13):
    a=2.4*i;h=u(.62,1.55);dx=.25*cos(a);dy=.23*sin(a)
    rod('枝条',(.49,4.147,.267),(.49+dx,4.147+dy,h),.006,green)
    o=ball('琴叶榕',.49+dx,4.147+dy,h,.365,.163,.037,green if i%2 else lightgreen,-a);o.rotation_euler.y=-.48
collection('05 餐厅 · 玄关')
box('卡座',5.384,5.312,.216,1.742,.455,.429,oak,.024)
soft('长坐垫',5.384,5.294,.453,1.741,.48,.099,oat,.39)
soft('靠背',5.384,5.468,.754,1.741,.14,.532,moss,.39)
for i in range(3):box('卡座柜门',4.81+i*.574,5.078,.216,.57,.024,.336,ash,.007)
box('置物搁板',5.38,5.424,1.441,1.604,.24,.045,oak,.008)
art(5.53,5.488,1.84,.52,.724,-1);vase(4.837,5.405,1.465,.94,white);stack(5.986,5.4,1.465,.94,4)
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
vase(5.377,4.803,.789,.788,white)
for x,y in [(4.94,4.624),(5.764,4.624),(5.78,4.939)]:
    lathe('餐盘',x,y,.79,[(0,.07),(.024,.124),(.029,.12),(.008,.076)],white)
    cyl('杯',x+.156,y,.837,.039,.096,cream,32,.004)
shade(5.346,4.79,1.656,.294)
# Fridge next to dining seat; shallow shoe drawers on return wall
box('冰箱侧封',6.656,5.224,1.35,.744,.638,H,ash,.008)
for z,h in [(.397,.686),(1.358,1.20),(2.344,.718)]:box('冰箱' if z<2 else '吊柜',6.656,4.89,z,.676,.106,h,white if z<2 else ash,.021)
box('冰箱显示',6.656,4.832,1.557,.214,.01,.049,dark,.003)
panel('玄关薄鞋柜',7.04,4.85,7.335,5.55,0,H,ash,.009)
for y in [5.032,5.368]:
    for zz,hh in [(.54,.869),(2.084,1.213)]:box('鞋柜门',7.344,y,zz,.018,.332,hh,cream,.005)
box('玄关留空',7.203,5.201,1.227,.305,.69,.486,nut,.004)
box('玄关台面',7.216,5.201,.98,.32,.69,.036,ash,.004)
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
collection('07 儿童房')
wardrobe(8.98,.928,1.81,1)
box('半墙',10.518,.026,.565,2.46,.052,1.13,moss,.005)
bed(10.862,.106,.94,1.9,.267,True)
# sunrise mural
ball('太阳',10.895,.061,1.438,.722,.024,.722,honey)
for i in range(11):
    a=i*pi/10;rod('光线',(10.895+.441*cos(a),.067,1.438+.441*sin(a)),(10.895+.561*cos(a),.067,1.438+.561*sin(a)),.012,honey)
for x,z in [(10.19,1.509),(11.395,1.191)]:
    for i in range(3):ball('云朵',x+.122*i,.09,z+.044*(i%2),.242,.048,.141+.09*(i%2),linen)
cyl('圆形地垫',9.911,1.887,.017,.674,.033,oat,72,.006)
cyl('内圈',9.911,1.887,.034,.624,.01,linen,72)
blocks(9.88,1.795,.042)
# two tier forward-facing picture book display on south wall
box('绘本背板',10.955,2.833,.511,1.361,.061,1.022,ash,.014)
for j in range(2):
    z=.332+j*.328
    box('绘本架',10.955,2.706,z,1.361,.242,.032,ash,.007)
    rod('挡杆',(10.295,2.591,z+.101),(11.607,2.591,z+.101),.016,oak)
    for i in range(5):
        h=u(.218,.311);x=10.445+i*.258
        box('绘本',x,2.73,z+.019+h/2,.229,.037,h,books[(i+j*3)%8],.009)
        ball('书封图案',x,2.708,z+.049+h/2,.114,.009,.107,linen)
for x in [10.293,11.617]:box('侧板',x,2.717,.511,.035,.271,1.022,ash,.014)
def teddy(x,y,z,s):
    def part(dx,dy,dz,a,b,c,m):ball('小熊',x+dx*s,y+dy*s,z+dz*s,a*s,b*s,c*s,m)
    part(0,0,.207,.32,.263,.37,oak);part(0,0,.432,.366,.287,.314,oak);part(0,.128,.397,.183,.075,.118,linen);part(0,.166,.42,.053,.026,.034,dark)
    for k in [-1,1]:
        part(.136*k,0,.552,.134,.079,.148,oak);part(.071*k,.137,.47,.029,.027,.032,dark)
        part(.133*k,.095,.09,.14,.17,.168,oak);part(.17*k,.059,.24,.115,.144,.21,oak)
teddy(10.96,.738,.439,.78);teddy(9.601,.383,.006,1.14)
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
panel('橱柜',9.22,3.071,11.768,3.639,.082,.847,ash,.012)
panel('踢脚',9.255,3.071,11.755,3.59,0,.088,nut)
panel('石英石',9.214,3.067,11.771,3.676,.847,.89,white,.011)
for i in range(5):
    x=9.475+i*.509
    for z,h in [(.307,.44),(.689,.306)]:box('地柜抽面',x,3.652,z,.501,.029,h,ash,.006)
    box('吊柜',x,3.245,2.125,.503,.35,1.139,cream,.01)
panel('厨墙砖',9.21,3.068,11.774,3.084,.889,1.549,tile)
box('橱下灯',10.498,3.356,1.544,2.522,.031,.014,lit)
area('操作灯',(10.49,3.394,1.527),(10.49,3.432,.884),36,2.5,(1,.87,.69),.04)
box('油烟机',9.786,3.304,1.587,.792,.462,.116,steel,.012)
box('灶具',9.776,3.389,.91,.72,.414,.039,black,.018)
for x in [9.583,9.97]:
    cyl('炉圈',x,3.384,.935,.137,.012,steel);cyl('面板',x,3.384,.945,.129,.016,dark)
cyl('锅',9.584,3.384,1.017,.119,.144,moss,40,.019);cyl('锅盖',9.584,3.384,1.09,.127,.023,cream,40,.009);cyl('把手',9.584,3.384,1.121,.031,.048,nut)
box('水槽',11.202,3.403,.897,.674,.429,.019,steel,.009);box('槽内',11.202,3.403,.907,.605,.36,.012,dark,.006)
def tap(x,y,z):
    rod('龙头',(x,y,z),(x,y,z+.299),.018,steel);rod('龙头',(x,y,z+.299),(x,y+.186,z+.299),.018,steel);rod('龙头',(x,y+.186,z+.299),(x,y+.186,z+.236),.018,steel)
tap(11.208,3.136,.891)
box('砧板',10.537,3.348,.91,.367,.293,.034,oak,.014);vase(11.66,3.255,.891,.706,cream)
collection('10 卫浴 · 洗衣')
for z in [.455,1.318]:
    box('洗烘机',7.25,2.373,z,.607,.601,.851,white,.024)
    for x,r,m in [(7.56,.236,dark),(7.577,.204,steel),(7.594,.179,black)]:rod('舱门',(x,2.373,z-.044),(x+.022,2.373,z-.044),r,m,N=48)
    box('控制面板',7.564,2.269,z+.316,.017,.293,.069,black,.006)
    rod('旋钮',(7.553,2.531,z+.316),(7.584,2.531,z+.316),.041,steel,N=32)
for y in [2.041,2.704]:box('洗衣侧板',7.25,y,H/2,.641,.026,H,ash,.005)
box('清洁柜',7.25,2.372,2.242,.644,.643,.904,cream,.009)
panel('淋浴区',6.94,.01,8.48,.772,0,.029,grey,.01)
box('玻璃挡水',7.306,.766,1.014,.747,.019,2.01,glass)
box('包边',7.678,.766,1.015,.017,.028,2.01,steel)
rod('花洒',(7.971,.044,.858),(7.971,.044,2.153),.016,steel)
rod('花洒',(7.971,.044,2.153),(7.971,.388,2.153),.014,steel)
cyl('顶喷',7.971,.388,2.137,.117,.026,steel)
soft('马桶',7.227,1.313,.222,.532,.381,.441,white,.62)
soft('盖板',7.25,1.313,.46,.535,.393,.056,white,.68)
box('水箱',7.006,1.313,.614,.147,.373,.39,white,.049)
box('台盆柜',8.311,1.119,.551,.34,.563,.541,oak,.015)
soft('台盆',8.284,1.119,.832,.395,.592,.142,white,.42)
soft('盆内',8.264,1.119,.898,.27,.451,.017,tile,.59)
rod('龙头',(8.443,1.119,.889),(8.443,1.119,1.071),.015,steel);rod('出水',(8.443,1.119,1.071),(8.294,1.119,1.071),.015,steel)
box('镜柜',8.431,1.119,1.537,.116,.596,.834,steel,.026)
mirror=mat('银镜','eae7e0',.055,.97)
box('镜面',8.367,1.119,1.537,.014,.57,.817,mirror,.005)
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
panel('电视柜高柜',.69,3.482,1.225,3.88,.484,H,oak,.008)
for z,h in [(1.182,1.369),(2.439,.506)]:box('电视柜高柜门',.955,3.893,z,.515,.026,h,ash,.006)
panel('电视顶储',1.227,3.485,3.225,3.83,2.17,H,oak,.008)
for k in range(4):box('电视顶柜',1.48+k*.496,3.841,2.44,.49,.024,.504,cream,.005)
box('柜底灯',2.222,3.803,2.16,1.932,.024,.012,lit)
area('电视墙氛围光',(2.224,3.776,2.14),(2.225,3.574,1.733),9,1.9,(1,.63,.37),.041)
# dining storage
box('餐边顶柜',5.38,5.394,2.464,1.737,.307,.463,ash,.009)
for k in range(4):box('餐柜门',4.732+k*.432,5.23,2.466,.427,.018,.45,cream,.004)
box('餐柜灯',5.382,5.294,2.226,1.699,.015,.012,lit)
for k in range(2):
    y=.605+k*.917
    box('童床抽屉',10.351,y,.11,.025,.89,.181,ash,.007)
    box('抽槽',10.337,y,.163,.011,.185,.019,nut,.006)
for k in range(3):
    box('分格玩具盒',10.519+k*.436,2.69,.17,.418,.247,.276,[ash,moss,ash][k],.017)
    box('抠手',10.519+k*.436,2.561,.237,.104,.009,.024,nut,.004)
# cupboard by laundry faces dining area
for x in [6.947,7.526]:box('清洁柜侧板',x,3.046,H/2,.027,.631,H,ash,.004)
box('清洁柜背板',7.236,2.748,1.345,.563,.025,H,oak,.004)
box('清洁柜底板',7.235,3.056,.262,.575,.607,.03,ash,.004)
box('家政柜',7.235,3.044,1.488,.553,.58,2.407,oak,.005)
for z,h in [(1.151,1.737),(2.356,.654)]:box('家政柜门',7.237,3.35,z,.554,.026,h,cream,.006)
box('家政柜把手',7.441,3.376,1.264,.017,.018,.402,nut,.006)
box('充电底座',7.238,2.839,.092,.232,.137,.179,dark,.023)
box('充电触点',7.238,2.908,.05,.151,.025,.037,steel,.005)
cyl('扫地机',7.237,3.079,.062,.175,.103,white,56,.011)
cyl('扫地机保险杠',7.237,3.079,.066,.177,.048,black,56,.004)
cyl('雷达',7.237,3.053,.126,.055,.028,white,40,.005)
cyl('电源',7.237,3.181,.116,.014,.007,green)
box('插座',7.496,2.865,.162,.018,.09,.089,white,.005)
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
('儿童房',(8.796,2.736,1.287),(10.747,1.15,.923),18),
('电竞房',(4.821,3.222,1.505),(6.23,1.545,1.262),15),
('主卧',(3.506,3.277,1.445),(1.84,.98,1.097),17),
('餐厅',(3.027,3.823,1.466),(5.58,4.986,1.215),21),
('厨房',(8.601,4.363,1.487),(10.59,3.455,1.281),18),
('客厅反向',(.57,6.577,1.408),(2.484,3.848,1.108),19),
('洗烘区',(8.347,3.563,1.368),(7.283,2.254,1.163),15),
('卫生间',(7.961,1.933,1.55),(7.616,.517,1.114),13),
('全屋',(4.28,13.6,19.8),(5.73,3.38,.58),16.15),
('充电位',(7.958,4.76,.712),(7.216,3.307,.641),21),
('飘窗',(2.697,2.786,1.423),(.466,1.257,1.078),22)]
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
        if ob.name.startswith(('电视顶','餐边顶','餐柜','柜底灯','恒温阀','手持喷头','花洒盘','石材搁板','瓶口','沐浴露','淋浴小砖','镜面','落地棉','吊线','顶盘','灯槽','吊柜','油烟机','橱下灯','橡木画框','画纸','拼色版画','画线','太阳','光线','云朵','细格栅','电视木饰面','窗帘','门锁','灯带','藏书','书架','烫印','工作灯','软木板','便签','图钉','花洒','顶喷','镜柜')) or (ob['layer'] in ['08','05','06'] and ob.location.z>1.385 and not ob.name.startswith(('冰箱','衣柜','鞋柜'))):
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
