"""Hanbom school and student council jackets. The chest and sleeve lettering
are drawn here. Back artwork is prepared in lettering.py.
Coordinates follow tops.py in millimetres. Appliqué and lettering are surface
meshes, wrapped onto the underlying twill and leather.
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


def gathered(t):
    """A compressed pleat has a narrow valley between two soft ridges."""
    return (2*t*t-1)*exp(-t*t)


def seam_stitches(piece,thread,fn,count):
    """Raised lockstitch dashes on an existing panel seam."""
    for i in range(count):
        piece.patch(thread,lambda u,v:fn((i+.12+.76*v)/count,2*u-1),1,1)


# Landmarks in the supplied 819 x 2048 front proof. Their projection is
# independent of the detail grid used for cutting letters and sleeve numbers.
SNAPS = (161,207,264,320,373,399,413)
NECK,HEM = 95,418
CHEST_X = 226


class Letterman(Uniform):
    def __init__(self,girl,style):
        super().__init__(girl,'grey')
        self.style = style
        # Allow the 66 / 68 cm flat pattern to gather above the elastic rib.
        self.hem = 811 if girl else 826
        self.scale = (1412-self.hem)/(HEM-NECK)
        self.band = self.height(391)
        color = 'Crimson' if style=='school' else 'Black'
        self.fabric = 'TR.'+color
        self.leather = 'Leather.White'
        self.rib = 'Knit.'+color
        self.stripe = 'Knit.White'
        self.thread = 'Embroidery.White'
        self.seam = 'Stitch.'+color
        self.stitch = 'Stitch.PU'
        self.metal = 'Metal.White'
        # X is taken across the flat pattern. Y measures front and back
        # clearances independently to accommodate the skirt and the placket.
        extra = 0 if girl else 5
        b = self.band
        self.block = [
            (self.hem,190,137,136), (b-7,190,138,138), (b,191,138,138),
            (b+5,195,141,141), (b+12,199,146,146), (b+28,201,145,145),
            (b+56,202,141,140), (967,199,135,134), (1024,194,129,128),
            (1095,195+extra,127,121), (1155,199+extra,129,121),
            (1205,204+extra,131,120), (1250,207+extra,127,115),
            (1300,206+extra,112,109), (1333,199+extra,99,101),
            (1350,191+extra,91,95), (1367,162,79,82),
            (1380,111,67,70), (1394,60,54,57), (1402,48,49,50)]
        leather = material(self.leather).node_tree.nodes['Principled BSDF']
        leather.inputs['Roughness'].default_value = .43
        material(self.metal).node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.14

    def height(self,y):
        return self.hem + self.scale*(HEM-y)

    def dims(self,z):
        return section(self.block,z)

    def depth(self,x,z,back=False):
        w,front,rear = self.dims(z)
        facing = -1 if back else 1
        d = rear if back else front
        h = z-self.band
        r = abs(x)/w
        if r>=1:
            return 0
        if h>0:
            # Fullness away from the stiffer placket. The knit band pulls
            # on the gathered fabric, compressing the last 60–90 mm.
            side = -1 if x<0 else 1
            a = abs(x)
            crease = 0.
            if h<160:
                for j,k in enumerate((47,92,132,169)):
                    drift = (.08+.11*sin(3.8*j+side))*h
                    t = (a-k+drift+3*sin(.035*h+j))/(8+h*.082)
                    crease += (6.2+2*sin(.7*j+side))*gathered(t)
                crease *= (1-exp(-h/6))*exp(-((h-26)/65)**2)
                # Fabric flares out just above the folded binding.
                crease += 3.3*exp(-((h-13)/9)**2)*sin(.053*x+1.2)
                crease += 2.7*gathered((h-57+.045*x+5*cos(.042*x))/13)
            # Diagonal stress lines originate at the armhole and dissipate
            # before meeting the front closure. Back artwork stays smooth.
            tension = exp(-((a-164)/57)**2)
            crease += 5.8*tension*gathered((z-1102-.61*(a-150))/15)
            crease += 4.7*tension*gathered((z-1153+.45*(a-150))/13)
            crease += 2.7*tension*gathered((z-1009+.47*(a-130))/15)
            crease += 2.1*sin(x*.084+z*.016)*exp(-((z-1040)/169)**2)
            crease += 3.2*exp(-((a-78)/37)**2)*gathered((z-1002-.34*a)/17)
            if not back:
                # Snap tension pulls the cloth in a little under each cap.
                crease *= min(1,a/35)
                crease -= 2*exp(-(a/31)**2)*sum(exp(-((z-self.height(y))/23)**2) for y in SNAPS)
            d += crease
        return facing*d*(1-r**2.46)**.5

    def trim(self,piece,pt,n,wrap=True):
        # A single rib surface with flush colour changes. The two ivory yarn
        # bands replace whole courses, rather than hovering over a second mesh.
        rows = [(0,-1.0),(.04,0),(.235,.25),(.337,.32),(.52,.38),
                (.663,.33),(.765,.27),(.965,.05),(1,-.7)]
        piece.mats = [self.rib,self.stripe]
        def stitch(u,v):
            f,dr = rows[round(v*(len(rows)-1))]
            fluting = .36 if round(u*n)%2 else -.36
            return pt(u,f,dr+fluting)
        piece.patch(self.rib,stitch,n,len(rows)-1,wrap)
        for row in (2,5):
            piece.indices[n*row:n*(row+1)] = [1]*n

    def body(self):
        panel = self.piece('TR body panels')
        b = self.band
        zs = sorted({z for z,*_ in self.block if z>=b}|
                    {b-4,b+20,b+40,b+76}|set(range(960,1200,12)))
        def shell(u,z):
            w = self.dims(z)[0]
            x = w*sin(TAU*u)
            return x,z,self.depth(x,z,cos(TAU*u)<0)
        panel.patch(self.fabric,lambda u,v:shell(u,zs[round(v*(len(zs)-1))]),
                    96,len(zs)-1,True)
        band = self.piece('waist rib')
        def hem(u,v,dr):
            z = lerp(self.hem,b,v)
            t = lerp(.0115, .9885, u)*TAU
            x = self.dims(z)[0]*sin(t)
            d = self.depth(x,z,cos(t)<0)
            return x+(2+dr)*sin(t),z,d+(2.5+dr)*cos(t)
        self.trim(band,hem,304,False)
        band.seam(self.seam,lambda u:hem(u,.98,.25),1.06,80)
        # Turn the knit back inside the waist. Keep the underside clear of
        # skirt pleats in the full range of the animated hem.
        band.patch(self.rib,lambda u,v:hem(u,.02,-.2-4*v),72,1,False,True)
        self.collar()
        self.placket()
        self.pocket_welts()

    def collar(self):
        collar = self.piece('folded V collar')
        apex = self.height(151)
        # Match the 181–273 opening. Both rib ends taper to a V on the fly.
        # The facing is behind the ribs and curved inward at centre front.
        def neckline(u,v,dr):
            t = TAU*u
            s,c = sin(t),cos(t)
            x = (92-v*34+dr)*s
            if c>=0:
                h = abs(s)
                low = lerp(apex,1386,h)
                high = lerp(apex+9,1408,h**.57)
                z = lerp(low,high,v)
                # Keep continuous depth as the neck rib passes the shoulder.
                inner = (lerp(87,62,v)+dr)*c
                d = max(inner,self.depth(x,z)+(4+dr+2*sin(pi*v))*min(1,c*4))
            else:
                z = lerp(1386-17*c*c,1408+4*c*c,v)
                inner = (lerp(84,62,v)+dr)*c
                d = min(inner,self.depth(x,z,True)-(3+dr)*min(1,-c*4))
            return x,z,d
        self.trim(collar,neckline,160)
        collar.seam(self.seam,lambda u:neckline(u,.01,0),1.14,84)
        collar.seam(self.rib,lambda u:neckline(u,.99,0),1.5,84)
        collar.patch(self.rib,lambda u,v:tuple(lerp(a,b,v) for a,b in
                     zip(neckline(u,.98,0),neckline(u,.98,-6))),72,1,True)
        def lining(u,v):
            x=(2*u-1)*(7+v*50)
            z=lerp(apex,1401,v)
            return x,z,self.depth(x,z)+1.6
        collar.patch('Knit.Black',lining,12,18)
        # Polyester binding under the back neck.
        collar.patch('Nylon.Track',lambda u,v:tuple(lerp(a,b,v) for a,b in
                    zip(neckline(.25+.5*u,1,-1),(cos(pi*u)*43,1382,-sin(pi*u)*43))),
                    32,3)

    def placket(self):
        fly = self.piece('snap placket')
        apex = self.height(151)
        def welt(u,v,extra=0):
            z=lerp(self.hem,apex+3,v)
            x=lerp(-16,18,u)
            return x,z,self.depth(x,z)+4+2.3*sin(pi*u)+extra
        fly.patch(self.fabric,welt,6,60)
        for u in (0,1):
            fly.patch(self.fabric,lambda t,v:welt(u,v,-4.3*t),1,60,flip=u==1)
            fly.seam(self.seam,lambda v:welt(u,v),.88,60)
            seam_stitches(fly,self.seam,
                lambda v,r:welt(abs(u-.11)+r*.011,v,.48),86)
        fly.patch(self.fabric,lambda u,v:welt(u,0,-5*v),5,1,flip=True)
        # A 16 mm painted cap over a nickel socket, with two snaps directly
        # on the ribbed waist. Each rim is rolled over the edge.
        snaps = self.piece('seven enamel snaps')
        radii = [(7.4,5.1),(7.9,6.7),(7.9,7.8),(7.3,8.65),
                 (6.6,8.7),(6.4,8.52),(4.8,9.2),(.06,9.65)]
        for y in SNAPS:
            z=self.height(y)
            def button(u,v):
                r,h=radii[round(v*(len(radii)-1))]
                x=3+r*cos(TAU*u)
                return x,z+r*sin(TAU*u),self.depth(3,z)+h
            snaps.patch(self.metal,button,16,len(radii)-1,True)

    def pocket_welts(self):
        panel = self.piece('corded leather welts')
        # Left (163,299)–(139,355), right (291,299)–(316,355).
        # The fold allowance wraps around the ends and meets the pocket bag.
        for side in (-1,1):
            def pocket(u,v,dr=0):
                top,low = (163,139) if side<0 else (291,316)
                x=(lerp(low,top,v)-CHEST_X)*1.90 + side*12.4*(u-.5)
                z=self.height(lerp(355,299,v))+5.35*(u-.5)
                return x,z,self.depth(x,z)+4.6+dr
            panel.patch(self.seam,pocket,3,24,flip=side<0)
            for u in (0,1):
                panel.patch(self.leather,lambda t,v:pocket(u,v,-4.5*t),1,24,
                            flip=(side>0)==(u==1))
            for a,b in ((0,.48),(.55,1)):
                panel.patch(self.leather,lambda u,v:pocket(lerp(a,b,u),v,.85+1.8*sin(pi*u)),
                            4,24,flip=side<0)
                seam_stitches(panel,self.stitch,
                    lambda v,r:pocket(a+.10+r*.02,v,2.2),23)
            for v in (0,1):
                panel.seam(self.stitch,lambda u:pocket(u,v,1.2),1.03,6)
                # Bar tacks penetrate both ends of the PU welt.
                for j in range(4):
                    panel.patch(self.leather if j%2 else self.stitch,
                             lambda u,k:pocket(u,abs(v-.005*(j+.84*k)),2.9+.33*sin(pi*u)),
                             4,1,flip=(side>0)==(v==1))

    def sleeve(self,side):
        panel = self.piece('leather sleeve '+('L' if side>0 else 'R'))
        # The flat cuff falls at y=452. Some length pools above each wrist.
        base = 790 if self.girl else 787
        wrist = base+56
        rows = [(base,37,49),(base+12,37,44),(wrist-4,39,42),(wrist,40,43),
                (wrist+4,44,46),(wrist+12,54,55),(wrist+19,57,57),(wrist+35,56,56),
                (928,55,57),(965,54,57),(1005,56,57),(1060,57,58),(1120,59,61),
                (1180,63,68),(1250,64,72),(1310,62,70),(1343,56,61),(1360,43,48),
                (1371,28,29),(1375,16,17),(1376,.3,.3)]
        def center(z):
            cx=236-(z-828)*.09 if z<1060 else 215-(z-1060)*.124
            cx-=max(0,z-1347)*.39
            return cx+8.6*exp(-((z-909)/121)**2)+5*exp(-((z-1252)/88)**2)

        def sleeve(t,z,dr=0):
            h=z-wrist
            w,d=section(rows,z)
            s,c=side*sin(t),cos(t)
            if not self.girl:
                w*=1-.074*exp(-((z-1300)/68)**2)
            if 0<h<332:
                # PU compresses into broad, oblique folds above the rib and
                # along the inside bend of the elbow, with softened highlights.
                k=side*.49
                pinch=0.
                if h<158:
                    a=h-11*s-6*sin(3*t+k)
                    pinch+=5.4*gathered((a-42)/11)
                    pinch+=2.9*gathered((h+15*s+7*cos(2*t)-76)/13)
                    pinch+=3.8*cos(8*t+k+.018*h)*exp(-((h-21)/24)**2)
                    pinch-=2.8*exp(-((h-26)/32)**2)*sin(11*t+.012*h)
                bend=z-1058
                pinch+=5.3*gathered((bend+25*s+11*sin(2*t+k)+19)/13)
                pinch+=4.7*gathered((bend-14*s-12*cos(3*t)+k*8-12)/11)
                pinch+=3*gathered((bend+21*s+7*cos(2*t+k)-52)/12)
                pinch+=1.6*sin(5*t+z*.011)
                dr+=pinch*min(1,h/20,(332-h)/40)
            bias=8*max(0,1-(z-base)/85)
            return side*center(z)+(w+dr)*sin(t),z,bias+(d+dr)*c

        levels = sorted({*[z for z,*_ in rows if z>=wrist],*range(wrist+8,1150,7)})
        panel.patch(self.leather,lambda u,v:sleeve(TAU*u,levels[round(v*(len(levels)-1))]),
                    32,len(levels)-1,True)
        cuff = self.piece('ribbed cuff '+('L' if side>0 else 'R'))
        self.trim(cuff,lambda u,v,r:sleeve(TAU*u,base+56*v,1.7+r),92)
        cuff.patch(self.rib,lambda u,v:sleeve(TAU*u,base,1-1.9*v),32,1,True,True)
        cuff.seam(self.seam,lambda u:sleeve(TAU*u,wrist-1,1.6),.81,40)
        # Double topstitching follows the outer sleeve seam to the wrist.
        # Keep its azimuth behind the class numbers on both sides.
        seams = self.piece('sleeve seams '+('L' if side>0 else 'R'))
        def outside(v,r=0):
            z=lerp(wrist+2,1354,v)
            return sleeve(side*(2.02+.26*v+r/60),z,1.05)
        seams.seam(self.stitch,lambda v:outside(v),.92,64)
        seam_stitches(seams,self.stitch,lambda v,r:outside(v,3+r*.33),83)
        self.armhole(seams,side,center,sleeve)
        # Flat photographs show the patches facing out. Worn sleeves rotate
        # towards the side. The letters keep the aspect of their cut pattern.
        def patch(x,z,r):
            return sleeve(side*1.12+x/69,self.height(204)+z,1.15+r)
        if side>0:
            for year in ('24','25'):
                numerals = self.piece('class numerals')
                numerals.name = 'Year'+year
                for i,digit in enumerate(year):
                    numeral(numerals,digit,73*i,patch)
        else:
            self.piece('embroidered arm crest').patch(
                CREST,lambda u,v:patch((u-.5)*70,(v-.5)*85.2,1.3),18,14)

    def armhole(self,seams,side,center,sleeve):
        # Follow the actual set-in seam by intersecting both pattern surfaces.
        # A second line of stitches is set 3 mm back from the folded edge.
        for back in (False,True):
            front = -1 if back else 1
            def meet(z):
                low,high = -pi*.48,min(.65, max(0,(self.dims(z)[0]-center(z))/64))
                for _ in range(12):
                    t=(low+high)*.5
                    x,_,d=sleeve(side*t if not back else side*(pi-t),z)
                    if abs(d)>abs(self.depth(x,z,back)):
                        high=t
                    else:
                        low=t
                return side*t if not back else side*(pi-t)
            rows=[(z,meet(z)) for z in range(1114,1375,5)]
            def stitch(v,r=0):
                z=lerp(rows[0][0],rows[-1][0],v)
                t=section(rows,z)[0]
                return sleeve(t+front*side*r/61,z,1.32)
            seams.seam(self.seam,stitch,1.20,len(rows)-1)
            seam_stitches(seams,self.stitch,lambda v,r:stitch(v,3.8+r*.39),53)
        # Shoulder seam joins the base of the collar to the sleeve head.
        def shoulder(v,r=0):
            x=lerp(90,161,v)
            z=1386-19*v
            return side*x,z+.4,r
        seams.seam(self.seam,shoulder,.93,14)
        seam_stitches(seams,self.seam,lambda v,r:shoulder(v,3.1+r*.38),15)

    def patches(self):
        h = self.piece('chenille H')
        def monogram(x,y,r):
            # The chest patch is centred at (279,201) on the front proof.
            x,z = (279-CHEST_X)*1.94+(x-64)*.59,self.height(201)+(74-y)*.59
            return x,z,self.depth(x,z)+r+1.8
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
            # Back-neck to waist, y=114–419. The baseline of the school
            # script at y=310 sits 16 mm above the bottom of the UV panel.
            x = (.5-u)*305
            z = self.hem+(1412-self.hem)*(419-310)/(419-114)-16+314*v
            return x,z,self.depth(x,z,True)-3.2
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
