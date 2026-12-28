"""Hanbom school and student council jackets. The chest and sleeve lettering
are drawn here. Back artwork is prepared in lettering.py.
Coordinates follow tops.py in millimetres. Appliqué and lettering are surface
meshes, wrapped onto the underlying wool and leather instead of flat decals.
"""
from math import sin, cos, pi, exp, ceil
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from stitches import edge_stitches
from tops import Uniform, CREST, TAU, FABRICS, material, lerp, section, space

FABRICS.update({
    'TR.Crimson': '68101E', 'TR.Black': '111115', 'Leather.White': 'F6F5F4',
    'Knit.Crimson': '68101E', 'Knit.Black': '111115', 'Knit.White': 'F9F8F6',
    'Embroidery.White': 'FFFFFE', 'Embroidery.Silver': 'A9AAB4',
    'Metal.White': 'FCFAF6', 'Stitch.Crimson': '490A14', 'Stitch.Black': '08080B',
    'Stitch.PU': 'C9C9CE'
})


# Pixel coordinates of the photographed white-and-silver H, from its top left.
MONOGRAM = [(0,0),(61,0),(61,36),(52,36),(52,51),(76,51),(76,36),(67,36),
            (67,0),(128,0),(128,36),(120,36),(120,111),(128,111),(128,148),
            (67,148),(67,111),(76,111),(76,91),(52,91),(52,111),(61,111),
            (61,148),(0,148),(0,111),(9,111),(9,36),(0,36)]
# Photographed sleeve pattern, units on a 135 x 93 grid. Exterior loops
# run clockwise in image space, and the counter of the 4 runs the other way.
NUMERALS = {
    '2': [[(0,30),(0,16),(14,0),(48,0),(62,16),(62,42),(32,72),(42,72),
           (42,62),(62,62),(62,93),(0,93),(0,73),(40,34),(40,24),(37,20),
           (26,20),(23,24),(23,30)]],
    '4': [[(0,52),(31,0),(53,0),(53,52),(62,52),(62,72),(53,72),(53,93),
           (31,93),(31,72),(0,72)],[(16,52),(31,52),(31,26)]],
    '5': [[(0,0),(62,0),(62,20),(22,20),(22,33),(48,33),(62,47),(62,79),
           (48,93),(14,93),(0,79),(0,63),(22,63),(22,69),(25,73),(37,73),
           (40,69),(40,56),(37,52),(0,52)]]
}


def numeral(piece, digit, offset, place):
    """Miter a 1.6 mm satin edge, then subdivide before bending to the sleeve."""
    scale = 55/93
    outer = [[Vector(p) for p in loop] for loop in NUMERALS[digit]]
    inset = []
    for loop in outer:
        normals = [Vector((a.y-b.y,b.x-a.x)).normalized() for a,b in zip(loop,loop[1:]+loop[:1])]
        inset.append([p+(a+b)*(1.6/scale)/(1+a.dot(b))
                      for p,a,b in zip(loop,normals[-1:]+normals[:-1],normals)])

    piece.mats = ['Embroidery.Silver','Embroidery.White']
    indices = {}
    def vertex(p,r):
        key = tuple(round(x,4) for x in (*p,r))
        if key not in indices:
            indices[key] = len(piece.verts)
            piece.verts.append(space(place((p.x+offset-67.5)*scale,(46.5-p.y)*scale,r)))
        return indices[key]

    def triangle(a,b,c):
        if (b-a).cross(c-a) > 0:
            b,c = c,b
        for j in range(4):
            def point(i,k):
                return vertex(a+(b-a)*(.25*i)+(c-a)*(.25*k),2.6)
            for i in range(4-j):
                piece.faces.append((point(i,j),point(i+1,j),point(i,j+1)))
                piece.indices.append(1)
                if i+j<3:
                    piece.faces.append((point(i+1,j),point(i+1,j+1),point(i,j+1)))
                    piece.indices.append(1)

    points = [p for loop in inset for p in loop]
    for a,b,c in tessellate_polygon(inset):
        triangle(points[a],points[b],points[c])
    for base,inner in zip(outer,inset):
        for j in range(len(base)):
            for k in range(4):
                def edge(loop,u,r):
                    return vertex(loop[j-1].lerp(loop[j],u*.25),r)
                piece.faces.append((edge(base,k,1.4),edge(inner,k,2.6),
                                    edge(inner,k+1,2.6),edge(base,k+1,1.4)))
                piece.indices.append(0)


def applique(piece,path,place,border):
    """Fill a rectilinear outline with a connected mesh. Subdivide at every
    corner and inset keyline, so the silver border follows even concave cuts.
    """
    edges = [(min(a,c),min(b,d),max(a,c),max(b,d))
             for (a,b),(c,d) in zip(path,path[1:]+path[:1])]

    def grid(index):
        cuts = sorted({p[index]+s for p in path for s in (-border,0,border)})
        for a,b in zip(cuts,cuts[1:]):
            n = ceil((b-a)/7)
            for j in range(n):
                yield lerp(a,b,j/n)
        yield cuts[-1]

    def distance(x,y):
        return min(max(a-x,x-c,b-y,y-d,0) for a,b,c,d in edges)

    def point(x,y):
        if (x,y) not in vertices:
            depth = 1.4+min(1,distance(x,y)/border)*1.2
            vertices[x,y] = len(piece.verts)
            piece.verts.append(space(place(x,y,depth)))
        return vertices[x,y]

    vertices = {}
    piece.mats = ['Embroidery.Silver','Embroidery.White']
    xs,ys = list(grid(0)),list(grid(1))
    for left,right in zip(xs,xs[1:]):
        for top,bottom in zip(ys,ys[1:]):
            x,y = (left+right)/2,(top+bottom)/2
            if sum(x<a and b<y<d for a,b,c,d in edges)%2:
                piece.faces.append((point(left,bottom),point(right,bottom),
                                    point(right,top),point(left,top)))
                piece.indices.append(int(distance(x,y)>=border))


class Letterman(Uniform):
    def __init__(self,girl,style):
        # Reuse the ease and torso block of the school zip jacket.
        super().__init__(girl,'grey')
        self.style = style
        # Allow the 66 / 68 cm flat pattern to gather above the elastic rib.
        self.hem = 811 if girl else 826
        color = 'Crimson' if style=='school' else 'Black'
        self.fabric = 'TR.'+color
        self.leather = 'Leather.White'
        self.rib = 'Knit.'+color
        self.stripe = 'Knit.White'
        self.thread = 'Embroidery.White'
        self.seam = 'Stitch.'+color
        self.stitch = 'Stitch.PU'
        self.metal = 'Metal.White'
        self.block = [(self.hem,186,138,136),(self.hem+40,187,139,137),(885,187,141,140)] + [
            (z,w+(9 if z<1340 else 0),d+(5 if z<1330 else 0),b+(6 if z<1330 else 0))
            for z,w,d,b in self.block]
        material(self.leather).node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.46
        material(self.metal).node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.14

    def dims(self,z):
        w,d,b = super().dims(z)
        # Keep the elastic waist close to the skirt, with fullness just above.
        return w-9*exp(-((z-932)/80)**2),d,b

    def depth(self,x,z,back=False):
        d = super().depth(x,z,back)
        h = z-self.hem
        folds = 4.5*sin(21*x/183+.018*h)*exp(-((h-89)/34)**2)
        return d+folds*max(0,1-(x/185)**2)*(-1 if back else 1)

    def trim(self,piece,pt,n,wrap=True):
        piece.patch(self.rib,lambda u,v:pt(u,v,0),n,5,wrap)
        colors = [(.22,.34),(.66,.78)]
        for a,b in colors:
            piece.patch(self.stripe,lambda u,v:pt(u,lerp(a,b,v),.95),n,2,wrap)
        piece.seam(self.seam,lambda u:pt(u,.98,0),1,n)

    def body(self):
        self.torso()
        band = self.piece('waist rib')
        def hem(u,v,dr):
            z = self.hem+54*v
            t = TAU*u
            x = self.dims(z)[0]*sin(t)
            d = self.depth(x,z,cos(t)<0)
            return x+(3+dr)*sin(t),z,d+(4+dr)*cos(t)
        # Stop both white stripes beneath the continuous snap placket.
        self.trim(band,lambda u,v,r:hem(lerp(.012,.988,u),v,r),56,False)
        collar = self.piece('raised collar')
        def neckline(u,v,dr):
            t = lerp(.14,TAU-.14,u)
            z = lerp(1387-(62 if cos(t)>0 else 20)*cos(t)**2,1401-11*cos(t),v)
            x = (lerp(89,58,v)+dr)*sin(t)
            d = (lerp(87+10*max(0,cos(t)),61,v)+dr)*cos(t)
            if cos(t)>.01:
                d = max(d, self.depth(x,z)+4+dr)
            elif cos(t)<-.01:
                d = min(d, self.depth(x,z,True)-3-dr)
            return x,z,d
        self.trim(collar,neckline,56,False)
        collar.patch(self.rib,lambda u,v:tuple(lerp(a,b,v) for a,b in
                    zip(neckline(u,1,0),(sin(TAU*u)*43,1388,cos(TAU*u)*43))),56,1)
        # Shirt insert between raised ribs
        self.inset(collar,'Knit.Black',[(1325,-5,5),(1394,-18,18),(1400,-14,14)],6,n=6,m=8)
        placket = self.piece('snap placket')
        welt = self.inset(placket,self.fabric,[(self.hem,-17,17),(1338,-17,17)],
                          7,bulge=3,n=5,m=42)
        for u in (.01,.99):
            placket.seam(self.seam,lambda v:welt(u,v),1.2,41)
        for x in (-12,12):
            for i in range(60):
                z = self.hem+(1332-self.hem)*i/60
                placket.patch(self.seam,lambda u,v:(x+u*.85,z+v*3,self.depth(x,z+v*3)+9.9),1,1)
        # Ring snaps with a pressed, subtly domed enamel face
        snaps = self.piece('white snaps')
        for i in range(7):
            z = lerp(self.hem+57,1323,(i-1)/5) if i else self.hem+16
            def ring(u,v):
                r,h = [(10,8),(9.8,12),(8,14),(6.9,13),(5,14),(.2,15)][round(v*5)]
                x,zz = r*cos(TAU*u),z+r*sin(TAU*u)
                return x,zz,self.depth(x,zz)+h
            snaps.patch(self.metal,ring,16,5,True)
            snaps.patch(self.leather,
                        lambda u,v: tuple(a+(1 if j==2 else 0)
                            for j,a in enumerate(ring(u,.60+.40*v))),16,2,True)
        # Leather welt pockets with bar tacks and an inset dark opening
        pockets = self.piece('slanted welts')
        for side in (-1,1):
            def pocket(u,v,r=0):
                x = side*(137-v*55+u*27)
                z = self.hem+102+v*134+u*12
                return x,z,self.depth(x,z)+6+3*sin(pi*u)+r
            pockets.patch(self.leather,pocket,4,19,flip=side<0)
            pockets.patch(self.seam,lambda u,v:pocket(.62+.10*u,.03+.94*v,1.4),
                          1,17,flip=side<0)
            for u in (.09,.9):
                pockets.seam(self.stitch,lambda v:pocket(u,v,.6),.62,18)
            for v in (.015,.98):
                pockets.seam(self.stitch,lambda u:pocket(u,v,1.4),1.1,5)

    def sleeve(self,side):
        panel = self.piece('leather sleeve '+('L' if side>0 else 'R'))
        rows = [(824,37,37),(862,38,38),(869,41,42),(877,49,48),(890,53,53),
                (924,52,53),(965,51,52),(1005,52,53),(1060,54,53),(1120,55,58),
                (1180,59,62),(1250,60,70),(1310,60,69),(1343,55,61),(1360,43,48),
                (1371,28,29),(1375,16,17),(1376,.3,.3)]
        def sleeve(t,z,dr=0):
            cx = 236-(z-828)*.09 if z<1060 else 215-(z-1060)*.124
            cx -= max(0,z-1347)*.39
            cx += 6*exp(-((z-902)/110)**2)
            w,d = section(rows,z)
            if not self.girl:
                w *= 1-.092*exp(-((z-1300)/65)**2)
            folds = max(0,min(1,(z-868)/16,(1190-z)/55))
            dr += folds*(1.35*cos(6*t+z*.019)+3.5*cos(.139*z+sin(t*3)*2)*exp(-((z-1050)/98)**2)
                        +4.1*sin(.16*z+2*cos(t*2))*exp(-((z-897)/34)**2))
            return side*cx+(w+dr)*sin(t),z,(d+dr)*cos(t)
        levels = sorted({*[r[0] for r in rows],*range(883,1160,11)})
        panel.patch(self.leather,lambda u,v:sleeve(TAU*u,levels[round(v*(len(levels)-1))]),
                    24,len(levels)-1,True)
        panel.patch(self.rib,lambda u,v:sleeve(TAU*u,824,2-13*v),24,1,True,True)
        self.trim(panel,lambda u,v,r:sleeve(TAU*u,824+44*v,2+r),24)
        panel.seam(self.stitch,lambda v:sleeve(side*2.51,lerp(868,1340,v),.8),.92,44)
        # The left arm bears the class numerals. The right arm carries the
        # burgundy Hanbom shield, following the full curvature of the leather.
        def patch(x,z,r):
            return sleeve(side*pi/2+x/66,1245+z,2+r)
        if side>0:
            for year in ('24','25'):
                numerals = self.piece('class numerals')
                numerals.name = 'Year'+year
                for i,digit in enumerate(year):
                    numeral(numerals,digit,73*i,patch)
        else:
            self.piece('embroidered arm crest').patch(
                CREST,lambda u,v:patch((u-.5)*65,(v-.5)*79,1),18,14)

    def patches(self):
        h = self.piece('chenille H')
        def monogram(x,y,r):
            # Uniform scaling preserves the source's 128 : 148 proportions.
            x,z = 93+(x-64)*.59,1242+(74-y)*.59
            return x,z,self.depth(x,z)+r+2
        applique(h,MONOGRAM,monogram,4)

    def back(self):
        # Maintain UV orientation as seen by a viewer behind the model.
        name = 'Badge.Back.'+self.style
        if name not in bpy.data.materials:
            mat = material(CREST).copy()
            mat.name = name
            node = next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
            path = Path(__file__).with_name(self.style+'.png')
            node.image = bpy.data.images.load(str(path),check_existing=True)
            node.image.pack()
        def point(u,v):
            x,z = (.5-u)*305,973+314*v
            return x,z,self.depth(x,z,True)-4
        panel=self.piece('embroidered back')
        panel.patch(name,point,36,36)
        edge_stitches(self,panel)


def jacket(girl,style):
    if style not in ('school','council'):
        raise ValueError(style)
    coat = Letterman(girl,style)
    coat.body()
    for side in (-1,1):
        coat.sleeve(side)
    coat.patches()
    coat.back()
    return [piece.finish() for piece in coat.parts if piece.faces]
