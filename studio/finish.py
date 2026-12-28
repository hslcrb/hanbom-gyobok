"""Static fit adjustments and short-range contact shading for the realtime renderer."""
from math import sin, cos, sqrt
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def smooth(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)

def fit(items, girl):
    # Ease the shoulder and bend each arm slightly at the elbow, applying the
    # same continuous field to the skin, cuff, surface trim and sleeve stripes.
    for ob in items:
        for vertex in ob.data.vertices:
            x,y,z=vertex.co
            side=1 if x>0 else -1
            arm=smooth((abs(x)-.152)/.065)*smooth((z-.61)/.10)
            elbow=smooth((1.29-z)/.24)*arm
            wrist=smooth((1.07-z)/.32)*arm
            y+=elbow*.018-wrist*(.047+(.009*side if girl else -.011*side))
            x+=side*(.008*elbow-.014*wrist)
            shoulder=smooth((z-1.17)/.21)*smooth((1.5-z)/.1)*smooth((abs(x)-.045)/.19)
            z-=shoulder*(.025 if girl else .018)
            x-=shoulder*side*(.009 if girl else 0)
            lean=smooth((z-1.405)/.26)
            x+=lean*(-.008 if girl else .004)
            vertex.co=x,y,z
        ob.data.update()

def shade(items):
    # Short hemispherical probes approximate creases and darken the area below
    # overlapping panels. Only used by glTF; Cycles traces the real geometry.
    points,faces=[],[]
    for ob in items:
        offset=len(points)
        points.extend(v.co for v in ob.data.vertices)
        faces.extend(tuple(i+offset for i in f.vertices) for f in ob.data.polygons)
    tree=BVHTree.FromPolygons(points,faces)
    directions=[]
    for i in range(24):
        a=i*2.399963
        z=(i+.5)/12-1
        r=sqrt(1-z*z)
        directions.append(Vector((r*sin(a),r*cos(a),z)))
    for ob in items:
        mesh=ob.data
        colors=mesh.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='POINT')
        mesh.update()
        rgba=[]
        for v in mesh.vertices:
            n=v.normal
            p=v.co+n*.00027
            hits=0
            for d in directions:
                dot=n.dot(d)
                if dot<.07:continue
                dist=tree.ray_cast(p,d,.058)[3]
                if dist!=None:
                    hits+=dot*(1-dist/.058)
            value=1-min(.54,hits*.092)
            rgba.extend((value,value,value,1))
        colors.data.foreach_set('color',rgba)
