import bpy as b, bmesh, math, random, pathlib
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parents[3]
op=b.ops
s=b.context.scene
random.seed(14)
def paint(name,c):
 m=b.data.materials.new(name)
 m.diffuse_color=(*[int(c[i:i+2],16)/255 for i in (0,2,4)],1)
 if not m.use_nodes: m.use_nodes=True
 m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=m.diffuse_color
 return m
iron,edge,wood,wear,red,gold,white,glass,wall,green,skin,blue,light=[paint(*a.split()) for a in ('Iron 090e12','Steel 414748','Oak 68311a','Scuff b27b43','Chili bd180c','Brass de7e19','Bone e9d7af','Glass 08252d','Clay 913b25','Pine 095143','Honey 8c4524','Denim 132439','Glow ffb344')]
def finish(m,r=0):
 o=b.context.object
 o.data.materials.append(m)
 op.object.transform_apply(location=False,rotation=False,scale=True)
 if r:
  f=o.modifiers.new('roll','BEVEL');f.width=r;f.segments=3;f.harden_normals=True
  op.object.modifier_apply(modifier=f.name)
 return o
def box(p,d,m,r=.008):
 op.mesh.primitive_cube_add(size=1,location=p)
 b.context.object.dimensions=d
 return finish(m,r)
def rod(a,z,r,m):
 v=Vector(z)-Vector(a)
 op.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=v.length,location=Vector(a)+v/2)
 o=finish(m,r*.13);o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
 return o
def ball(p,d,m):
 op.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=p)
 b.context.object.scale=d
 return finish(m)
def Table():
 box((0,0,.733),(1.54,.82,.054),iron,.021)
 for i in range(6):
  y=(i-2.5)*.133
  box((0,y,.76),(1.51,.132,.04),wood,.008)
  for x in [-.71,.71]:rod((x,y,.779),(x,y,.781),.006,edge)
  for j in range(9):
   box((random.uniform(-.68,.68),y+random.uniform(-.05,.05),.7801),(random.uniform(.012,.13),random.uniform(.0007,.003),.0002),wear if j%3 else iron,0)
 for k in [-1,1]:
  for i in [-1,1]:
   y=k*(.28+i*.026)
   rod((i*.55,y,.028),(-i*.5,y,.72),.023,edge)
   box((i*.55,y,.026),(.09,.063,.052),iron)
  rod((.025,k*.23,.374),(.025,k*.34,.374),.034,gold)
  rod((k*.46,-.28,.09),(k*.46,.28,.09),.016,iron)
def Cup(n=48):
 profile=[(.056,0),(.059,.003),(.059,.008),(.055,.011),(.043,.124),(.041,.13),(.035,.132),(.035,.124),(.039,.12),(.051,.01),(.052,0)]
 verts=[(r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n),z) for r,z in profile for i in range(n)]
 faces=[]
 for j in [0,1,2,3,4,5,8,9,10]:
  for i in range(n):
   a=j*n+i;c=j*n+(i+1)%n
   faces.append((a,c,(c+n)%len(verts),(a+n)%len(verts)))
 faces.extend([tuple(range(6*n,7*n)),tuple(reversed(range(7*n,8*n)))])
 # close inner top
 faces.extend((7*n+i,7*n+(i+1)%n,8*n+(i+1)%n,8*n+i) for i in range(n))
 mesh=b.data.meshes.new('Shell');mesh.from_pydata(verts,[],faces)
 o=b.data.objects.new('Shell',mesh);s.collection.objects.link(o)
 mesh.materials.append(red);mesh.materials.append(gold)
 for f in mesh.polygons[:3*n]:f.material_index=1
 for z,r in [(.028,.0535),(.035,.0528),(.109,.045)]:
  op.mesh.primitive_torus_add(major_radius=r,minor_radius=.0014,minor_segments=8,location=(0,0,z));finish(gold)
def Die():
 box((0,0,.02),(.04,)*3,white,.004)
 for j in range(6):
  count=[1,6,2,5,3,4][j]
  for a,c in ([(0,0)] if count%2 else [])+[(i,i) for i in [-1,1] if count>=2]+[(i,-i) for i in [-1,1] if count>=4]+[(0,i) for i in [-1,1] if count==6]:
   p=[.010*a,.010*c];p.insert(j//2,.0197*(-1)**j);p[2]+=.02
   radii=[.0026]*3; radii[j//2]=.00055;ball(p,radii,iron)
def Front():
 box((0,.24,3.8),(5,.48,7.6),wall)
 for z in [.18,3.37,7.45]:box((0,-.06,z),(5,.22,.21),edge,.026)
 for x,z,w,h in [(-1.43,1.26,1.21,2.52),(.93,1.58,2.22,1.65),(-1.2,5.25,1.56,2.34),(1.2,5.25,1.56,2.34)]:
  box((x,-.06,z),(w+.19,.14,h+.14),iron)
  box((x,-.14,z),(w,.045,h),glass if z<4 or x<0 else light)
  for dx in [-.5,0,.5]:box((x+w*dx,-.18,z),(.054,.06,h),green)
  for dz in [-.5,.23,.5]:box((x,-.18,z+h*dz),(w+.13,.09,.07),green)
  if z>1.3:box((x,-.21,z-h/2),(w+.32,.42,.12),wear)
  else:
   box((x,-.2,.39),(w,.08,.75),green)
   rod((x+.4,-.26,1),(x+.4,-.26,1.35),.026,gold)
 for i in range(12):
  x=-.335+i*.23
  m=white if i%2 else red
  box((x,-.47,2.89),(.231,.86,.06),m).rotation_euler.x=.32
  box((x,-.87,2.68),(.231,.06,.22),m,.029)
 rod((2.26,-.12,.1),(2.26,-.12,7.6),.089,edge)
 for i in range(6):rod((2.26,-.12,i*1.35+.3),(2.26,-.12,i*1.35+.39),.11,iron)
 for i in range(24):
  box((random.uniform(-2.2,2.2),-.013,random.choice([3.72,6.92])+random.randrange(3)*.116),(.24,.03,.096),wood)
def Lamp():
 for z,h,r,m in [(0,.46,.16,iron),(.46,.13,.12,gold),(.59,2.6,.063,iron),(3.19,.09,.22,iron),(3.28,.45,.17,light),(3.73,.11,.26,iron),(3.84,.12,.08,gold)]:
  rod((0,0,z),(0,0,z+h),r,m)
 for i in [-1,1]:
  for j in [-1,1]:rod((i*.13,j*.13,3.24),(i*.13,j*.13,3.78),.018,iron)
def Bin():
 box((0,0,.65),(1.5,.86,1),green,.08)
 box((0,0,1.18),(1.57,.96,.15),iron,.06)
 for i in range(-3,4):box((i*.187,0,1.25),(.064,.8,.049),edge)
 for i in [-1,1]:
  box((i*.57,-.435,.89),(.23,.021,.1),gold)
  for j in [-1,1]:rod((i*.6,j*.3,.1),(i*.6,j*.4,.1),.099,iron)
def Walk():
 for i in range(5):
  box((i-2,0,.07),(.996,1.62,.14),edge,.019)
  box((i-2,-.89,.081),(.994,.16,.162),wear,.018)
def Milo():
 for i in [-1,1]:
  x=.122*i
  box((x,-.05,.093),(.199,.35,.17),iron,.06)
  rod((x,0,.13),(x*.8,0,.92),.109,blue)
  rod((x*1.85,0,1.31),(x*2.39,-.06,.94),.092,green)
  ball((x*2.38,-.08,.88),(.08,.084,.105),skin)
 ball((0,0,1.119),(.297,.213,.403),green)
 box((0,-.208,1.13),(.023,.016,.54),gold)
 ball((0,.071,1.399),(.302,.236,.145),green)
 ball((0,-.032,1.625),(.219,.203,.254),skin)
 ball((0,-.044,1.534),(.201,.19,.141),iron)
 for i in [-1,1]:
  ball((i*.083,-.22,1.66),(.052,.031,.045),white)
  ball((i*.08,-.247,1.656),(.023,.012,.026),iron)
  box((i*.091,-.225,1.719),(.123,.025,.024),iron).rotation_euler.y=-i*.16
 ball((0,-.253,1.594),(.053,.047,.044),skin)
 ball((0,-.017,1.816),(.24,.223,.165),red)
 rod((0,-.021,1.742),(0,-.021,1.819),.247,red)
 box((0,-.265,1.762),(.391,.242,.038),red,.017)
s.render.engine='CYCLES';s.cycles.samples=4;s.render.resolution_x=480;s.render.resolution_y=480;s.render.resolution_percentage=100
s.world.color=(.32,)*3
for fn in [Cup,Die,Table,Front,Lamp,Bin,Walk,Milo]:
 if "--die" in __import__("sys").argv and fn!=Die:continue
 op.object.select_all(action="SELECT");op.object.delete()
 fn()
 op.object.select_all(action='SELECT');b.context.view_layer.objects.active=list(s.objects)[0]
 op.object.join();o=b.context.object;o.name=fn.__name__
 op.object.transform_apply(location=True,rotation=True,scale=True)
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
 op.object.mode_set(mode='EDIT');op.mesh.select_all(action='SELECT');op.uv.smart_project(island_margin=.002);op.object.mode_set(mode='OBJECT')
 size=max(o.dimensions);assert .03<size<8 and o.data.uv_layers.active
 print(fn.__name__,tuple(o.dimensions),len(o.data.polygons))
 op.export_scene.fbx(filepath=str(P/'Assets/Art/Models'/(fn.__name__+'.fbx')),use_selection=True,bake_space_transform=True,add_leaf_bones=False,bake_anim=False)
 mid=sum((Vector(x) for x in o.bound_box),Vector())/8
 op.object.camera_add(location=mid+Vector((.85,-1.95,1.1))*size)
 s.camera=b.context.object;s.camera.rotation_euler=(mid-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.clip_start=.001
 op.object.light_add(type='AREA',location=mid+Vector((-1,-2,3))*size)
 l=b.context.object;l.data.energy=240*size**2;l.data.shape='DISK';l.data.size=size*2;l.rotation_euler=(mid-l.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(P/'Tools/Blender/Previews'/(fn.__name__+'.png'));op.render.render(write_still=True)
