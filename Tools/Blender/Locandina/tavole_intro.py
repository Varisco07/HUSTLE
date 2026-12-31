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
D={d['n']:d for d in json.load(open(O+'ui/out/gente_copertina.json'))}
def at(n,x,z,yaw=0,y=0,k=1):person(D[n],X((-x,y,z))@Matrix.Rotation(math.radians(yaw),4,'Y')@Matrix.Scale(k,4))
def thing(M,x,y,z,yaw,k=1):
    o=M.build(s.blender);o.matrix_world=C@X((-x,y,z))@Matrix.Rotation(math.radians(yaw),4,'Y')@Matrix.Scale(k,4)@Ci;return o

q=a[0]
def done(eye,tgt,fov,sun=(34,150),back=(1,.55,.25),pw=3.2):
    p.stage(sun,pw,(.42,.42,.55),.7,20,(1480,1080));sc=bpy.context.scene;sc.render.film_transparent=True
    l=bpy.data.lights.new('r','AREA');l.energy=1100;l.size=5;l.color=back;ob=bpy.data.objects.new('r',l);sc.collection.objects.link(ob);ob.location=(3.5,6,4.5);ob.rotation_euler=(Vector((0,0,1.2))-ob.location).to_track_quat('-Z','Y').to_euler()
    p.shot(O+'intro%s.png'%q,eye,tgt,fov);print('FATTO')
N=props.ALL
if q=='0':
    at('rosa2',-1.55,.7,38);thing(N['Umbrella'](),1.0,0,.2,20);thing(N['Lamp1'](),2.25,0,-1.3,0);done((0,1.5,10),(0,1.55,0),24,(40,150),(.5,.65,1),1.8)
if q=='1':
    from kit import Mesh
    at('zio',1.25,-.5,205,-.2,1.05);thing(N['Cartone'](),-.75,0,1.6,12,1.0)
    c=Mesh('c')
    for k,(x,z) in enumerate(((-.26,.02),(0,-.04),(.26,.03))):
        c.lathe((x,.0,z),[(.001,.19),(.062,.19),(.068,.17),(.092,.0),(.084,.0),(.06,.165),(.001,.165)],'Red',26);c.lathe((x,.0,z),[(.0935,.012),(.096,.02),(.0925,.03)],'NeonGold',26)
    c.box((.44,.035,.14),(.07,.07,.07),'White',.014)
    thing(c,-.75,.775,1.6,12);done((0,1.6,8.4),(0,1.12,0),23,(28,-150),(.45,.6,1),2.4)
if q=='2':
    at('barone2',.0,0,6,.0,1.35);at('tano',-1.75,-1.1,16,.0,1.15);done((0,.75,8),(0,1.55,0),24,(20,170),(1,.35,.2),2.6)
