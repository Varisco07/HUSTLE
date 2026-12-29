from pathlib import Path
import hashlib,inspect
# Reuse the original library and export settings without running its catalogue.
source=Path(__file__).with_name('street.py').read_text()
lib=source[:source.index('def Table')]
export=source[source.index('s.render.engine='):]
exec(lib)
def form(m,rows,x=0,n=24):
 verts=[];faces=[]
 for j,(z,w,d,y) in enumerate(rows):
  for i in range(n):
   a=math.tau*i/n
   verts.append((x+w*math.cos(a),y+d*math.sin(a),z))
   k=n*j+i;t=n*j+(i+1)%n
   if j:faces.append((k-n,t-n,t,k))
 faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
 mesh=b.data.meshes.new("Tailored");mesh.from_pydata(verts,[],faces)
 o=b.data.objects.new("Tailored",mesh);s.collection.objects.link(o);mesh.materials.append(m)
 for f in mesh.polygons:f.use_smooth=True
def Head():
 form(skin,[(-.07,.062,.07,0),(.025,.065,.074,0),(.04,.068,.087,-.034),(.065,.092,.10,-.025),(.145,.118,.123,-.008),(.22,.122,.119,0),(.287,.107,.099,0),(.315,.045,.055,0)])
 for i in [-1,1]:
  ball((i*.119,0,.134),(.023,.026,.041),skin)
  ball((i*.122,-.016,.113),(.011,.013,.012),gold)
  ball((i*.049,-.117,.165),(.029,.013,.014),white)
  ball((i*.046,-.129,.164),(.010,.005,.011),iron)
  ball((i*.043,-.134,.169),(.003,)*3,white)
  rod((i*.021,-.131,.193),(i*.081,-.103,.202+i*.006),.008,iron)
  rod((i*.105,-.054,.208),(i*.105,-.054,.115),.013,iron)
  rod((i*.005,-.133,.095),(i*.044,-.122,.086),.007,iron)
 ball((0,-.134,.14),(.019,.024,.038),skin)
 ball((0,-.149,.122),(.023,.016,.015),skin)
 form(iron,[(.023,.053,.077,-.033),(.044,.079,.094,-.033),(.065,.093,.097,-.026),(.077,.099,.098,-.021)])
 rod((-.032,-.129,.077),(.032,-.129,.079),.003,wood)
 form(iron,[(.194,.126,.112,.019),(.26,.134,.137,.007),(.307,.096,.096,0)])
 form(wood,[(.215,.137,.144,0),(.255,.141,.15,0),(.318,.119,.122,.016),(.354,.082,.084,.026),(.36,.03,.032,.03)])
 form(red,[(.21,.135,.143,0),(.218,.147,.152,0),(.272,.145,.154,.004),(.279,.133,.137,.005)])
 box((.048,-.145,.243),(.046,.012,.036),white,.005)
 box((.048,-.152,.243),(.022,.003,.009),wood)
def Jacket():
 form(green,[(.84,.184,.131,0),(.96,.208,.153,0),(1.04,.186,.134,0),(1.29,.226,.139,0),(1.381,.235,.123,0),(1.41,.174,.11,0),(1.44,.086,.084,0)])
 form(blue,[(.815,.182,.123,0),(.887,.204,.147,0)])
 form(white,[(1.365,.116,.112,0),(1.43,.101,.098,0),(1.47,.081,.087,0)])
 for i in [-1,1]:
  rod((.014*i,-.153,.89),(.014*i,-.144,1.32),.009,iron)
  rod((.014*i,-.144,1.32),(.124*i,-.084,1.428),.021,green)
  rod((i*.087,-.13,1.03),(i*.157,-.102,1.12),.009,blue)
  rod((i*.075,-.12,1.38),(i*.07,-.152,1.24),.004,white)
 box((.126,-.122,1.258),(.073,.018,.056),gold)
 box((.126,-.135,1.258),(.045,.009,.017),iron)
 for i in range(5):ball((0,-.153,1.29-.088*i),(.008,)*3,gold)
def Sleeve():
 form(green,[(-.536,.055,.061,-.076),(-.49,.076,.082,-.071),(-.34,.075,.079,-.014),(-.31,.089,.092,0),(-.22,.079,.083,0),(-.04,.094,.1,0),(.04,.083,.086,0),(.086,.045,.05,0)])
 rod((0,-.076,-.56),(0,-.076,-.5),.059,blue)
 rod((0,-.077,-.55),(0,-.077,-.54),.061,gold)
 ball((0,-.084,-.605),(.041,.062,.076),skin)
 for j in range(4):
  y=-.119+j*.025
  rod((0,y,-.633),(-.009,y-.009,-.716+abs(j-1)*.012),.013,skin)
 rod((0,-.129,-.578),(-.018,-.16,-.641),.019,skin)
def Jeans():
 form(blue,[(-.775,.068,.078,0),(-.717,.085,.089,0),(-.685,.07,.07,0),(-.46,.085,.096,-.013),(-.412,.091,.102,-.019),(-.365,.085,.091,0),(-.117,.1,.115,0),(.04,.101,.12,0)])
 rod((0,0,-.78),(0,0,-.731),.081,iron)
 box((0,-.049,-.845),(.166,.306,.102),iron,.046)
 box((0,-.05,-.88),(.175,.318,.041),white,.02)
 for i in range(3):box((0,-.089-.024*i,-.795),(.09,.009,.01),white)
def Store():
 for i in range(18):box((.93,-.222,.796+i*.092),(2.24,.045,.085),edge,.012)
 box((.93,-.244,.759),(2.29,.072,.097),iron)
 box((-1.37,-.199,3.98),(1.02,.468,.62),white,.049)
 for i in range(10):box((-1.7,-.44,3.76+i*.047),(.255,.022,.021),edge)
 rod((-1.19,-.45,3.98),(-1.19,-.432,3.98),.244,iron)
 for i in range(8):
  a=i*math.pi/4
  rod((-1.19,-.464,3.98),(-1.19+.23*math.cos(a),-.464,3.98+.23*math.sin(a)),.013,edge)
 for i in range(9):box((1.2,-.214,4.2+i*.235),(1.56,.078,.115),wood).rotation_euler.x=.43
def Bench():
 for i in range(5):box((0,i*.101-.2,.457),(1.84,.095,.059),wood,.016)
 for i in range(3):box((0,.24,.578+i*.105),(1.84,.061,.099),wood)
 for i in [-1,1]:
  for j in [-1,1]:rod((i*.71,j*.18,0),(i*.71,j*.17,.46),.037,iron)
  rod((i*.71,.26,.38),(i*.71,.26,.87),.028,iron)
def Parcel():
 for x,y,z,d in [(0,0,.21,.42),(.5,.12,.17,.34),(.022,0,.576,.31)]:
  box((x,y,z),(d*1.35,d,d),wear,.014)
  box((x,y,z),(.078,d+.006,d+.006),wood,.005)
  box((x-.101,y-d/2,z+.05),(.102,.009,.069),white)
 for i in range(2):
  x=-.49-i*.302
  form(iron,[(0,.152,.135,0),(.13,.21,.22,0),(.28,.164,.16,0),(.39,.043,.045,0),(.437,.082,.066,0)],x,12)
def Cover():
 rod((0,0,0),(0,0,.008),.325,iron)
 rod((0,0,.008),(0,0,.011),.296,edge)
 for i in range(-4,5):
  box((i*.057,0,.011),(.032,2*math.sqrt(.27**2-(i*.057)**2),.005),iron)
def Note():
 box((0,0,.003),(.145,.072,.006),green,.001)
 box((0,0,.006),(.135,.062,.001),white,.0004)
 box((0,0,.007),(.128,.057,.001),green,.0004)
 rod((0,0,.007),(0,0,.008),.022,wear)
def needed(fn):
 key=hashlib.sha256((lib+export+inspect.getsource(form)+inspect.getsource(fn)+b.app.version_string).encode()).hexdigest()
 mark=P/'Logs'/(fn.__name__+'.cache')
 if mark.exists() and mark.read_text()==key and (P/'Assets/Art/Models'/(fn.__name__+'.fbx')).exists() and (P/'Tools/Blender/Previews'/(fn.__name__+'.png')).exists():return False
 return key
for asset in [Head,Jacket,Sleeve,Jeans,Store,Bench,Parcel,Cover,Note]:
 key=needed(asset)
 if key:
  exec(export.replace('[Cup,Die,Table,Front,Lamp,Bin,Walk,Milo]','[asset]'))
  (P/'Logs'/(asset.__name__+'.cache')).write_text(key)