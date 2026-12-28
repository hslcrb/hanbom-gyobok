"""Parametric heads for the Hanbom uniforms.

Model in mm, with origin at eye level. -Y is forward. Each surface is
painted in sRGB at its vertices, for the same gradients in Blender and glTF.
"""
from functools import lru_cache
from math import atan2, cos, exp, pi, sin, sqrt
from random import Random

import bpy
from mathutils import Vector


@lru_cache(512)
def rgb(color):
    return tuple(bytes.fromhex(color.lstrip('#')))


def mix(a, b, t):
    t = max(0., min(1., t))
    return tuple(i + t * (j - i) for i, j in zip(a, b))


def tone(c, t):
    return tuple(min(255, max(0, k * t)) for k in c)


def gauss(t):
    return exp(-t*t)


def spline(points, t):
    """Endpoint-interpolating cubic through an array of controls."""
    n = len(points)-1
    k = max(0, min(n-1, int(n*t)))
    u = n*t-k
    a, b, c, d = points[max(k-1, 0)], points[k], points[k+1], points[min(k+2, n)]
    return tuple(q + u*.5*(r-p + u*(2*p-5*q+4*r-s + u*(3*q-p-3*r+s)))
                 for p, q, r, s in zip(a, b, c, d))


class Mesh:
    def __init__(self, name, material):
        self.name = name
        self.material = material
        self.points, self.faces, self.colors = [], [], []

    def grid(self, nu, nv, sample, flip=False, wrap=False):
        size = nu if wrap else nu+1
        offset = len(self.points)
        for j in range(nv+1):
            for i in range(size):
                (x, y, z), c = sample(i/nu, j/nv)
                self.points.append((x*.001, y*.001, (1550+z)*.001))
                self.colors.append(c)
                if j and i < nu:
                    a = offset + (j-1)*size+i
                    b = offset + (j-1)*size+(i+1)%size
                    f = (a, b, b+size, a+size)
                    self.faces.append(f[::-1] if flip else f)

    def oval(self, center, radii, color, nu=16, nv=10):
        def sample(u, v):
            phi, theta = (v-.5)*pi*.999, 2*pi*u
            dx, dy, dz = sin(theta)*cos(phi), -cos(theta)*cos(phi), sin(phi)
            return tuple(a+b*c for a,b,c in zip(center, radii, (dx,dy,dz))), color
        self.grid(nu, nv, sample, wrap=True)

    def finish(self):
        data = bpy.data.meshes.new(self.name)
        data.from_pydata(self.points, [], self.faces)
        data.polygons.foreach_set("use_smooth", [True]*len(self.faces))
        data.materials.append(self.material)
        data.update()
        colors = data.color_attributes.new(name="COLOR_0", type="BYTE_COLOR", domain="POINT")
        colors.data.foreach_set("color_srgb", [p/255 for c in self.colors for p in (*c,255)])
        obj = bpy.data.objects.new(self.name, data)
        bpy.context.collection.objects.link(obj)
        return obj


def painted(name, roughness, specular=.25, glow=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    shader = nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Specular IOR Level'].default_value = specular
    pigment = nodes.new('ShaderNodeVertexColor')
    pigment.layer_name = "COLOR_0"
    pigment.location = (-500, 200)
    m.node_tree.links.new(pigment.outputs['Color'], shader.inputs['Base Color'])
    if glow:
        shader.inputs['Emission Color'].default_value = (1, .99, .98, 1)
        shader.inputs['Emission Strength'].default_value = glow
    return m


# Height, temple radius, front and back perimeter, and front flattening.
PROFILE = [
    (-100, .1, -58, -57.8, .98),
    (-97, 13, -68, -43, .88),
    (-92, 23, -73, -27, .81),
    (-84, 33, -75, -11, .79),
    (-73, 46, -76,  15, .77),
    (-61, 55, -78,  40, .77),
    (-45, 64, -80,  66, .71),
    (-31, 70, -83,  85, .71),
    (-18, 74, -84,  94, .68),
    ( -7, 75, -83,  99, .65),
    (  4, 75, -84, 102, .66),
    ( 17, 76, -87, 104, .68),
    ( 32, 77, -88, 103, .71),
    ( 48, 78, -87, 100, .78),
    ( 67, 75, -81,  94, .86),
    ( 86, 68, -67,  80, .92),
    (102, 53, -48,  63, .98),
    (112, 36, -31,  45, 1.0),
    (118, 19, -14,  25, 1.0),
    (120, .1,   5, 5.2, 1.0),
]


class Portrait:
    def __init__(self, girl):
        self.girl = girl
        self.skin = rgb('ffdbc5' if girl else 'efbe9f')
        self.dermis = painted('Complexion', .60, .18)
        self.brow = rgb('3b2830' if girl else '2d2024')
        self.ink = rgb('241522' if girl else '23161b')
        self.face = Mesh('Face', self.dermis)
        self.lines = Mesh('Brows and lashes', painted('Eyeliner', .65, .13))
        self.eyes = Mesh('Eyes', painted('Cornea', .42, .22))
        self.stars = Mesh('Catchlights', painted('Eye highlights', .39, .18, .62))
        self.lips = Mesh('Lips', painted('Lips', .48, .24))

    @lru_cache(512)
    def profile(self, z):
        i = next((j for j in range(len(PROFILE)-1) if PROFILE[j+1][0] >= z), len(PROFILE)-2)
        u = (z-PROFILE[i][0])/(PROFILE[i+1][0]-PROFILE[i][0])
        r, f, b, q = mix(PROFILE[i], PROFILE[i+1], u)[1:]
        if not self.girl:
            r *= 1.024+.085*gauss((z+75)/22)
            f -= 2.7*gauss((z+82)/33)
        return r, f, b, q

    def contour(self, x, z):
        a = abs(x)
        # Eye sockets, brow ridges, zygoma and cheek pads
        y = 4.6*gauss((a-32)/20)*gauss((z-2)/13)
        y -= (1.1 if self.girl else 2.8)*gauss((a-33)/21)*gauss((z-16)/8)
        y -= 3*gauss((a-40)/20)*gauss((z+23)/19)
        # Nose bridge, tip, nasal wings and the philtrum
        nose = 10*gauss(x/9)*gauss((z+16)/25)
        nose += 10*gauss(x/8)*gauss((z+31)/7)
        nose += 4*gauss((a-8)/4.5)*gauss((z+35)/4)
        y -= nose*(.86 if self.girl else 1.07)
        y += .7*gauss(x/2.8)*gauss((z+44)/6)
        y -= 4*gauss(x/19)*gauss((z+55)/12)
        y += .9*gauss(x/13)*gauss((z+69)/5)
        return y

    def y(self, x, z):
        r, f, b, q = self.profile(z)
        return (b+f)*.5 - (b-f)*.5*max(0, 1-(x/r)**2)**(.5*q)+self.contour(x,z)

    def paint(self, x, z):
        a = abs(x)
        c = mix(self.skin, rgb('ff9b95' if self.girl else 'e78d7a'),
                (.5 if self.girl else .28)*gauss((z+21)/13)*gauss((a-44)/24))
        c = mix(c, rgb('e78874'), .43*gauss(x/11)*gauss((z+34)/7))
        c = mix(c, rgb('b86558'), .40*gauss(x/11)*gauss((z+38)/3))
        c = mix(c, rgb('f2897b'), .36*gauss(x/22)*gauss((z+56)/7))
        c = mix(c, rgb('bf7465'), .48*gauss((a-34)/25)*gauss((z-5)/10))
        c = mix(c, rgb('db8f77'), .30*gauss((a-36)/22)*gauss((z+8)/6))
        return mix(c, rgb('ac614f'), .25*gauss((z-68)/32)+.16*gauss((z+98)/7))

    def sculpt(self):
        # Concentrate vertices around eyes / lips. Extend the mandible at the back.
        levels = [p[0] for p in PROFILE[:5]] + list(range(-72,25, 2)) + [32, 48, 67,86,102,112,118,120]
        def base(u, v):
            z = levels[round(v*(len(levels)-1))]
            r, f, b, q = self.profile(z)
            t = 2*pi*(u-.5)
            # Denser angular sampling on the facial plane.
            t -= .55*sin(t)
            x, d = r*sin(t), cos(t)
            if d >= 0:
                y = self.y(x, z)
                color = self.paint(x,z)
            else:
                y = (f+b)*.5 - (b-f)*.5*d
                color = self.skin
            return (x,y,z), color
        self.face.grid(96, len(levels)-1, base, wrap=True)

    def stroke(self, mesh, sample, color, n=26, flip=False):
        """Paint curved strips with a normally interpolated width."""
        def strip(t, v):
            x, z, size, depth = sample(t)
            z += size*(v-.5)
            return (x,self.y(x,z)-depth,z),color
        mesh.grid(n, 2, strip, flip=flip)

    def eye(self, side):
        female = self.girl
        width, above, below = (18.3, 9.2, 7.2) if female else (17.9, 7.5, 5.6)
        center = 32.5 if female else 33.
        def lids(k):
            dome = max(0, 1-k*k)**.69
            tilt = k*(1.95 if female else 1.45)
            return tilt-below*dome, tilt+above*dome*(1+k*.13)

        def surface(k, z, offset=0):
            x = side*(center+width*k)
            low, high = lids(k)
            y = self.y(x, z)-.46-.037*(high-z)*(z-low)-offset
            return x, y, z

        def white(u, v):
            k = (2*u-1)*.999
            low, high = lids(k)
            base = mix(rgb('ffefe9'), rgb('fffaf4'), 1-k*k)
            c = mix(base, rgb('937787'), .62*v**4+.22*k*k)
            return surface(k,low+(high-low)*v),c
        self.eyes.grid(28, 10, white, flip=side<0)

        # Irises with umber limbal ring, deep cast shadow and amber caustic.
        radius = 8.95 if female else 7.92
        iris_x, iris_z = -1.3, 1.42
        def iris(u, v):
            x = (2*u-1)*radius*.999
            k = (x+iris_x)/width
            h = sqrt(max(0, radius**2-x*x))
            lo, hi = lids(k)
            lo, hi = max(lo,iris_z-h), min(hi,iris_z+h)
            z = lo+(hi-lo)*v
            y = (z-iris_z)/radius
            r = sqrt((x/radius)**2+y*y)
            pupil = rgb('211324' if female else '18121a')
            c = mix(rgb('553039'), rgb('cd7847' if female else 'a1653e'), -y+.17)
            c = mix(c, pupil, (r-.80)*7.4)
            c = mix(c, pupil, (.54-r)*14)
            c = mix(c, rgb('2b1824'), .84*max(0, y))
            c = tone(c, 1+.13*sin(19*atan2(x, y*radius))*gauss((r-.7)/.16))
            return surface(k, z, .19),c
        self.eyes.grid(28, 26, iris, flip=side<0)
        for x, z, r in [(-3.35*side, 3.7, 1.8), (4.7*side, -2.6, .86)]:
            point = surface((iris_x+x)/width,z,.52)
            self.stars.oval(point,(r,.43,r),rgb('fff9f0'),10,6)
        def upper(u):
            k = 2*u-1
            z = lids(k)[1]
            w = max(.08, (1.65 if female else 1.25)+1.04*k)
            return side*(center+width*k), z+.16, w, .91
        self.stroke(self.lines,upper,self.ink,flip=side<0)
        def lower(u):
            k = -1+2*u
            return side*(center+width*k),lids(k)[0]-.13, .22+.7*u*u, .69
        self.stroke(self.lines,lower,rgb('9e5647'),flip=side<0)
        def flick(u):
            k = .72+.28*u
            return side*(center+width*k+4*u*u),lids(k)[1]+3.6*u*u, (3.35 if female else 2.2)*(1-u**3)+.09,1.02
        self.stroke(self.lines,flick,self.ink,12,flip=side<0)
        def fold(u):
            k = 1.61*u-.75
            return side*(center+width*k),lids(k)[1]+3.2+.74*u, .08+.69*sin(pi*u),.54
        self.stroke(self.face,fold,rgb('bc7867'),flip=side<0)
        def eyebrow(u):
            peak = sin(u*pi*.82)
            z = 20+6*peak-6*u*u if female else 16+7*peak-4*u*u
            return side*(13+41*u),z, .18+(3.2 if female else 4.65)*(1-u**3)+1.75*sin(pi*u)**.5, .86
        self.stroke(self.lines, eyebrow, self.brow, flip=side<0)

    def mouth(self):
        w = 19.4 if self.girl else 20.
        shadow, lip = (rgb('8c4140'), rgb('e77c79')) if self.girl else (rgb('804231'), rgb('ca7663'))
        def seam(k):
            return -56 + 2.75*k*k-.53*gauss(k/.28)+.42*gauss((abs(k)-.25)/.19)
        def patch(u, v):
            k = u*2-1
            h = (1-k*k)**.95
            x = k*w
            z = seam(k)+h*(4.82*(v-.5)*2+.58*gauss((abs(k)-.3)/.1))
            c = mix(lip, self.paint(x,z), (abs(v-.5)*2)**2)
            c = mix(c, shadow, .82*gauss((v-.5)/.14))
            c = mix(c,rgb('ffd3bf'), .65*gauss(k/.36)*gauss((v-.23)/.12))
            depth = .57+(.89 if self.girl else .59)*sin(2*pi*v)**2*h
            return (x, self.y(x,z)-depth, z), c
        self.lips.grid(28,10,patch)
        def smile(u):
            k = u*2-1
            return k*w,seam(k),.31+.58*gauss(k/.63)+.4*abs(k),.94
        self.stroke(self.lips,smile,shadow)
        for s in (-1,1):
            def nostril(u):
                return s*(4+5*u),-37+.9*sin(pi*u),.14+1.06*sin(pi*u),.62
            self.stroke(self.face,nostril, rgb('a25f4e'),8,flip=s<0)

    def ears(self, s):
        x = s*(75 if self.girl else 77)
        self.face.oval((x,-3,-15), (11,10,20), self.skin)
        self.face.oval((x+s*3,-3,0), (10,9,13), self.skin)
        self.face.oval((x+s*3,-7,-8), (7,8,14), mix(self.skin,rgb('d86e67'),.64))
        self.face.oval((x+s*2,-12,-9), (4,3.3,7), mix(self.skin,rgb('d86e67'),.36))

    def build(self):
        self.sculpt()
        self.mouth()
        for side in (-1,1):
            self.eye(side)
            self.ears(side)
        return [mesh.finish() for mesh in [self.face, self.eyes, self.stars, self.lines, self.lips]]


class Hairstyle:
    """Scalp and individually tapered clumps, tangent to the hairline."""
    def __init__(self, girl):
        self.girl = girl
        self.random = Random(302 if girl else 508)
        self.base = rgb('2a202b' if girl else '1c1c29')
        self.glint = rgb('705057' if girl else '4f4862')
        fiber = painted('Silk hair', .43, .22)
        self.hair = Mesh('Part and fringe', fiber)
        self.long = Mesh('Flow • lengths', fiber)

    def shade(self, z, phase, light=1.):
        value = .36*gauss((z-65-3*sin(phase))/13)
        value += .13*gauss((z-73-sin(phase*2))/4)
        value += .18*gauss((z+184+8*cos(phase/2))/40)
        value += .16*gauss((z+350)/100)
        return tone(mix(self.base,self.glint,value),light)

    def strand(self, path, theta=0., depth=.43, steps=14, edges=8, flow=False, tint=1.):
        """Sweep an oval along a cubic spline through (x,y,z,half-width)."""
        across = Vector((cos(theta),sin(theta),0))
        phase = self.random.random()*2*pi
        mesh = self.long if flow else self.hair
        cache = []
        for j in range(steps+1):
            t = j/steps
            x,y,z,w = spline(path,t)
            p = Vector(spline(path,max(t-.005,0))[:3])
            q = Vector(spline(path,min(1,t+.005))[:3])
            direction = (q-p).normalized()
            outward = direction.cross(across).normalized()
            width = outward.cross(direction).normalized()
            w = max(.06,w)
            cache.append((Vector((x,y,z)),width*w,outward*(w*depth),
                          self.shade(z,phase,tint*(.86+.14*sin(pi*t)))))
        def ring(u,v):
            o,r,n,c = cache[round(v*steps)]
            angle = u*2*pi
            color = tone(c, .93+.14*cos(angle)+.08*cos(3*angle+phase))
            return o+r*sin(angle)+n*cos(angle),color
        mesh.grid(edges,steps,ring,flip=True,wrap=True)

    def cap(self):
        def sample(u,v):
            t = 2*pi*u
            crop = max(0.,cos(t))
            edge = 1.84-.77*crop**4+.46*max(-cos(t),0)
            if not self.girl:
                edge -= .08+.12*gauss(cos(t)/.19)
            phi = (1-v)*edge+.002
            z = 18+115*cos(phi)
            x = (89 if self.girl else 91)*sin(t)*sin(phi)
            y = 6-108*cos(t)*sin(phi)
            return (x,y,z),self.shade(z,18*t,.81)
        self.hair.grid(44,15,sample,wrap=True)
        for side in (-1,1):
            # Sweep crown ridges from the part, exposing a narrow hairline.
            for i in range(9):
                t = -.82+i*.205
                start = (1.2*side, 6+108*sin(t), 18+114*cos(t), 2.1)
                path = [start]
                for j in range(1,6):
                    a = j*.29
                    x = (89 if self.girl else 91)*sin(a)
                    y = 6+108*sin(t)*cos(a*.82)
                    z = 18+115*cos(t)*cos(a)
                    path.append((side*x,y,z,6+6*cos(a*.85)))
                end = (-1 if self.girl else 10) - i*1.7
                path.append((side*(88 if self.girl else 87),y, end, 1))
                self.strand(path,side*1.56,.21,12,tint=self.random.uniform(.87,1.12))

    def fringe(self):
        # Uneven, curved bangs with a few flyaway hairs.
        paths = [
            [(1,-36,122,3),(5,-81,98,10),(11,-102,65,11),(9,-107,35,7),(14,-104,11,.25)],
            [(2,-29,123,4),(14,-72,109,11),(21,-99,70,14),(23,-105,38,10),(31,-99,13,.25)],
            [(3,-24,124,4),(23,-70,108,13),(37,-93,75,14),(38,-101,38,9),(44,-94,14,.25)],
            [(3,-19,125,4),(29,-64,110,12),(48,-89,73,15),(54,-91,33,10),(62,-86,1,.25)],
            [(3,-14,125,4),(37,-60,106,14),(63,-76,67,14),(67,-79,18,10),(78,-75,-40,.25)],
        ]
        for s in (-1,1):
            for i,path in enumerate(paths):
                points = [(s*x,y,z-(4 if s==-1 else -3)*(j/4)**2,w)
                          for j,(x,y,z,w) in enumerate(path)]
                self.strand(points,s*i*.126,.34,tint=self.random.uniform(.93,1.12))
                # Short, finer strands catch the light on top of the fringe.
                points = [(x+s*(3-i), y-4.2, z-3*j/4, w*.14)
                          for j,(x,y,z,w) in enumerate(points)]
                self.strand(points,s*i*.13,.37,12,5,tint=1.35)
        self.strand([(-3,-58,109,4),(-8,-94,84,4),(-3,-108,46,5),(0,-104,11,.13)],-.05)
        self.strand([(-3,-58,109,2),(1,-95,82,3),(4,-110,41,2),(-1,-106,4,.08)],.05)

    def lengths(self):
        def curtain(a):
            # Reach the shoulder blades before dropping behind the jacket.
            s = sin(a*1.46)
            d = cos(a*1.46)
            e = abs(a)
            return [
                (s*22, 21+15*d,124,4),
                (s*65, 25+59*d,95,17),
                (s*83, 21+89*d,39,19),
                (s*88, 23+92*d,-43,18),
                (s*93, 57+80*d,-105,15),
                (s*103, 92+42*d,-166,13),
                (s*112, 122+21*d,-263,14),
                (s*119, 136+11*d,-367,12),
                (s*124, 144+6*d,-430+58*e**3,10),
                (s*117, 149+3*d,-481+89*e**3,.12),
            ]
        # Dark continuous foundation, with folded sides and separated ends.
        def surface(u,v):
            a=2*u-1
            x,y,z,w=spline(curtain(a),v)
            return (x,y,z),self.shade(z,a*12,.64)
        self.long.grid(20,22,surface,flip=False)
        for i in range(25):
            a = (i-12)/12
            path=curtain(a)
            curve = self.random.uniform(-9.,9.)
            length = self.random.uniform(-25,40)
            path=[(x+curve*(j/9)**3, y+sin(i+j*.6)*2, z+length*(j/9)**4,w)
                  for j,(x,y,z,w) in enumerate(path)]
            self.strand(path,pi-1.46*a,.79,24,8,True,self.random.uniform(.81,1.16))
            if i%2==0:
                path=[(x+4,y+min(6,w*.6),z-10*(j/9)**4,w*.17) for j,(x,y,z,w) in enumerate(path)]
                self.strand(path,pi-1.46*a,.44,21,5,True,1.25)
        for s in (-1,1):
            for i in range(4):
                path=[
                    (s*34,-37,114,8),
                    (s*74,-42+i*16,77,14),
                    (s*86,-24+i*14,13,14),
                    (s*85,-13+i*13,-50,13),
                    (s*(86+i*3),37+i*12,-106,12),
                    (s*(94+i*4),91+i*3,-168,9),
                    (s*(99+i*4),118+i*3,-256,8),
                    (s*(106+i*5),131+i*4,-315-i*18,.1)]
                self.strand(path,1.42*s,.62,21,8,True,self.random.uniform(.91,1.13))
            for i in range(3):
                end = (-466 if s==-1 else -248) + [0,-17,28][i]
                path=[
                    (s*16,-25,123,4),
                    (s*(60+i*6),-69+i*12,85,14),
                    (s*(74+i*6),-71+i*13,26,12),
                    (s*(77+i*6),-69+i*12,-40,12),
                    (s*(72+i*8),-71+i*8,-91,11),
                    (s*(73+i*11),-98+i*5,-152,13),
                    (s*(83+i*12),-120+i*6,-197,12),
                    (s*(95+i*10),-132+i*6,(end-201)/2,9),
                    (s*(78+i*10),-136+i*6,end,.12)]
                self.strand(path,s*(.48+i*.22),.58,23,8,True,self.random.uniform(.88,1.15))
                self.strand([(x+s*3,y-6,z,w*.17) for x,y,z,w in path],s*.52,.5,20,5,True,1.26)
            self.strand([(s*43,-54,99,7),(s*71,-74,39,8),(s*68,-69,-14,5),
                         (s*66,-66,-54,3),(s*61,-58,-91,.12)],s*.68,.54)

    def crop(self):
        for s in (-1,1):
            # Parted short layers. Each tuft curls from the crown to the temple.
            for i in range(6):
                root=1+3*i
                q=-1 if s<0 else 1
                path = [
                    (s*root+7,-21+7*i,126,5),
                    (s*(9+8*i)+8,-72+5*i,111,16),
                    (s*(9+13*i)+8,-100+7*i,86-4*i,20),
                    (s*(11+14*i)+6,-107+8*i,54-3*i+q*4,17),
                    (s*(18+12*i)+5,-103+7*i,34-3*i+q*4,13),
                    (s*(34+9*i)+4,-94+i*6,22-3*i+q*5,.18),
                ]
                self.strand(path,s*i*.17,.49,tint=self.random.uniform(.86,1.2))
                path=[(x-s*5,y-w*.51,z-3*(j/5)**3,w*.24) for j,(x,y,z,w) in enumerate(path)]
                self.strand(path,s*i*.16,.46,tint=self.random.uniform(1.1,1.36))
            for i in range(3):
                path=[(s*32,-23,119,4),(s*81,-42+i*6,72,16),(s*88,-33+i*6,24,10),
                      (s*81,-24+i*6,-28+i*9,.34)]
                self.strand(path,s*1.22,.5,tint=.79+i*.17)
        self.strand([(14,-49,117,3),(12,-93,94,10),(-4,-110,57,11),(-1,-111,34,8),
                     (13,-98,15,.22)],-.2,.42,16,tint=1.12)
        self.strand([(9,-49,117,3),(5,-93,94,5),(-10,-114,59,5),(-6,-115,35,3),
                     (8,-98,11,.14)],-.2,.4,16,tint=1.25)
        for i in range(18):
            theta=1.84+i*(2*pi-3.68)/17
            c, s = cos(theta), sin(theta)
            z_end = -32 - 40*(-c)+self.random.uniform(-5,5)
            path=[(22*s,12-40*c,122,4), (69*s,6-79*c,91,15), (89*s,7-108*c,30,15),
                  (87*s,7-109*c,-4,15), (73*s,10-88*c,z_end*.74,10), (64*s,9-66*c,z_end,.15)]
            self.strand(path,theta,.55,tint=self.random.uniform(.81,1.04))

    def build(self):
        self.cap()
        if self.girl:
            self.fringe()
            self.lengths()
            return [self.hair.finish(),self.long.finish()]
        self.crop()
        return [self.hair.finish()]


def head(girl):
    return Portrait(girl).build() + Hairstyle(girl).build()
