# realesr (SRVGGNet) da .pth a onnx senza torch: si leggono solo i tensori, niente codice eseguito
import zipfile,pickle,collections,numpy as np,onnx,sys
from onnx import helper as h,TensorProto as T,numpy_helper as nh
def leggi(p):
    z=zipfile.ZipFile(p);r=[n for n in z.namelist() if n.endswith('data.pkl')][0];b=r[:-8]
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if n=='_rebuild_tensor_v2': return lambda st,o,sz,sd,*a:np.frombuffer(z.read(b+'data/'+st[1]),st[0])[o:o+int(np.prod(sz))].reshape(sz)
            if n=='OrderedDict': return collections.OrderedDict
            if n=='FloatStorage': return '<f4'
            if n=='HalfStorage': return '<f2'
            if n=='_rebuild_parameter': return lambda d,*a:d
            raise Exception((m,n))
        def persistent_load(s,i): return (i[1],i[2])
    d=U(z.open(r)).load(); return d.get('params_ema',d.get('params',d))
d=leggi(sys.argv[1]);N=[];I=[];x='x'
ks=sorted({int(k.split('.')[1]) for k in d})
for k in ks:
    w=np.array(d[f'body.{k}.weight'],dtype='f4')
    if w.ndim==4:
        I+=[nh.from_array(w,f'w{k}'),nh.from_array(np.array(d[f'body.{k}.bias'],dtype='f4'),f'b{k}')]
        N.append(h.make_node('Conv',[x,f'w{k}',f'b{k}'],[f'y{k}'],pads=[1]*4))
    else:
        I.append(nh.from_array(w.reshape(-1,1,1),f'w{k}'));N.append(h.make_node('PRelu',[x,f'w{k}'],[f'y{k}']))
    x=f'y{k}'
N.append(h.make_node('DepthToSpace',[x],['d'],blocksize=4,mode='CRD'))
I.append(nh.from_array(np.float32([1,1,4,4]),'s'));N.append(h.make_node('Resize',['x','','s'],['n'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor'))
N.append(h.make_node('Add',['d','n'],['o']))
g=h.make_graph(N,'g',[h.make_tensor_value_info('x',T.FLOAT,[1,3,None,None])],[h.make_tensor_value_info('o',T.FLOAT,[1,3,None,None])],I)
m=h.make_model(g,opset_imports=[h.make_opsetid('',17)]);m.ir_version=8;onnx.save(m,sys.argv[2])
