# disegna una .scena: gli stessi modelli, nelle stesse posizioni del gioco
import sys,json
sys.path.insert(0,'/home/user/HUSTLE/Tools/Blender/Generators/city')
import bpy,preview,surfaces,folk
from mathutils import Matrix,Vector
S='/tmp/claude-0/s/551829093411/scratchpad/';T=Matrix(((-1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)));I=T.inverted()
for n,c in dict(folk.FIXED,**folk.DYED).items():
    try: surfaces.mat(n,c)
    except Exception: pass
def b(p): return Vector((-p[0],-p[2],p[1]))
for name in sys.argv[1:]:
    preview.clear();d=json.load(open(S+'mo/'+name+'.scena'));got={};mats={};col=bpy.context.scene.collection
    def mat(t):
        if not t: t=['Stone',1,1,1]
        k=t[0].split('.')[0];white=min(t[1:])>.999
        if white and k in surfaces.MATS:
            return surfaces.blender(k)
        key=k+'_%.2f_%.2f_%.2f'%tuple(t[1:])
        if key not in mats:
            m=bpy.data.materials.new(key);m.use_nodes=True;n=m.node_tree.nodes['Principled BSDF'];lin=[(c/12.92 if c<.04 else ((c+.055)/1.055)**2.4) for c in t[1:]];n.inputs['Base Color'].default_value=(*lin,1);n.inputs['Roughness'].default_value=.7;mats[key]=m
        return mats[key]
    for o in d['o']:
        m=o['m'];M=Matrix((m[0:4],m[4:8],m[8:12],(0,0,0,1)))
        if 'f' in o:
            f,node=o['f'].split('|')
            if f not in got:
                before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath='/home/user/HUSTLE/Assets/Resources/City/Models/'+f+'.fbx');new=[q for q in bpy.data.objects if q not in before];got[f]={}
                for q in new:
                    got[f][q.name.rsplit('.',1)[0] if q.name[-4:-3]=='.' else q.name]=(q.data,q.matrix_world.copy());
                    for c in list(q.users_collection): c.objects.unlink(q)
            src=got[f].get(node) or (list(got[f].values())[0] if len(got[f])==1 else None)
            if not src or not src[0]: continue
            q=bpy.data.objects.new(node,src[0].copy());names=[(x.name.rsplit('.',1)[0] if x and x.name[-4:-3]=='.' else x.name if x else 'Stone') for x in q.data.materials];run={t[0].split('.')[0]:t for t in o['t'] if t};odd=[t for n,t in run.items() if n not in names]
            for k,n in enumerate(names): q.data.materials[k]=mat(run.get(n) or (odd[0] if odd and (n.startswith('Wall') or n.startswith('Car') and len(n)==4) else [n,1,1,1]))
            col.objects.link(q);q.matrix_world=T@M@I@src[1]
        else:
            v=o['v'];me=bpy.data.meshes.new('m');i=o['i'];me.from_pydata([b(v[k:k+3]) for k in range(0,len(v),3)],[],[i[k:k+3] for k in range(0,len(i),3)]);me.materials.append(mat(o['t'][0]));me.shade_smooth();q=bpy.data.objects.new('m',me);col.objects.link(q);q.matrix_world=T@M@I
    c=d['cam'];inside=name.startswith('carrello')
    preview.stage((48,-150),0 if inside else 2.6,(.75,.8,.95) if not inside else (1,.82,.62),.9 if not inside else .75,20,(800,450))
    e=Vector(c[0:3]);fw=Vector(c[3:6]);preview.shot(S+'sc_'+name+'.png',tuple(e),tuple(e+fw),c[9]*1.55)
    print('FATTA',name,len(d['o']))
