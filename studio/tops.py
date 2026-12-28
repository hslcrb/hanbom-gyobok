"""Hanbom upper garments. The drafting table uses millimetres (x, height, relief).
A fitted torso block is shared across styles so trims follow the cloth at any size.
"""
import os
from math import acos, cos, sin, pi, sqrt, exp
import bpy
from mathutils import Vector

TAU = 2*pi
CREST = 'Badge.Hanbom'
FABRICS = {
    'Wool.Night': '20253B', 'Wool.Notch': '292E45', 'Wool.Facing': '171B2F',
    'Knit.Wine': '741F39', 'Knit.Ruby': '862D44', 'Knit.Slate': '4A5467',
    'Knit.Ash': '596479', 'Knit.Bone': 'D4BCA8', 'Knit.Dark': '2B2230',
    'Jersey.White': 'F5F4F3', 'Jersey.Navy': '21263A', 'Jersey.Gym': '1C1E2D',
    'Cotton.Poplin': 'EDEFF6', 'Cotton.Shade': 'CAD1E1',
    'Cotton.Check': '8D99AC', 'Cotton.Stripe': '4C5A74',
    'Silk.Berry': '99203E', 'Silk.Wine': '651A35', 'Silk.Ivory': 'FFF0E4',
    'Silk.Indigo': '213050', 'Silk.Silver': 'B5C4DA',
    'Nylon.Track': '22253B', 'Nylon.Grey': 'B3B7C0', 'Nylon.Piping': 'F4F4F6',
    'Metal.Brass': 'C69465', 'Metal.Edge': 'F4CE95', 'Metal.Silver': 'D2D7E3',
    'Resin.Pearl': 'FAFAFB', 'Resin.Horn': '40303C', 'Resin.Obsidian': '161424',
    'Stitch.Blue': '343A51', 'Stitch.Wine': '53182F', 'Stitch.Slate': '354054',
    'Stitch.Charcoal': '0F1425', 'Stitch.Pale': '979FAE', CREST: 'FFFFFF'
}


def material(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    color = [((int(FABRICS[name][i:i+2], 16)/255 + .055)/1.055)**2.4 for i in (0, 2, 4)] + [1.]
    shader.inputs['Base Color'].default_value = mat.diffuse_color = color
    typ = name.split('.')[0]
    shader.inputs['Roughness'].default_value = {
        'Metal': .32, 'Silk': .43, 'Nylon': .53, 'Resin': .33, 'Knit': .9
    }.get(typ, .79)
    if typ == 'Metal':
        shader.inputs['Metallic'].default_value = .72
    if typ in ('Knit', 'Wool', 'Silk'):
        shader.inputs['Sheen Weight'].default_value = .12
    if name == CREST:
        node = mat.node_tree.nodes.new('ShaderNodeTexImage')
        node.image = bpy.data.images.load(os.path.join(os.path.dirname(__file__), 'badge.png'), check_existing=True)
        node.image.pack()
        node.location = (-350, 220)
        mat.node_tree.links.new(node.outputs["Color"], shader.inputs["Base Color"])
        mat.node_tree.links.new(node.outputs["Alpha"], shader.inputs["Alpha"])
        mat.blend_method = 'CLIP'
    return mat


def lerp(a, b, t):
    return a + (b-a)*t


def section(rows, z):
    for a, b in zip(rows, rows[1:]):
        if z < b[0]:
            t = max(0, (z-a[0])/(b[0]-a[0]))
            return tuple(lerp(aa, bb, t) for aa, bb in zip(a[1:], b[1:]))
    return rows[-1][1:]


def space(p):
    x, z, d = p
    return (x*.001, -d*.001, z*.001)


# The solver needs panel topology before adjacent trims are joined into one mesh.
PATTERNS = {}


class Piece:
    """A separate Blender object per logical component, including trims."""
    def __init__(self, name):
        self.name = name
        self.panels = []
        self.mats, self.verts, self.faces, self.indices, self.uvs = [], [], [], [], []

    def patch(self, mat, fn, u, v, wrap=False, flip=False):
        base = len(self.verts)
        if mat not in self.mats:
            self.mats.append(mat)
        idx = self.mats.index(mat)
        width = u if wrap else u+1
        self.panels.append((base,v+1,width,wrap,mat))
        for j in range(v+1):
            for i in range(width):
                self.verts.append(space(fn(i/u, j/v)))
                if mat == CREST or mat.startswith('Badge.Back.'):
                    self.uvs.append((i/u, j/v))
        for j in range(v):
            for i in range(u):
                a, b = base+j*width+i, base+j*width+(i+1)%width
                self.faces.append((b,a,a+width,b+width) if flip else (a,b,b+width,a+width))
                self.indices.append(idx)

    def seam(self, mat, fn, size, n, sides=5):
        # parallel transport on a curved seam, in drafting axes
        path = [Vector(fn(i/n)) for i in range(n+1)]
        prev = Vector((0,0,1))
        basis = []
        for i in range(n+1):
            along = (path[min(i+1,n)]-path[max(0,i-1)]).normalized()
            x = along.cross(prev).normalized()
            if x.length < .5:
                x = along.cross(Vector((1,0,0))).normalized()
            prev = x.cross(along)
            basis.append((prev*size, x*size))

        def pt(u, v):
            i = round(n*v)
            a, b = basis[i]
            return path[i] + a*cos(TAU*u) + b*sin(TAU*u)
        self.patch(mat, pt, sides, n, True)

    def button(self, x, z, d, r, mat='Resin.Pearl', rim=None):
        # concave, bevelled and sewn through the centre
        steps = [(1.,-.2), (.98,.3), (.81,.42), (.68,.27), (.02,.27)]

        def pt(u, v):
            a, b = steps[round(v*4)]
            return x + a*r*sin(TAU*u), z + a*r*cos(TAU*u), d + b*r
        self.patch(mat, pt, 14 if r > 6 else 10, 4, True)
        if rim:
            self.seam(rim, lambda u:(x+r*.8*sin(TAU*u),z+r*.8*cos(TAU*u),d+r*.4), r*.07, 14, 4)
        self.patch('Resin.Horn' if mat == 'Resin.Pearl' else 'Knit.Bone',
                   lambda u,v:(x+r*(u-.5)*.53,z+r*(v-.5)*.14,d+r*.30), 1, 1)

    def finish(self):
        if not self.faces:
            return
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.verts, [], self.faces)
        for mat in self.mats:
            me.materials.append(material(mat))
        me.polygons.foreach_set('material_index', self.indices)
        me.polygons.foreach_set('use_smooth', [True]*len(self.faces))
        if self.uvs:
            uv = me.uv_layers.new()
            uv.data.foreach_set('uv', [a for f in self.faces for i in f for a in self.uvs[i]])
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        bpy.context.collection.objects.link(obj)
        PATTERNS[me.as_pointer()] = self.panels
        return obj


class Uniform:
    def __init__(self, girl, style):
        self.style, self.girl = style, girl
        self.polo = style.startswith('polo')
        self.sport = style in ('tee', 'track')
        self.short = self.polo or style == 'tee'
        self.knit = 'Knit.Wine' if girl else 'Knit.Slate'
        self.rib = 'Knit.Ruby' if girl else 'Knit.Ash'
        self.edge = 'Stitch.Wine' if girl else 'Stitch.Slate'
        self.fabric = {
            'blazer':'Wool.Night', 'cardigan':self.knit, 'vest':self.knit,
            'poloWhite':'Jersey.White', 'poloNavy':'Jersey.Navy',
            'tee':'Jersey.Gym', 'track':'Nylon.Track', 'grey':'Nylon.Grey'
        }[style]
        self.seam = {
            'blazer':'Wool.Facing', 'cardigan':self.edge, 'vest':self.edge,
            'poloWhite':'Cotton.Shade', 'grey':'Stitch.Pale'
        }.get(style, 'Stitch.Charcoal')
        self.hem = {'blazer':931 if girl else 900,'vest':973,'cardigan':950,
                    'poloWhite':957,'poloNavy':957,'tee':923,'track':930,'grey':933}[style]
        self.ease = 1 if self.sport or style == 'grey' else .6 if self.polo else .3
        self.parts = []
        e = self.ease
        g = 0 if girl else 11
        # height, half-width, front & back depths
        self.block = [
            (900,185+g*.25,133,130), (944,182+g*.4,130,128), (975,175+g*.55,127,126),
            (1015,164+g,119,119), (1045,154+g+e*13,114+e*6,111+e*7),
            (1095,151+g+e*14,109+e*10,103+e*8), (1140,157+g+e*11,112+e*9,105+e*6),
            (1200,172+g+e*6,122,108), (1235,177+g+e*4,123,110),
            (1270,181+g,118,110), (1300,182+g,107,106), (1330,183+g*.75,95,98),
            (1354,179+g*.5,84,88), (1368,158+g*.4,77,81), (1380,110,67,69),
            (1394,60,54,57), (1402,48,49,50)
        ]

    def piece(self, part):
        self.parts.append(Piece(self.style+' · '+part))
        return self.parts[-1]

    def dims(self,z):
        w,f,b = section(self.block,z)
        if self.style not in ('blazer', 'vest'):
            # gentle blousing where the tucked or elasticated hem meets the waist
            fold = exp(-((z-self.hem-54)/21)**2) * self.ease
            w += 7*fold
            f += 6*fold
            b += 5*fold
        return w,f,b

    def depth(self,x,z,back=False):
        w,f,b = self.dims(z)
        r = x/w
        cap = max(0,1-abs(r)**2.36)**.5
        # waist compression folds and vertical drag lines on the floating panels
        drag = (sin(23*r+.025*z)+.6*cos(38*r-.021*z))*(1+1.3*self.ease)
        drag *= exp(-((z-1110)/185)**2)
        crease = sin(.17*z+9*r+2*cos(5*r))*exp(-((z-1060)/64)**2)
        delta = 4.3*self.ease*crease*(.25+.75*abs(r)) + drag
        return (-b-delta if back else f+delta)*cap

    def torso(self):
        body = self.piece('body panels')
        zs = sorted({self.hem,self.hem+3,self.hem+10,self.hem+25,self.hem+36,
                     *range(self.hem+45,1160,12),
                     *[row[0] for row in self.block if row[0]>self.hem]})
        def point(t,z):
            w,_,_ = self.dims(z)
            x = sin(t)*w
            return x,z,self.depth(x,z,cos(t)<0)
        body.patch(self.fabric, lambda u,v:point(TAU*u,zs[round(v*(len(zs)-1))]), 48,len(zs)-1,True)
        if self.style not in ('school','council'):
            body.seam(self.seam, lambda v:point(pi,lerp(self.hem,1398,v)),.74,22)
        band = self.style in ('vest','cardigan','track','grey')
        hem = 33 if band else 7
        def welt(u,v):
            x,z,d = point(TAU*u, self.hem+v*hem)
            return x*1.01,z,d*1.018
        body.patch(self.rib if self.style in ('vest','cardigan') else self.fabric, welt,48,4,True)
        body.seam(self.seam,lambda u:welt(u,1),1,48)
        body.patch(self.fabric, lambda u,v:tuple(lerp(a,b,v) for a,b in
                   zip(welt(u,0), (sin(TAU*u)*148,self.hem,cos(TAU*u)*108))),48,1,True,True)
        if self.style == 'vest':
            for edge,mat in [(6,'Knit.Dark'),(11,'Knit.Bone')]:
                body.patch(mat,lambda u,v:(lambda x,z,d:(x*1.006,z,d*1.008))(*welt(u,(edge+v*3)/hem)),48,1,True)
        if self.style == 'blazer':
            for side in (-1,1):
                for back in (True,False):
                    def dart(v):
                        z = lerp(self.hem+2,1285,v)
                        x = side*(.59 if back else .50)*self.dims(z)[0]
                        return x,z,self.depth(x,z,back)
                    body.seam(self.seam,dart,.93,26)

    def sleeve(self,side):
        s = self.style
        cloth = 'Cotton.Poplin' if s=='vest' else self.fabric
        panel = self.piece('sleeve '+('L' if side==1 else 'R'))
        cuff = 15 if self.polo else 12 if s=='tee' else 41 if s!='blazer' else 7
        end = 1155 if self.short else 835 if s=='blazer' else 827
        def center(z):
            return (236-(z-828)*.09) if z<1060 else (215-(z-1060)*.124)
        loose = s in ('track','grey','vest','cardigan')
        a = 42 if not loose else 36
        rows = [(827,a,a),(866,a,a),(873,45,47),(889,49,48),(932,48,48),
                (990,47,47),(1055,49,49),(1105,50,51),(1155,54,56),(1210,56,59),
                (1280,57,65),(1315,55,64),(1347,49,57),(1360,40,46),
                (1368,28,33),(1371,13,15),(1372,.25,.25)]
        def pt(t,z,lift=0):
            rx,ry = section(rows,z)
            if self.short:
                rx+=max(0,(1260-z)/12)
                ry+=max(0,(1260-z)/12)
            elif not loose and z<970:
                rx,ry = 42+max(0,z-864)*.05,43+max(0,z-864)*.05
            folds = max(0,min(1,(z-end-cuff)/10,(1300-z)/35))
            ripple = .9*cos(7*t+z*.012) + .6*sin(5*t-z*.018)
            ripple += 4.1*cos(z*.168+sin(t*2+side)*2.4)*exp(-((z-1060)/69)**2)
            if loose:
                ripple += 3*cos(z*.20+sin(2*t)*2)*exp(-((z-905)/39)**2)
            dr = lift + ripple*folds
            cx = center(z) - max(0,z-1347)*.36
            return (side*cx+(rx+dr)*sin(t), z, (ry+dr)*cos(t))
        zs = sorted({end,end+cuff,*[z for z,x,y in rows if z>end],*range(end+cuff+5,1260,13)})
        panel.patch(cloth, lambda u,v: pt(TAU*u,zs[round(v*(len(zs)-1))]),22,len(zs)-1,True)
        panel.patch(self.rib if s=='cardigan' else cloth,lambda u,v:pt(TAU*u,end+cuff*v,1.4),22,2,True)
        panel.seam(self.seam if s!='vest' else 'Cotton.Shade',lambda u:pt(TAU*u,end+cuff,1.5),.85,22)
        panel.patch(cloth, lambda u,v:pt(TAU*u,end,1.4-14*v),22,1,True,True)
        if s == 'blazer':
            panel.patch('Cotton.Poplin',lambda u,v:pt(TAU*u,end-8+v*12,-5),22,1,True)
            for i in range(3):
                panel.button(*pt(side*.33,853+i*17,1.0),5.9,'Metal.Brass')
        if s == 'vest':
            panel.button(*pt(side*.25,847,1.9),5)
            def arm(t,k):
                # raised knitted armscye around shirt sleeve
                z = 1282+91*cos(t)
                x = (164+11*cos(t)+k)*side
                d = max(abs(self.depth(x,z,sin(t)<0)), 68*abs(sin(t)))
                # Roll the welt under the arm, where the sleeve meets the side body.
                if cos(t)<-.6:
                    x += 48*side*(-cos(t)-.6)
                    z -= 40*(-cos(t)-.6)
                    d *= min(1,abs(sin(t))*1.8)
                    d = max(d,abs(self.depth(x,z,sin(t)<0)),64*min(1,abs(sin(t))*1.9))
                return x,z,(d+2)*(1 if sin(t)>0 else -1)
            panel.patch(self.rib, lambda u,v:arm(TAU*u,-12*v),40,2,True,side>0)
            for dist,mat in [(-9,'Knit.Bone'),(-4,'Knit.Dark')]:
                panel.seam(mat,lambda u:arm(TAU*u,dist),1.7,40)
        if self.polo:
            self.check(panel,lambda u,v,r:pt(TAU*u,end+cuff*v,2+r),22,42,1)
        if self.sport:
            for i in (-1,0,1):
                def stripe(u,z):
                    # fitted tapes continue over the rounded cap to the neckline
                    dy = i*15+10*(u-.5)
                    def cap(h):
                        _,ry = section(rows,h)
                        return pt(side*acos(dy/ry),h,2.5)
                    if z <= 1368:
                        return cap(z)
                    x0,_,_ = cap(1368)
                    t = (z-1368)/16
                    x = lerp(abs(x0), 52, t)
                    h = 1375 + max(0,165-x)*.24 - 2*(dy/21)**2
                    h -= 5*exp(-30*t)
                    return side*x,h,dy
                path = sorted({z for z in zs if z<=1368}|{1363,1366}|set(range(1369,1385)))
                panel.patch('Nylon.Piping',lambda u,v:stripe(u,path[round(v*(len(path)-1))]),
                            2,len(path)-1,flip=side<0)

    @staticmethod
    def check(piece,pt,n,cols,rows):
        piece.patch('Cotton.Poplin',lambda u,v:pt(u,v,0),n,rows,wrap=n>20)
        for i in range(cols):
            piece.patch('Cotton.Check',lambda u,v:pt((i+.46*u)/cols,v,.5),1,rows)
        for j in range(rows):
            piece.patch('Cotton.Stripe',lambda u,v:pt(u,(j+.32+.20*v)/rows,1),n,1,wrap=n>20)

    def inset(self,piece,mat,rows,level,side=1,bulge=1,n=6,m=14):
        """Overlay a shaped pattern piece; rows are triples of z, inside and outside."""
        heights = sorted({z for z,*_ in rows}|{lerp(rows[0][0],rows[-1][0],j/m) for j in range(m+1)})
        def pt(u,v,off=0):
            z = lerp(rows[0][0],rows[-1][0],v)
            inner,outer = section(rows,z)
            x = side*lerp(inner,outer,u)
            return (x,z,self.depth(x,z)+level+sin(pi*u)*bulge+off)
        piece.patch(mat,lambda u,v:pt(u,(heights[round(v*(len(heights)-1))]-rows[0][0])/(rows[-1][0]-rows[0][0])),
                    n,len(heights)-1,flip=side<0)
        return pt

    def formal(self):
        s = self.style
        blazer = s=='blazer'
        shirt = self.piece('dress shirt')
        knit = self.piece('V neck')
        jacket = self.piece('lapels')
        if s in ('blazer','cardigan'):
            col = 'Wool.Notch' if blazer else self.rib
            edge = 'Wool.Facing' if blazer else self.edge
            high = 1140 if blazer else 1160
            pt = self.inset(jacket,col,[(self.hem,-17,13),(high,-15,14)],3,1,2,m=24)
            for j in (0,1):
                jacket.seam(edge, lambda v:pt(j,v),1.1,24)
            for z in ([1141,1030] if blazer else [1153,1096,1039,982]):
                jacket.button(0,z,self.depth(0,z)+5,10.4 if blazer else 9.6,
                              'Metal.Brass' if blazer else 'Resin.Horn','Metal.Edge' if blazer else self.edge)
        if s=='grey':
            self.inset(knit,self.knit,[(self.hem,-64,64),(1030,-74,74),
                                       (1205,-92,92),(1348,-104,104),(1392,-60,60)],3,n=14,m=35)
            self.inset(knit,self.rib,[(self.hem,-64,64),(self.hem+40,-68,68)],5,m=6)
        if blazer:
            self.inset(knit,self.knit,[(1149,-2,2),(1240,-34,34),(1340,-71,71),(1392,-61,61)],3)
        apex = 1208 if s in ('blazer','grey') else 1178 if s=='vest' else 1168
        self.inset(shirt,'Cotton.Poplin',[(apex,-4,4),(1350,-62,62),(1399,-43,43)],6,n=10)
        for side in (-1,1):
            binding = self.inset(knit,self.rib,[(apex-17,0,5),(apex+5,0,16),(1350,58,75),
                                                    (1392,48,63)],7,side)
            if s!='cardigan':
                for t,mat in [(.15,'Knit.Dark'),(.36,'Knit.Bone'),(.60,'Knit.Dark')]:
                    knit.seam(mat,lambda v:binding(t,v,.75),1.6,18)
            if blazer:
                lapel = self.inset(jacket,'Wool.Notch',
                    [(1146,2,4),(1165,4,16),(1220,23,48),(1297,50,93),
                     (1334,59,108),(1340,61,84),(1370,60,73)],10,side,4)
                jacket.seam('Wool.Facing',lambda v:lapel(.015,v),1.3,22)
                jacket.seam('Wool.Facing',lambda v:lapel(.97,v),1.1,22)
                jacket.seam('Stitch.Blue',lambda v:lapel(.91,v,.4),.68,22)
                self.inset(jacket,'Wool.Notch',
                           [(1338,90,107),(1348,61,104),(1370,57,90),(1395,41,56)],13,side,3)
            if s=='grey':
                edge = self.inset(jacket,'Stitch.Pale',
                      [(self.hem,62,91),(1030,72,94),(1205,90,105),(1348,101,113),
                       (1360,70,100),(1396,55,61)],8,side,1.4,m=34)
                jacket.seam('Resin.Obsidian',lambda v:edge(.01,v,1),3.4,46)
                jacket.seam('Metal.Silver',lambda v:edge(.03,v,3.5),1.3,48)

        self.necktie(apex, blazer and self.girl)
        self.collar(shirt,False)

    def necktie(self,apex,bow):
        silk = self.piece('ribbon' if bow else 'necktie')
        def ribbon(fn,offset,width,steps):
            silk.patch('Silk.Berry',lambda u,v:fn(u,v,0),6,steps)
            for pos in range(offset,round(width+45),49 if not bow else 30):
                for shift,b,mat in [(-2,3,'Silk.Ivory'),(1,9,'Silk.Indigo'),(10,1.8,'Silk.Silver')]:
                    # Only span the interval of the diagonal that hits the cloth.
                    lo = max(.0,(pos+shift-width+.12)/31)
                    hi = min(1.,(pos+shift+b-.12)/31)
                    if hi <= lo:
                        continue
                    def stripe(u,v):
                        u = lerp(lo,hi,u)
                        f = (pos+shift+b*v-31*u)/width
                        return fn(u,max(0,min(f,1)),1)
                    silk.patch(mat,stripe,8,1)
        if bow:
            for side in (-1,1):
                def wing(u,v,off):
                    t = u if side>0 else 1-u
                    x = side*(7+47*t+sin(pi*v)*2)
                    z = 1338+7*t+(v-.5)*(21+30*t)
                    d = self.depth(x,z)+27+14*sin(pi*t)-5*cos(3*pi*v)*(1-t)+off
                    return x,z,d
                ribbon(wing,10,42,9)
                def tail(u,v,off):
                    x = side*(39-25*v)+(u-.5)*30
                    z = 1290+v*49+side*13*(u-.5)*(1-v)
                    return x,z,self.depth(x,z)+22+3*sin(u*pi)+off
                ribbon(tail,3,49,6)
        else:
            low = apex+8
            def tie(u,v,off):
                z = lerp(low,1352,v)
                x = (u-.5)*min(lerp(51,24,v),3+.66*(z-low))
                return x,z,self.depth(x,z)+lerp(4,11,min(1,v*8))+4*sin(pi*u)+off
            ribbon(tie,13,1352-low,24)
        level = 39 if bow else 22
        knot = self.inset(silk,'Silk.Wine',
                          [(1325,-9,9),(1334,-12,12),(1350,-16,16),(1358,-10,10)],level,1,5,m=6)
        silk.patch('Silk.Silver',lambda u,v:knot(u,.21+.42*u+.065*v,1),6,1)
        silk.patch('Silk.Indigo',lambda u,v:knot(u,.27+.42*u+.22*v,1),6,2)

    def collar(self,shirt,polo):
        cloth = self.fabric if polo else 'Cotton.Poplin'
        # Standing band behind the neck with a pair of turned triangular points.
        def stand(u,v,off):
            t = lerp(.15,TAU-.15,u)
            x = (63-9*v+off)*sin(t)
            d = (62-9*v+off)*cos(t)
            z = 1370+39*v-12*cos(t)
            if d>0:
                d = max(d,self.depth(x,z)+8+off)
            return x,z,d
        shirt.patch(cloth,lambda u,v:stand(u,v,0),32,5)
        shirt.seam('Cotton.Shade' if not polo else self.seam,lambda u:stand(u,1,.5),1.1,36)
        for side in (-1,1):
            rows = [(1317 if polo else 1327,40,41),(1332 if polo else 1338,26,54),
                    (1354,6,67),(1371,15,63),(1395,35,52),(1403,43,46)]
            point = self.inset(shirt,cloth,rows,18,side,4,m=12)
            stitch = self.seam if polo else 'Cotton.Shade'
            for t in (0,1):
                shirt.seam(stitch,lambda v:point(t,v,.5),1.12,18)
            if polo:
                self.check(shirt,lambda u,v,r:point(u*.27,v,r+1),3,2,10)

    def summer(self):
        s = self.style
        p = self.piece('collar')
        if self.polo:
            self.inset(p,'Cotton.Stripe',[(1287,-14,14),(1362,-21,21),(1395,-40,40)],5)
            for side in (-1,1):
                strip = self.inset(p,self.fabric,[(1246,0,14),(1290,0,13),(1364,16,31)],7,side)
                self.check(p,lambda u,v,r:strip(u*.34,.36+.64*v,1+r),2,1,8)
                p.seam(self.seam,lambda v:strip(1,v),.9,14)
            for z in (1260,1291):
                p.button(0,z,self.depth(0,z)+11,5,'Resin.Pearl' if s=='poloWhite' else 'Resin.Obsidian')
            self.collar(p,True)
        else:
            high = s=='track'
            def neck(u,v):
                t = u*TAU
                r = lerp(74,56,v)
                z = lerp(1380,1425 if high else 1404,v) - cos(t)*lerp(20,6,v)
                d = lerp(80+7*cos(t),56,v)*cos(t)
                return sin(t)*r,z,d
            p.patch(self.fabric if high else self.seam,neck,40,8,True)
            p.seam(self.seam,lambda u:neck(u,.97),1.3,40)
            def facing(u,v):
                x,z,d = neck(u,1)
                return x*(1-.22*v),z-16*v,d*(1-.22*v)
            p.patch(self.seam,facing,40,2,True)
            if high:
                def zipline(u,v,off=0):
                    z = lerp(self.hem,1417,v)
                    d = self.depth(0,z)+6 if z<1358 else lerp(91,60,(z-1358)/59)
                    return 12*u-6,z,d+off
                p.patch('Stitch.Charcoal',zipline,2,42)
                for t in (.35,.65):
                    p.seam('Stitch.Pale',lambda v:zipline(t,v,1),1,48)
                p.patch('Metal.Silver',lambda u,v:(8*u-4,1377+30*v,87-15*v),2,2)
                p.button(0,1409,71,6,'Metal.Silver')

    def pockets(self):
        s = self.style
        if s not in ('cardigan','blazer','grey','track'):
            return
        panel = self.piece('pockets')
        for side in (-1,1):
            if s in ('blazer','cardigan'):
                z = self.hem+91
                welt = self.inset(panel,self.seam,[(z-7,62,150),(z+7,62,150)],4,side,1,n=10,m=2)
                if s=='blazer':
                    welt = self.inset(panel,self.fabric,[(z-27,69,143),(z-21,62,150),(z+9,62,150)],
                                      7,side,1,n=10,m=4)
                    panel.seam('Stitch.Blue',lambda u:welt(u,.09,1),.92,12)
                else:
                    welt = self.inset(panel,self.rib,[(z-10,62,150),(z+4,62,150)],7,side,2,n=10,m=2)
                    self.inset(panel,self.knit,[(z-73,68,146),(z-11,62,150)],3,side,2,m=6)
                panel.seam(self.seam,lambda u:welt(u,1),1,12)
            else:
                welt = self.inset(panel,self.fabric,[(998,107,126),(1090,131,148)],4,side,1,n=2)
                panel.seam(self.seam,lambda v:welt(.32,v,1),2,14)
                panel.seam('Metal.Silver',lambda v:welt(.53,v,1),1,14)

    def badge(self):
        if self.sport:
            return
        x0 = 127 if self.style=='grey' else 115 if self.style=='blazer' else 97
        z0 = 1246
        if self.style == 'blazer':
            self.inset(self.piece('breast welt'),self.fabric,[(1206,76,151),(1220,76,151)],3,n=9,m=2)
        if self.style not in ('poloWhite','grey'):
            self.inset(self.piece('shield backing'),'Stitch.Blue',
                       [(z0-26,x0-1,x0+1),(z0-19,x0-14,x0+14),(z0-7,x0-20,x0+20),
                        (z0+20,x0-20,x0+20),(z0+25,x0-1,x0+1)],5,n=6,m=7)
        def cloth(u,v):
            x,z = x0+(u-.5)*42, z0+(v-.5)*51.2
            return x,z,self.depth(x,z)+8
        self.piece('embroidered crest').patch(CREST,cloth,8,8)


def top(girl, style):
    outfit = Uniform(girl,style)
    outfit.torso()
    for side in (-1,1):
        outfit.sleeve(side)
    if outfit.short or style=='track':
        outfit.summer()
    else:
        outfit.formal()
    outfit.pockets()
    outfit.badge()
    return [piece.finish() for piece in outfit.parts if piece.faces]
