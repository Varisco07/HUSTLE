import sys,json,math,os;sys.path.insert(0,'/home/user/HUSTLE/Tools/Blender/Generators/city')
a=sys.argv[1:];sys.argv=['x']
import surfaces as s,preview as p,folk,bpy
from kit import Mesh
from mathutils import Matrix,Quaternion,Vector
O='/tmp/claude-0/s/551829093411/scratchpad/';cachef=O+'folk.blend'
src='/home/user/HUSTLE/Tools/Blender/Generators/city/folk.py'
if not os.path.exists(cachef) or os.path.getmtime(cachef)<os.path.getmtime(src) and not os.environ.get("NOCS"):
    p.clear();folk.extras(lambda n:bpy.data.materials.get(n) or bpy.data.materials.new(n));bpy.ops.wm.save_as_mainfile(filepath=cachef)
else:bpy.ops.wm.open_mainfile(filepath=cachef)
ex={o.name:o for o in bpy.data.objects if o.type=='MESH'}
for o in ex.values():o.hide_render=True
C=Matrix(((-1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)));Ci=C.inverted();cache={}
def paint(h,kind,second):
    k=(h,kind,second if kind else '')
    if k in cache:return cache[k]
    q=bpy.data.materials.new(str(k));q.use_nodes=True;t=q.node_tree;b=t.nodes['Principled BSDF'];lin=lambda h:[(int(h[i:i+2],16)/255)**2.2 for i in(0,2,4)]+[1]
    b.inputs['Base Color'].default_value=lin(h);b.inputs['Roughness'].default_value=.75
    if kind:
        import numpy as np;n=64;im=bpy.data.images.new(str(k),n,n);A,B=np.array([int(h[i:i+2],16)/255 for i in(0,2,4)]),np.array([int(second[i:i+2],16)/255 for i in(0,2,4)]);px=[]
        for y in range(n):
            for x in range(n):
                u,v=x/n,y/n
                if kind==1:w=(u*2)%1<.1
                elif kind==2:w=(.45 if u<.42 else 0)+(.45 if v<.42 else 0)
                elif kind==4:w=v<.3
                else:du=(u*2+(0 if v<.5 else .5))%1-.5;dv=(v*2)%1-.5;w=du*du+dv*dv<.055
                px+=[*(A+(B-A)*float(w)),1]
        im.pixels=px;T=t.nodes.new('ShaderNodeTexImage');T.image=im;M=t.nodes.new('ShaderNodeMapping');M.inputs['Scale'].default_value=[{1:5.5,4:12}.get(kind,6)]*3;U=t.nodes.new('ShaderNodeUVMap');t.links.new(U.outputs[0],M.inputs[0]);t.links.new(M.outputs[0],T.inputs[0]);t.links.new(T.outputs[0],b.inputs['Base Color'])
    cache[k]=q;return q
X=lambda v:Matrix.Translation(v)
def Q(v):return Quaternion((v[3],v[0],v[1],v[2])).to_matrix().to_4x4()
def person(d,W):
    J={};q=d['q'];sc=d['scale'];J['body']=W@X(d['at'])@Q(q['body'])@Matrix.Diagonal((*sc,1))
    J['spine']=J['body']@X((0,.66,0))@Q(q['spine']);J['head']=J['spine']@X((0,.58,0))@Q(q['head'])@Matrix.Diagonal((*d['hs'],1))
    for i in(0,1):
        e=i*2-1;I=str(i);J['arm'+I]=J['spine']@X((.2*e,.46,0))@Q(q['arm'+I]);J['elbow'+I]=J['arm'+I]@X((0,-.235,0))@Q(q['elbow'+I]);J['hip'+I]=J['body']@X((.112*e,.66,0))@Q(q['hip'+I]);J['knee'+I]=J['hip'+I]@X((0,-.29,0))@Q(q['knee'+I]);J['foot'+I]=J['knee'+I]@X((0,-.275,0))@Q(q['foot'+I])
    OFF=dict(body=0,spine=.66,head=1.24,arm=1.12,elbow=.885,hip=.66,knee=.37,foot=.095)
    kit=d['kit']+[['Pupils','head',1]]+([['Brow','head',1],['Brow','head',-1]] if d['brow'] else [])
    for k,j,mir,*w in kit:
        if k not in ex:print('manca',k);continue
        o=ex[k].copy();o.data=ex[k].data.copy();o.hide_render=False;bpy.context.scene.collection.objects.link(o);o.matrix_world=C@J[j]@X((0,-OFF[j.rstrip('01')],0))@Matrix.Diagonal((mir*(w[0] if w else 1),1,w[0] if w else 1,1))@Ci
        for i,mt in enumerate(o.data.materials):o.data.materials[i]=paint(*d['col'][mt.name.split('.')[0]])


import props
D={d['n']:d for d in json.load(open(O+'ui/out/gente_capitoli.json'))}
def at(n,x,z,yaw=0,y=0,k=1):person(D[n],X((-x,y,z))@Matrix.Rotation(math.radians(yaw),4,'Y')@Matrix.Scale(k,4))
def thing(n,x,y,z,yaw=0,k=1):
    o=props.ALL[n]().build(s.blender);o.matrix_world=C@X((-x,y,z))@Matrix.Rotation(math.radians(yaw),4,'Y')@Matrix.Scale(k,4)@Ci;return o
def done(eye,tgt,fov,sun=(34,150),back=(1,.55,.25),pw=3.2,size=(1480,1080)):
    p.stage(sun,pw,(.42,.42,.55),.7,20,size);sc=bpy.context.scene;sc.render.film_transparent=True
    l=bpy.data.lights.new('r','AREA');l.energy=1100;l.size=5;l.color=back;ob=bpy.data.objects.new('r',l);sc.collection.objects.link(ob);ob.location=(3.5,6,4.5);ob.rotation_euler=(Vector((0,0,1.2))-ob.location).to_track_quat('-Z','Y').to_euler()
    p.shot(O+'cap%s.png'%a[0],eye,tgt,fov);print('FATTO')
q=a[0]
if q=='1':
    thing('Cartone',.15,0,1.1,186);[thing('Bicchiere',.15+x,.77,1.1-z,0,1.35) for x,z in((-.24,0),(0,.05),(.24,0))];thing('PallinaRossa',.5,.77,.9,0,1.7)
    at('tu',1.25,.1,-14,0,1.05);at('rosa',-1.0,0,20);thing('Can',-.35,0,1.9,30,2);thing('CanBent',1.9,0,1.5,-20,2);done((0,1.35,9.5),(0,1.18,0),24,(30,160),(1,.6,.3),2.6)
if q=='2':
    for i in range(3):thing('Washer',-1.75+i*.98,0,-1.0,180,1.15)
    thing('SlotMachine',1.75,0,-.7,168,1.02);at('tuok',.0,.9,0,0,1.02);at('rosasaluta',-1.5,1.0,16);at('gino',1.45,1.0,-14);done((0,1.45,9.8),(0,1.25,0),26,(36,155),(.4,.85,.9),3.0)
if q=='3':
    thing('CarSpider',.2,0,-.2,118,.95);A=math.radians(118)
    for wx in(-.8,.8):
        for wz in(1.24,-1.22):o=thing('WheelWire',.2-(wx*math.cos(A)+wz*math.sin(A))*.95,.35*.95,-.2+(-wx*math.sin(A)+wz*math.cos(A))*.95,118+(180 if wx<0 else 0),1);o.matrix_world=o.matrix_world@Matrix.Diagonal((1.35*.95,.35*.95,.35*.95,1))
    at('tuva',-1.35,1.3,42);at('nives',1.45,1.15,-20,0,1.03);done((0,1.3,10.5),(0,1.05,0),25,(22,150),(1,.45,.2),3.0)
if q=='4':
    at('barone',.5,-1.0,-2,.0,1.5);at('tano',-1.2,-.5,14,0,1.15);at('tufermo',-.45,1.6,10,0,1.0);at('nives',1.85,1.0,-20,0,1.0);done((0,1.1,9.8),(0,1.25,0),25,(26,160),(1,.7,.25),2.8)
if q=='z':
    at('zio',1.25,-.5,205,-.2,1.05);thing('Cartone',-.75,0,1.6,192);[thing('Bicchiere',-.75+x,.77,1.6-z,0,1.5) for x,z in((-.27,0),(0,.05),(.27,0))];thing('PallinaRossa',-.25,.77,1.75,0,1.8);done((0,1.6,8.4),(0,1.12,0),23,(28,-150),(.45,.6,1),2.4)
