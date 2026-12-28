"""Check the shipped wrist and hem geometry, including every displayed frame.

Run blender -b Hanbom.blend -t 2 --python-exit-code 1 -P studio/check_clearance.py.
The two colourways share pattern pieces; check that equivalence explicitly.
"""
from pathlib import Path
import json
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

tracks = json.loads((Path(__file__).resolve().parents[1]/'public/models/wind.json').read_text())


def mesh(ob):
    """Cache the actual shape-key coordinates and triangle indices."""
    def coordinates(block):
        points = np.empty((len(ob.data.vertices),3), np.float32)
        block.foreach_get('co',points.ravel())
        return points
    xyz = coordinates(ob.data.vertices)
    targets = ob.data.shape_keys
    deltas = np.array([coordinates(key.data)-xyz for key in list(targets.key_blocks)[1:]]) if targets else None
    faces = [p.vertices[:] for p in ob.data.polygons]
    def at(weights):
        pts = xyz if deltas is None else xyz+np.einsum('a,abc->bc',weights,deltas)
        return BVHTree.FromPolygons(pts.tolist(),faces)
    return at, xyz, deltas


def verify(person, lower):
    def parts(style, tags):
        objects = bpy.data.collections[person+' / '+style].objects
        return [mesh(o) for o in sorted(objects, key=lambda x:x.name)
                if any(token in o.name for token in tags)]
    def panels(tags):
        red = parts('school',tags)
        black = parts('council',tags)
        assert len(red)==len(black)==2
        for a,b in zip(red,black):
            np.testing.assert_allclose(a[1],b[1],atol=1e-7)
            np.testing.assert_allclose(a[2],b[2],atol=1e-7)
        return [sample for sample,_,_ in red]
    wrists = panels(['ribbed cuff'])
    hems = panels(['waist rib','TR body panels'])
    arms = [f(None) for f,_,_ in parts('body',['Arm and hand'])]
    waist = [f for f,x,_ in parts(lower,['Pleats','Skirt band','Leg panel','Waistband','Pressed seam'])
             if x[:,2].max()>.76]
    assert len(arms)==2 and len(waist)>=2
    # All pieces in the same outfit have the same root transform.
    for frame,w in enumerate([[0]*6]+tracks['yarn']):
        tests = [(wrists,arms),(hems,[sample(w) for sample in waist])]
        for subject,obstacles in tests:
            for sample in subject:
                tree = sample(w)
                assert all(not tree.overlap(other) for other in obstacles), (person,lower,frame)
    print(person, lower, 'rest +', len(tracks['yarn']), 'poses clear')


verify('Yun','skirt')
verify('Jun','trousers')
