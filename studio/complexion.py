"""Fit original fictional skin colour to the sculpt and its separate eyes and lips.

A thin-plate spline maps millimetres on the facial plane to pigment coordinates.
The head shape, corneal curvature, lid contours and hair all remain 3D meshes.
"""
from pathlib import Path
import bpy
import numpy as np


def landmarks(face):
    girl = face.girl
    # Cheekbones, temples, mouth corners, chin, nostrils and nasion.
    points = [
        (0,44,393,259), (-46,36,215,288), (46,36,567,288),
        (-55,17,173,390), (55,17,612,390), (0,11,391,411),
        (-57,-17,171,528), (57,-17,611,528),
        (-42,-41,211,630), (42,-41,580,630),
        (0,-25,394,562), (0,-34,394,602), (0,-41,395,636),
        (-8,-38.4,362,619), (8.55,-38.4,427,619),
        (-16,-35,325,610), (16,-35,466,610),
        (-22.15,-54.1,299,702), (22.15,-53,494,701),
        (-12,-56.5,342,708), (12,-56.0,450,708),
        (0,-57.3,397,713), (0,-52,397,687), (0,-64,397,747),
        (0,-85,395,819), (-21,-73,311,787), (21,-73,478,787),
        (-36,-64,245,737), (36,-64,545,737)
    ] if girl else [
        (0,44,1168,240), (-46,36,991,272), (46,36,1340,272),
        (-55,17,953,360), (55,17,1386,360), (0,11,1169,393),
        (-57,-17,944,519), (57,-17,1393,519),
        (-42,-41,990,618), (42,-41,1350,618),
        (0,-25,1172,550), (0,-34,1173,586), (0,-41,1174,618),
        (-8.4,-38.4,1139,603), (9,-38.4,1214,601),
        (-17,-35,1098,593), (17,-35,1250,593),
        (-24.44,-58.2,1069,689), (24.44,-59.16,1284,689),
        (-13,-59.9,1118,696), (13,-60.6,1233,695),
        (0,-60.9,1175,700), (0,-56.6,1175,673), (0,-66.8,1175,735),
        (0,-89,1171,825), (-23,-77,1074,779), (23,-77,1271,779),
        (-39,-66,1008,733), (39,-66,1335,733)
    ]
    # Eye landmarks run from the tear duct to the temporal corner.
    eyes = [
        [(327,473,473),(306,446,470),(276,436,470),(246,440,465),(216,455,455)],
        [(459,474,474),(478,447,472),(506,437,473),(537,439,466),(565,455,455)]
    ] if girl else [
        [(1101,449,449),(1081,426,447),(1049,417,447),(1018,421,443),(984,436,436)],
        [(1241,449,449),(1260,425,446),(1288,417,446),(1320,419,442),(1353,435,435)]
    ]
    for side, eye in zip((-1,1),eyes):
        for k,(x,top,bottom) in zip((-1,-.56,0,.53,1),eye):
            lo,hi = face.aperture(k,side)
            a = side*(face.eye_center+face.eye_width*k)
            points.append((a,hi,x,top))
            if hi>lo:
                points.append((a,lo,x,bottom))
    return np.array(points,dtype=float)


def coordinates(face, positions):
    anchors = landmarks(face)
    p = anchors[:,:2]
    def basis(x):
        r2 = ((x[:,None,:]-p)**2).sum(axis=-1)
        return np.column_stack((r2*np.log(r2+1.e-12),np.ones(len(x)),x))
    matrix = basis(p)
    system = np.vstack([matrix, np.column_stack([matrix[:,-3:].T,np.zeros((3,3))])])
    weights = np.linalg.solve(system,np.vstack([anchors[:,2:],np.zeros((3,2))]))
    x,y,z = positions.T
    # Compress the outer edges of the chart before they reach the ears,
    # jaw or hairline on the source. Back of the skull has its own material.
    def edge(a,b,d):
        return np.minimum(a,b)+d*np.tanh(np.maximum(0.,a-b)/d)
    z = -edge(-edge(z,32.,12.),80.,16.)
    limit = np.interp(z,[-90,-80,-65,-45,22,38,44],[14,27,40,48,52,48,41])
    # Leave a nonzero derivative across the cheek and under the chin.
    # A hard clamp would turn small spots into visible streaks at the edge.
    extension = np.maximum(np.abs(x)-limit,0.)
    x = np.sign(x)*(np.minimum(np.abs(x),limit)+.38*extension+2.6*np.tanh(extension/5.))
    chart = np.column_stack((x,z))
    uv = np.vstack([basis(chunk)@weights for chunk in np.array_split(chart,1+len(x)//2048)])
    uv /= [1536.,1024.]
    uv[:,1] = 1.-uv[:,1]
    assert np.isfinite(uv).all() and uv.min()>0 and uv.max()<1
    return uv


def pigment(material):
    tree = material.node_tree
    shader = tree.nodes.get('Principled BSDF')
    bitmap = tree.nodes.new('ShaderNodeTexImage')
    bitmap.location=(-750,370)
    bitmap.image=bpy.data.images.load(str(Path(__file__).with_suffix('.png')),check_existing=True)
    if not bitmap.image.packed_file:
        bitmap.image.pack()
    mapping = tree.nodes.new('ShaderNodeUVMap')
    mapping.uv_map='Pigment'
    mapping.location=(-1010,380)
    tree.links.new(mapping.outputs[0],bitmap.inputs[0])
    tree.links.new(bitmap.outputs[0],shader.inputs['Base Color'])
    for node in list(tree.nodes):
        if node.type=='VERTEX_COLOR':
            tree.nodes.remove(node)
    # The tiled micro-relief has a separate chart to keep pore size constant.
    if material.name.startswith('Complexion'):
        grain = next(n for n in tree.nodes if n.type=='TEX_IMAGE' and n!=bitmap)
        tangent = tree.nodes.new('ShaderNodeUVMap')
        tangent.uv_map='Tangent'
        tangent.location=(-1010,-220)
        tree.links.new(tangent.outputs[0],grain.inputs[0])
        next(n for n in tree.nodes if n.type=='NORMAL_MAP').uv_map='Tangent'


def bind(face, mesh):
    obj = mesh.finish()
    data = obj.data
    xyz = np.array(mesh.points)*1000 - [0.,0.,1550.]
    uv = coordinates(face,xyz)
    corners = np.array(mesh.faces)
    if mesh is face.face:
        rear = mesh.material.copy()
        rear.name='Pinna and occiput'
        data.materials.append(rear)
        # Keep the folds of the ear and the unexposed scalp vertex-painted.
        assigned = (xyz[:,1][corners].mean(axis=1)>-21.)
        data.polygons.foreach_set('material_index',assigned.astype(np.int32))
        rear.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.58
        # glTF multiplies COLOR_0 by the base texture even when Blender's
        # vertex-colour node is unlinked. Use pure white on textured loops.
        data.color_attributes.remove(data.color_attributes[0])
        paint=data.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='CORNER')
        rgba=np.ones((len(corners),4,4),dtype=np.float32)
        rgba[assigned,:,:3]=np.array(mesh.colors)[corners[assigned]]/255.
        paint.data.foreach_set('color_srgb',rgba.ravel())
    else:
        data.color_attributes.remove(data.color_attributes[0])
    pigment(mesh.material)
    layer=data.uv_layers.new(name='Pigment',do_init=False)
    layer.data.foreach_set('uv',uv[corners].astype(np.float32).ravel())
    data.update()
    return obj
