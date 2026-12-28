"""Reopen the shipped .blend and test the exported browser assembly."""
import bpy
import json
import math
import struct
from pathlib import Path

scene=bpy.context.scene
directory=Path(__file__).resolve().parents[1]/'public'/'models'
tracks=json.loads((directory/'wind.json').read_bytes())
assert set(tracks)=={'hem','shirt','hair'}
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
        motion.setdefault(ob['wind'],ob)
assert motion.keys()==tracks.keys()
def position(obj,frame):
    scene.frame_set(frame)
    mesh=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    return [v.co.copy() for v in mesh.vertices]
for key,obj in motion.items():
    a,b=position(obj,1),position(obj,46)
    displacement=max((u-v).length for u,v in zip(a,b))
    print(key, obj.name, displacement)
    assert displacement>0.0001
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
    for node in doc['nodes']:
        track=node.get('extras',{}).get('wind')
        if track:
            assert track in tracks
            for prim in doc['meshes'][node['mesh']]['primitives']:
                assert len(prim['targets'])==3
print('OK',len(files),'GLBs,',len(scene.objects),'scene objects')
