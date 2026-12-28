"""Satin-edge stitches laid across the contours of the six back letters."""
from functools import lru_cache
from math import sin, cos, pi
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from tops import material

@lru_cache(None)
def outline(style):
    image=bpy.data.images.load(str(Path(__file__).with_name(style+'.png')),check_existing=True)
    w,h=image.size
    rgba=np.empty(4*w*h,dtype=np.float32)
    image.pixels.foreach_get(rgba)
    # Blender's pixel origin is at the bottom left. Only the top word consists
    # of cut appliqué. Leave the satin fill of the embroidered seal intact.
    alpha=rgba.reshape(h,w,4)[-int(.43*h):,:,3]
    edge=(alpha>.55)&((np.roll(alpha,1,0)<.55)|(np.roll(alpha,-1,0)<.55)|
                    (np.roll(alpha,1,1)<.55)|(np.roll(alpha,-1,1)<.55))
    edge[:3,:]=edge[-3:,:]=False
    smoothed=alpha.copy()
    for _ in range(6):
        smoothed=sum(np.roll(smoothed,s,a) for a in [0,1] for s in [-1,1])/4
    dy,dx=np.gradient(smoothed)
    occupied=np.zeros_like(edge)
    samples=[]
    for y,x in zip(*np.where(edge)):
        if occupied[y,x] or x<4 or x>w-5:continue
        normal=Vector((dx[y,x],dy[y,x]))
        if normal.length<.02:continue
        normal.normalize()
        samples.append((x/w,1-(alpha.shape[0]-y)/h,normal.x,normal.y))
        occupied[y-2:y+3,x-2:x+3]=True
    return samples

def edge_stitches(coat,panel):
    """Interpolate the actual carrier panel to stay flush on curved shoulders."""
    patch=coat.piece('satin stitched letter edging')
    patch.mats=['Embroidery.Silver']
    def pos(u,v):
        i,j=int(u*36),int(v*36)
        a,b=u*36-i,v*36-j
        base=j*37+i
        p,q,r,s=[Vector(panel.verts[base+n]) for n in (0,1,37,38)]
        return p.lerp(q,a).lerp(r.lerp(s,a),b)
    for u,v,dx,dy in outline(coat.style):
        bottom=len(patch.verts)
        for t in [0,.25,.5,.75,1]:
            # 1.12 mm span, rounded crown, lock below the outer edge.
            for offset in (-.155,0,.155):
                x=dx*(1.12*t-.08)-dy*offset
                y=dy*(1.12*t-.08)+dx*offset
                p=pos(u+x/305,v+y/314)
                p.y+=.00002+(.00018 if offset else .00028)*sin(pi*t)
                patch.verts.append(tuple(p))
        for row in range(4):
            for col in range(2):
                a=bottom+row*3+col
                patch.faces.append((a,a+3,a+4,a+1))
                patch.indices.append(0)
