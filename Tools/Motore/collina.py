import sys,json,math as m,collections
sys.path.insert(0,'/home/user/HUSTLE/Tools/Blender/Generators/city')
import terrain as t
from mathutils.bvhtree import BVHTree
from mathutils import Vector
L=json.load(open('/home/user/HUSTLE/Assets/Resources/City/Layout.json'))
def boxmesh(s):
    a=m.radians(s['r']);c,k=m.cos(a),m.sin(a);V=[]
    for x in(-.5,.5):
        for y in(-.5,.5):
            for z in(-.5,.5):
                u,w=x*s['sx'],z*s['sz'];V.append((s['x']+u*c+w*k,s['y']+y*s['sy'],s['z']-u*k+w*c))
    return V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
V,F,own=[],[],[]
for n,s in enumerate(L['solids']):
    v,f=boxmesh(s);o=len(V);V+=v;F+=[tuple(i+o for i in q) for q in f];own+=[('box',n)]*6
hv,hf=[],[]
for n,h in enumerate(L['hulls']):
    o=len(hv);hv+=[tuple(h['v'][i:i+3]) for i in range(0,len(h['v']),3)];hf+=[tuple(i+o for i in h['t'][k:k+3]) for k in range(0,len(h['t']),3)]
boxes=BVHTree.FromPolygons(V,F);hull=BVHTree.FromPolygons(hv,hf)
def ground(x,z):
    r=hull.ray_cast(Vector((x,60,z)),Vector((0,-1,0)));return r[0].y if r[0] else None
def first(x,z):
    a=ground(x,z);r=boxes.ray_cast(Vector((x,60,z)),Vector((0,-1,0)));b=r[0].y if r[0] else None
    return max([q for q in (a,b) if q is not None] or [None])
if __name__=='__main__':
    print('LANE',[(round(a,1),round(b,1)) for a,b in t.LANE][:60]);print('FOOT',[(round(a,1),round(b,1)) for a,b in t.FOOT]);print('VILLE',t.VILLAS,'lung',t._lane.length)
    for name,line,w in(('strada',t._lane,2.1),('sentiero',t._foot,.8)):
        last=None;seen=collections.Counter()
        for i in range(int(line.length/.5)):
            p=line.interpolate(i*.5);q=line.interpolate(min(line.length,i*.5+.4));d=Vector((q.x-p.x,0,q.y-p.y)).normalized();n=Vector((-d.z,0,d.x))
            g=ground(p.x,p.y);f=first(p.x,p.y)
            if g is None: seen['senza suolo']+=1;print(name,i*.5,'senza suolo',round(p.x,1),round(p.y,1));continue
            if last is not None and abs(g-last)/.5>.55: print(name,i*.5,'pendenza',round((g-last)/.5,2),round(p.x,1),round(p.y,1))
            last=g
            for s in(-w,-w/2,0,w/2,w):
                e=Vector((p.x,0,p.y))+n*s;gy=ground(e.x,e.z)
                if gy is None:continue
                for h in(.35,1,1.7):
                    o=Vector((e.x,gy+h,e.z));r=boxes.ray_cast(o,d,.5)
                    if r[0]: seen[own[r[2]][1]]+=1
                if abs(gy-g)>.7: seen['bordo ripido']+=1
        for k,c in seen.most_common(14):
            s=L['solids'][k] if isinstance(k,int) else None
            near=min(L['items'],key=lambda i:(i['x']-s['x'])**2+(i['z']-s['z'])**2)['m'] if s else ''
            print(name,'OSTACOLO',c,k,near,s)
    bad=0;tot=0
    for x in range(288,346,1):
        for z in range(-50,105,1):
            g,f=ground(x,z),first(x,z);tot+=1
            if g is None: continue
            if f-g>.3: bad+=1
    print('punti dove il suolo del gioco e\' sopra un oggetto',bad,'su',tot)
    tr=collections.defaultdict(list)
    for s in L['solids']:
        i=min(L['items'],key=lambda i:(i['x']-s['x'])**2+(i['z']-s['z'])**2 if i['m'].startswith(('Tree','Pine','Cypress')) and i['m']!='TreeBed' else 1e9)
        if (i['x']-s['x'])**2+(i['z']-s['z'])**2<.2: tr[i['m']].append((round(s['sx']/i['s'],2),round(s['sy']/i['s'],2),round(s['sz']/i['s'],2)))
    for k,v in tr.items(): print(k,len(v),collections.Counter(v).most_common(3))
    b=[s for s in L['solids'] if min(((i['x']-s['x'])**2+(i['z']-s['z'])**2 for i in L['items'] if i['m']=='TreeBed'),default=9)<.1];print('aiuole con solido',len(b),b[:2])
