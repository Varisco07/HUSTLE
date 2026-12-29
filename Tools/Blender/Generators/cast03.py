import bpy as b, math as m, pathlib, hashlib, sys
from mathutils import Vector
P=pathlib.Path.cwd()
out=P/'Assets/Resources/Cast03.fbx'
preview=P/'Tools/Blender/Previews/Cast03.png'
cache=P/'Logs/Cast03.cache'
key=hashlib.sha256(pathlib.Path(__file__).read_bytes()+b.app.version_string.encode()).hexdigest()
if out.exists() and preview.exists() and cache.exists() and cache.read_text()==key:sys.exit(0)
s=b.context.scene
op=b.ops
op.object.select_all(action='SELECT');op.object.delete()
palette=dict(Skin='bb7957',Ink='241d20',Eye='f6e5ce',Cloth='394348',Trim='252930',Pants='435064',Sole='b4aa98',Lip='66382d',Hair='332728')
mats={}
for k,h in palette.items():
 mat=b.data.materials.new(k);mat.diffuse_color=tuple((x/255)**2.2 for x in bytes.fromhex(h))+(1,);mat.use_nodes=True;mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=mat.diffuse_color;mats[k]=mat
parts={}
def add(o,mat):
 o.data.materials.append(mats[mat]);parts.setdefault(group,[]).append(o)
 for f in o.data.polygons:f.use_smooth=True
 return o
def ball(x,y,z,a,d,h,mat,tilt=0):
 op.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=(x,y,z))
 o=b.context.object;o.scale=(a,d,h);o.rotation_euler.y=tilt
 return add(o,mat)
def loft(mat,rings,n=24):
 v=[];f=[]
 for z,w,d,y in rings:
  for i in range(n):
   a=i*m.tau/n
   def curve(t):return m.copysign(abs(t)**.81,t)
   v.append((w*curve(m.cos(a)),y+d*curve(m.sin(a)),z))
 for j in range(len(rings)-1):
  for i in range(n):
   a=j*n+i;c=j*n+(i+1)%n;f.append((a,c,c+n,a+n))
 f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
 mesh=b.data.meshes.new(group);mesh.from_pydata(v,[],f)
 o=b.data.objects.new(group,mesh);s.collection.objects.link(o);return add(o,mat)
group='Torso'
loft('Cloth',[(.795,.19,.14,0),(.82,.214,.15,0),(.88,.216,.16,0),(.95,.205,.152,0),(1.24,.243,.165,0),(1.31,.236,.153,0),(1.37,.185,.126,0),(1.395,.102,.1,0)])
ball(0,0,1.399,.094,.099,.115,'Skin')
ball(0,0,.842,.202,.143,.129,'Pants')
group='Hood'
ball(0,.086,1.36,.231,.161,.123,'Trim')
for i in [-1,1]:
 ball(i*.095,-.153,1.195,.006,.007,.123,'Sole',i*.07)
loft('Trim',[(.895,.146,.012,-.149),(.925,.143,.014,-.15),(1.028,.095,.013,-.156),(1.04,.09,.011,-.155)])
group='Face'
loft('Skin',[(1.403,.064,.073,-.055),(1.418,.102,.107,-.048),(1.47,.138,.139,-.029),(1.56,.166,.162,-.009),(1.68,.176,.169,0),(1.78,.148,.14,0),(1.831,.086,.092,0),(1.84,.025,.031,0)])
loft('Skin',[(1.529,.021,.017,-.175),(1.54,.032,.029,-.181),(1.564,.026,.026,-.179),(1.63,.012,.014,-.161)])
for i in [-1,1]:
 ball(i*.166,0,1.564,.028,.027,.049,'Skin')
 ball(i*.071,-.158,1.624,.052,.017,.035,'Eye',i*-.07)
 ball(i*.071,-.159,1.653,.055,.018,.017,'Skin',i*-.07)
group='Pupils'
for i in [-1,1]:
 ball(i*.061,-.175,1.626,.016,.006,.019,'Ink')
 ball(i*.061-.004,-.181,1.633,.004,.002,.004,'Eye')
 group='Brow'+str(i)
 ball(i*.073,-.171,1.673,.061,.012,.012,'Ink',-i*.14)
 group='Pupils'
group='Mouth';ball(0,-.17,1.492,.06,.006,.0048,'Lip')
group='Beanie'
ball(0,.012,1.769,.195,.19,.149,'Trim')
loft('Trim',[(1.696,.189,.185,0),(1.703,.201,.194,0),(1.771,.2,.194,0),(1.78,.19,.185,0)])
for i in range(52):
 a=i*m.tau/52
 ball(.194*m.cos(a),.189*m.sin(a),1.739,.004,.004,.035,'Cloth')
group='Cap';ball(0,0,1.745,.192,.189,.132,'Cloth');ball(0,-.172,1.713,.184,.131,.014,'Trim')
group='Crop';ball(0,.028,1.749,.183,.183,.121,'Hair')
for i in range(-3,4):ball(i*.042,-.118+.006*i*i,1.75+.012*m.sin(i*2),.052,.057,.063,'Hair')
group='Leg'
loft('Pants',[(.117,.078,.084,0),(.155,.084,.093,0),(.19,.08,.095,0),(.483,.089,.108,-.014),(.785,.102,.137,0),(.86,.098,.118,0)])
loft('Trim',[(.02,.089,.154,-.05),(.083,.092,.159,-.05),(.109,.088,.145,-.046),(.165,.079,.094,0)])
loft('Sole',[(.003,.085,.15,-.05),(.012,.094,.162,-.05),(.043,.094,.162,-.05),(.048,.089,.158,-.05)])
group='Upper'
loft('Cloth',[(.997,.073,.076,0),(1.045,.082,.084,0),(1.273,.092,.098,0),(1.32,.083,.086,0),(1.35,.052,.062,0),(1.36,.02,.025,0)])
group='Lower'
loft('Cloth',[(.754,.057,.061,-.065),(.78,.059,.067,-.062),(.804,.071,.075,-.061),(.99,.081,.083,0),(1.052,.073,.074,0),(1.073,.049,.05,0)])
ball(0,-.079,.701,.054,.064,.093,'Skin');ball(-.033,-.126,.718,.025,.027,.051,'Skin')
group='Grip'
ball(0,0,0,.051,.056,.031,'Skin')
for i in range(4):
 x=(i-1.5)*.021
 ball(x,.045,-.012,.012,.014,.036-abs(x)*.21,'Skin')
 ball(x,.025,.009,.012,.037,.015,'Skin')
ball(-.038,-.039,-.019,.032,.017,.017,'Skin',-.42)
ball(.043,-.063,-.015,.043,.09,.032,'Skin',.13)
objects={}
for name,items in parts.items():
 op.object.select_all(action='DESELECT')
 for o in items:o.select_set(True)
 b.context.view_layer.objects.active=items[0]
 if len(items)>1:op.object.join()
 o=b.context.object;o.name=name;objects[name]=o
 op.object.transform_apply(location=True,rotation=True,scale=True)
 op.object.material_slot_remove_unused()
 assert max(o.dimensions)<1.1 and min(o.dimensions)>0
op.object.select_all(action='SELECT')
op.export_scene.fbx(filepath=str(out),use_selection=True,bake_space_transform=True,add_leaf_bones=False,bake_anim=False)
for k in ['Grip','Cap','Crop']:objects[k].hide_render=True
for k in ['Upper','Lower','Leg']:
 o=objects[k];o.location.x=.106 if k=='Leg' else .26
 twin=o.copy();s.collection.objects.link(twin);twin.location.x*=-1;twin.scale.x=-1
s.render.engine='CYCLES';s.cycles.samples=6;s.render.resolution_percentage=100;s.render.resolution_x=540;s.render.resolution_y=740
s.world.color=(.32,)*3
op.object.camera_add(location=(1.03,-4.3,1.6));s.camera=b.context.object
def aim(o,z):o.rotation_euler=(Vector((0,0,z))-o.location).to_track_quat('-Z','Y').to_euler()
aim(s.camera,.965);s.camera.data.lens=72
op.object.light_add(type='AREA',location=(-2,-3,4));l=b.context.object;l.data.energy=360;l.data.size=3;aim(l,1.3)
s.render.filepath=str(preview);op.render.render(write_still=True)
s.camera.location=(.22,-1.48,1.63);aim(s.camera,1.617);s.render.filepath=str(P/'Logs/Face03.png');op.render.render(write_still=True)
cache.write_text(key)

