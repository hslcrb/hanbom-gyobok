"""Reopen the shipped .blend and test the exported browser assembly."""
import sys, unittest
import bpy
import numpy as np
import json
import math
import struct
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import test_yarn

suite = unittest.defaultTestLoader.loadTestsFromModule(test_yarn)
assert unittest.TextTestRunner().run(suite).wasSuccessful()
scene=bpy.context.scene
directory=Path(__file__).resolve().parents[1]/'public'/'models'
tracks=json.loads((directory/'wind.json').read_bytes())
assert set(tracks)=={'yarn','hair'}
reports=json.loads((directory/'fabric.json').read_bytes())
assert len(reports)==26
total=0
for name,r in reports.items():
    assert r['crossings']==sum(p['rows']*p['cols'] for p in r['panels'])
    total+=r['crossings']
    assert r['panels'][r['probe']['index']]['primary']
    assert np.array(r['probe']['um']).shape==(3,2,2,12,12)
    primaries=[p for p in r['panels'] if p['primary']]
    assert all(0<p['rmsMM']<40 and 0<p['slipMicron']<500 for p in primaries)
    if '-' in name:
        assert len(primaries)==(2 if name.endswith('socks') else 3),name
print('Full fabric grids',total,'crossings')
for track in tracks.values():
    assert len(track)==scene.frame_end+1 and track[0]==track[-1]
    assert max(p[-1] for p in track)-min(p[-1] for p in track)>1

motion={}
for ob in scene.objects:
    if ob.type!='MESH':
        continue
    assert all(math.isfinite(x) for v in ob.data.vertices for x in v.co)
    assert not ob.data.validate(),ob.name
    if ob.get('wind'):
        motion.setdefault(ob['wind'],[]).append(ob)
        assert len(ob.data.shape_keys.key_blocks)==7
assert motion.keys()==tracks.keys()
def positions(ob,frame):
    scene.frame_set(frame)
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    a=np.empty((len(mesh.vertices),3),dtype='f')
    mesh.vertices.foreach_get('co',a.ravel())
    return a
for key,objects in motion.items():
    # Evaluate visible meshes from the shipped default outfit.
    for ob in objects:
        if not ob.visible_get():
            continue
        a=positions(ob,1)
        b=positions(ob,46)
        c=positions(ob,193)
        assert np.allclose(a,c,atol=2e-6),ob.name
        assert np.isfinite(b).all()
        value=np.linalg.norm(a-b,axis=-1).max()
        if ob.name.startswith(('Flow','Pleats','Leg panel','Part and fringe')) or 'body panels' in ob.name:
            print(key,ob.name,'mm',round(1000*value,3))
            assert value>.00005,ob.name
scene.frame_set(1)
for image in bpy.data.images:
    if image.source=='FILE':
        assert image.packed_file
files=list(directory.glob('*.glb'))
assert len(files)==33
for path in files:
    data=path.read_bytes()
    magic,version,size,length,typ=struct.unpack_from('<4sIII4s',data)
    assert magic==b'glTF' and version==2 and size==len(data) and typ==b'JSON'
    doc=json.loads(data[20:20+length])
    assert doc['meshes'] and not any('uri' in i for i in doc.get('images',[]))
    if path.stem.endswith('-head'):
        image_index=next(i for i,img in enumerate(doc['images']) if img['name']=='complexion')
        image_view=doc['bufferViews'][doc['images'][image_index]['bufferView']]
        start=28+length+image_view.get('byteOffset',0)
        assert data[start:start+image_view['byteLength']]==Path(__file__).with_name('complexion.png').read_bytes()
        painted=set()
        for mesh in doc['meshes']:
            for prim in mesh['primitives']:
                mat=doc['materials'][prim['material']]
                label=mat['name'].split('.')[0]
                if label not in ('Complexion','Cornea','Lips'):
                    continue
                painted.add(label)
                tex=mat['pbrMetallicRoughness']['baseColorTexture']
                assert doc['textures'][tex['index']]['source']==image_index
                assert 'TEXCOORD_'+str(tex.get('texCoord',0)) in prim['attributes']
                if label=='Complexion':
                    assert tex.get('texCoord',0)!=mat['normalTexture'].get('texCoord',0)
                    # Under glTF, an active vertex colour also tints the face
                    # texture. Every textured corner must be neutral white.
                    acc=doc['accessors'][prim['attributes']['COLOR_0']]
                    assert acc['componentType']==5123 and acc['normalized']
                    buf=doc['bufferViews'][acc['bufferView']]
                    start=28+length+buf.get('byteOffset',0)+acc.get('byteOffset',0)
                    white=np.frombuffer(data,'<u2',acc['count']*4,start)
                    assert (white==65535).all()
        assert painted=={'Complexion','Cornea','Lips'}
        assert sum(n.get('extras',{}).get('hairChains',0) for n in doc['nodes'])>1000
    if path.stem.endswith(('-council','-school')):
        # Catch stale exports even if the material and original file retain their names.
        style=path.stem.split('-')[-1]
        images={item['name']:doc['bufferViews'][item['bufferView']] for item in doc['images']}
        for suffix in ('','-normal'):
            name=style+suffix
            buffer=images[name]
            start=28+length+buffer.get('byteOffset',0)
            embedded=data[start:start+buffer['byteLength']]
            assert embedded==(Path(__file__).parent/(name+'.png')).read_bytes(),(path,name)
        years={n['name'][:6]:n for n in doc['nodes'] if n['name'].startswith('Year')}
        assert set(years)=={'Year24','Year25'}
        assert years['Year24'].get('scale')==[0,0,0]
        assert any(m.get('normalTexture') and m['name'].startswith('Badge.Back') for m in doc['materials'])
    if path.stem=='loom':
        assert doc.get('animations')
    if path.stem in reports or path.stem.endswith('-head'):
        animation,=doc['animations']
        assert animation['channels']
        for channel in animation['channels']:
            sampler=animation['samplers'][channel['sampler']]
            times=doc['accessors'][sampler['input']]
            assert times['count']==193 and abs(times['max'][0]-times['min'][0]-8)<.0001
            assert channel['target']['path']=='weights'
    for node in doc['nodes']:
        if path.stem in reports and 'mesh' in node:
            assert node['extras']['garment']==path.stem
            assert node['extras']['wind']=='yarn'
        track=node.get('extras',{}).get('wind')
        if track:
            assert track in tracks
            for prim in doc['meshes'][node['mesh']]['primitives']:
                assert len(prim['targets'])==6
                for target in prim['targets']:
                    a=doc['accessors'][target['POSITION']]
                    assert max(abs(k) for k in a['min']+a['max'])<(.056 if track=='hair' else .023)
print('OK',len(files),'GLBs,',len(scene.objects),'scene objects')
