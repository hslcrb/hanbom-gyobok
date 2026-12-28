"""Transfer the full yarn solutions onto Blender cloth and attached trims."""
from pathlib import Path
from math import pi, sin, cos
import hashlib
import json
import numpy as np
from mathutils.bvhtree import BVHTree
import tops
import yarn

CACHE = Path(__file__).parent.parent/'.yarn-cache'
CACHE.mkdir(exist_ok=True)
VERSION = hashlib.sha256(Path(yarn.__file__).read_bytes()).digest()


def samples(fps):
    frames = []
    for frame in range(fps*yarn.PERIOD+1):
        t=frame*2*pi/(yarn.PERIOD*fps)
        frames.append([round(value,7) for f,_,_ in yarn.GUST for value in (cos(f*t),sin(f*t))])
    return frames


def pattern(ob):
    """Top patterns are explicitly tracked. Bottoms and socks use body.grid."""
    mesh = ob.data
    key = mesh.as_pointer()
    if key in tops.PATTERNS:
        return tops.PATTERNS[key]
    if ob.name.startswith('Sock'):
        return [(0,len(mesh.vertices)//120,120,True,'Crew')]
    first = mesh.polygons[0].vertices
    cols = first[3]
    rows = len(mesh.vertices)//cols
    closed = len(mesh.polygons) == (rows-1)*cols
    assert (rows-1)*(cols if closed else cols-1)==len(mesh.polygons), ob.name
    return [(0,rows,cols,closed,mesh.materials[0].name)]


def calculate(grid,ma,wrap,bed,probe):
    # Exact duplicates (e.g. white and navy polo cuts) share one solution.
    digest=hashlib.sha256(VERSION)
    digest.update(repr((ma,wrap,bed,probe,grid.shape)).encode())
    digest.update(grid.tobytes())
    path=CACHE/(digest.hexdigest()+'.npz')
    if path.is_file():
        with np.load(path,allow_pickle=False) as file:
            return file['modes'],json.loads(str(file['report']))
    modes,report=yarn.panel(grid,ma,wrap,bed,probe)
    tmp=path.with_suffix('.tmp')
    with tmp.open('wb') as f:
        np.savez(f,modes=modes,report=json.dumps(report))
    tmp.replace(path)
    return modes,report


def support(name,ob):
    """Local restraint about the dressed rest position."""
    if name=='skirt':
        return .29
    if name in ('trousers','joggers','shorts'):
        return 1.26 if name=='shorts' else 1.65
    if 'sleeve' in ob.name:
        return 1.65
    return 1.


def base_panel(ob,first):
    return first and any(tag in ob.name for tag in
        ('body panels','sleeve L','sleeve R','Pleats','Leg panel','Sock ·'))


def transfer(xyz,indices,values,destination):
    """Barycentric transfer from the closest point on the sewn substrate.

    Fasteners and embroidery only follow the panel. Projecting vertex to
    triangle (not to the nearest vertex) avoids tearing the satin stitches.
    """
    tri = np.concatenate(indices)
    tree = BVHTree.FromPolygons(xyz.tolist(),tri.tolist(),all_triangles=True)
    hits = [tree.find_nearest(p)[:3:2] for p in xyz[destination]]
    coords,ids = zip(*hits)
    abc = tri[np.array(ids)]
    p,q,r = xyz[abc].transpose(1,0,2)
    u,v,w = q-p,r-p,np.asarray(coords)-p
    def dot(a,b):
        return (a*b).sum(axis=-1)
    uu,uv,vv = dot(u,u),dot(u,v),dot(v,v)
    wu,wv = dot(w,u),dot(w,v)
    den = np.maximum(uu*vv-uv*uv,1.e-25)
    s,t = [np.clip(x/den,0,1) for x in (wu*vv-wv*uv,wv*uu-wu*uv)]
    weights = np.stack([1-s-t,s,t],axis=-1)
    return np.einsum('nk,jnhk->jnh',weights,values[:,abc].transpose(0,1,3,2))


def fit(name,items):
    points=[]
    ranges=[]
    start=0
    for ob in items:
        count=len(ob.data.vertices)
        ranges.append(slice(start,start+count))
        start+=count
        vertices=np.empty((count,3),'f')
        ob.data.vertices.foreach_get('co',vertices.ravel())
        points.append(vertices)
    xyz=np.concatenate(points)
    scale=1.055 if name.startswith('Jun-') else 1.
    values=np.zeros((len(yarn.GUST)*2,len(xyz),3),'f')
    core=np.zeros(len(xyz),dtype=bool)
    faces=[]
    details=[]
    probe=None
    for ob,region in zip(items,ranges):
        for begin,rows,cols,wrap,material in pattern(ob):
            ma=material.split('.')[0]
            if ma not in yarn.MATERIALS:
                continue
            base=base_panel(ob,begin==0)
            sample=base and ('body panels' in ob.name or name=='skirt'
                 or ('Leg panel' in ob.name or 'Sock ·' in ob.name) and probe is None)
            offset=region.start+begin
            ids=np.arange(offset,offset+rows*cols).reshape(rows,cols)
            grid=xyz[ids]*scale
            # Thin yarn piping and seam threads ride the host mesh directly.
            if not base and min(yarn.arc(grid,k)[-1] for k in (0,1))<.001:
                continue
            bed=support(name,ob) if base else (4 if 'necktie' in ob.name else 26)
            modes,stats=calculate(grid,ma,wrap,bed,sample)
            if sample:
                probe=stats.pop('probe')
                probe['index']=len(details)
            stats['part']=ob.name
            stats['primary']=base
            details.append(stats)
            values[:,ids]=modes/scale
            if not base:
                continue
            core[ids]=True
            sewn=np.column_stack((ids,ids[:,0])) if wrap else ids
            a,b,c,d=[q.ravel() for q in (sewn[:-1,:-1],sewn[:-1,1:],sewn[1:,1:],sewn[1:,:-1])]
            faces.extend([np.stack((a,b,c),axis=1),np.stack((a,c,d),axis=1)])
    assert probe and faces, name
    if (~core).any():
        values[:,~core] += transfer(xyz,faces,values,~core)
    # A dressed pose supplies finite slack. Stop at the support envelope;
    # use one scale across all harmonics to preserve their relative phases.
    x,y,z=xyz.T
    if name=='skirt':
        slack=.00020+.021*np.clip((.916-z)/.33,0,1)**1.35
    elif name in ('trousers','joggers','shorts'):
        slack=.00025+.0045*np.clip((.91-z)/.31,0,1)
        slack*=.35+.65*np.clip(np.abs(x)/.05,0,1)
    elif name.endswith('-socks'):
        slack=.00014*np.clip((z-.056)/.044,0,1)
    else:
        slack=.00020+.0053*np.clip((1.395-z)/.302,0,1)
        slack*=1-.43*np.clip((np.abs(x)-.145)/.054,0,1)
    bound=np.hypot(values[::2],values[1::2]).sum(axis=0)
    amp=np.linalg.norm(bound,axis=-1)
    values*=np.minimum(1,slack/np.maximum(amp,1.e-12))[None,:,None]
    assert np.isfinite(values).all(),name
    stats=dict(panels=details, probe=probe,
               crossings=sum(p['rows']*p['cols'] for p in details))
    return stats,[(ob,xyz[r],values[:,r]) for ob,r in zip(items,ranges)]


def bind(name,items,frames):
    stats,meshes=fit(name,items)
    # The actual six signed coefficients reconstruct the time-domain field
    # with no resampling in space other than transfer to the display mesh.
    for ob,base,fields in meshes:
        animate(ob,'yarn',base,fields,frames)
        ob['garment']=name
    print('Solved',name,stats['crossings'],'crossings',len(stats['panels']),'panels',flush=True)
    return stats


def animate(ob,kind,base,fields,frames):
    ob['wind']=kind
    ob.shape_key_add(name='Basis')
    for i,field in enumerate(fields):
        key=ob.shape_key_add(name='%s %d %s'%(kind,yarn.GUST[i//2][0],('cos','sin')[i%2]),
                             from_mix=False)
        key.data.foreach_set('co',(base+field).ravel())
        key.slider_min=-1.
        key.keyframe_insert(data_path='value',frame=1)
        curve=ob.data.shape_keys.animation_data.action.fcurves[-1]
        curve.keyframe_points.add(len(frames)-1)
        co=np.column_stack((np.arange(1,len(frames)+1),np.asarray(frames)[:,i]))
        curve.keyframe_points.foreach_set('co',co.astype('f').ravel())
        for point in curve.keyframe_points:
            point.interpolation='LINEAR'
        curve.update()
