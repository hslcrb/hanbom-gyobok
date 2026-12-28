"""Parametric heads for the Hanbom uniforms.

Model in mm, with origin at eye level. -Y is forward. Each surface is
painted in sRGB at its vertices, for the same gradients in Blender and glTF.
"""
from functools import lru_cache
from math import atan2, cos, exp, pi, sin, sqrt
from random import Random

import bpy
import numpy as np
from mathutils import Vector

HAIR_SECTIONS = {}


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


def microdetail(material, fiber):
    """Tileable tangent-space relief, embedded in both Blender and glTF."""
    name = 'Strand grain' if fiber else 'Skin grain'
    image = bpy.data.images.get(name)
    if image is None:
        rng = np.random.default_rng(104 if fiber else 121)
        width, height = (512,128) if fiber else (256,256)
        y,x = np.indices((height,width))
        if fiber:
            # Elongate fine variations down the hair shafts. The slow
            # lateral drift breaks up the reflection across adjacent locks.
            line = rng.normal(size=width)
            sample = x+2.2*np.sin(2*pi*(y/height+x/width))+.43*np.cos(8*pi*y/height)
            level = np.interp(sample,np.arange(width),line,period=width)
            level += rng.normal(scale=.057,size=x.shape)
            strength = .33
        else:
            # Relief of the tiny pits and lines between skin cells.
            h = rng.uniform(size=x.shape)
            pores = np.where(h < .024,1,0).astype(float)
            for _ in range(4):
                pores = (4*pores+np.roll(pores,1,0)+np.roll(pores,-1,0)
                         +np.roll(pores,1,1)+np.roll(pores,-1,1))/8
            level = h-9*pores
            strength = .111
        dx = strength*(np.roll(level,1,1)-np.roll(level,-1,1))
        dy = strength*(np.roll(level,1,0)-np.roll(level,-1,0))
        normal = np.stack((dx,dy,np.ones_like(dx)),axis=2)
        normal /= np.linalg.norm(normal,axis=2,keepdims=True)
        pixels = np.ones((height,width,4),dtype=np.float32)
        pixels[:,:,:3] = normal*.5+.5
        image = bpy.data.images.new(name,width,height,alpha=False)
        image.colorspace_settings.name = 'Non-Color'
        image.pixels.foreach_set(pixels.ravel())
        image.update()
        image.pack()
    nt = material.node_tree
    grain = nt.nodes.new('ShaderNodeTexImage')
    grain.location = (-770,-220)
    grain.image = image
    bump = nt.nodes.new('ShaderNodeNormalMap')
    bump.location = (-340,-230)
    nt.links.new(grain.outputs['Color'], bump.inputs['Color'])
    nt.links.new(bump.outputs[0],nt.nodes.get('Principled BSDF').inputs['Normal'])


class Mesh:
    def __init__(self, name, material):
        self.name = name
        self.material = material
        self.points, self.faces, self.colors = [], [], []
        self.sections = []
        self.fiber = material.name.startswith('Silk hair')
        self.uvs = [] if self.fiber or material.name.startswith('Complexion') else None

    def grid(self, nu, nv, sample, flip=False, wrap=False):
        size = nu if wrap else nu+1
        offset = len(self.points)
        if self.fiber:
            self.sections.append([offset,nv+1,size,bool(wrap)])
        for j in range(nv+1):
            for i in range(size):
                (x, y, z), c = sample(i/nu, j/nv)
                if self.uvs is not None:
                    self.uvs.append((i/nu,j/nv) if self.fiber else ((x+y*.21)/21.,z/21.))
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
        if self.fiber:
            HAIR_SECTIONS[data.as_pointer()] = self.sections
        data.from_pydata(self.points, [], self.faces)
        data.polygons.foreach_set("use_smooth", [True]*len(self.faces))
        if self.uvs is not None:
            uv = data.uv_layers.new(name='Tangent')
            coords = np.array(self.uvs,dtype=np.float32)[np.array(self.faces)]
            if self.fiber:
                seam = (np.ptp(coords[:,:,0],axis=1)>.75)&(np.ptp(coords[:,:,0],axis=1)<1)
                coords[:,:,0] += seam[:,None] * (coords[:,:,0]==0)
            uv.data.foreach_set('uv',coords.ravel())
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
    (-103,.1, -55, -54.8, .98),
    (-102, 9, -64, -45, .96),
    (-100,17, -70, -35, .91),
    (-96, 24, -74, -25, .86),
    (-89, 31, -77, -16, .78),
    (-80, 40, -77,  -1, .71),
    (-70, 48, -76,  18, .67),
    (-59, 55, -78,  38, .66),
    (-45, 62, -81,  66, .63),
    (-31, 68, -83,  85, .63),
    (-18, 72, -84,  94, .67),
    ( -7, 73, -83,  99, .70),
    (  4, 73, -82, 102, .69),
    ( 17, 73, -86, 104, .69),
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
        self.skin = rgb('f7cfb8' if girl else 'eaba9c')
        self.dermis = painted('Complexion', .52, .29)
        skin_shader = self.dermis.node_tree.nodes.get('Principled BSDF')
        skin_shader.inputs['Subsurface Weight'].default_value = .095
        skin_shader.inputs['Subsurface Scale'].default_value = .002
        microdetail(self.dermis,False)
        self.brow = rgb('3b2830' if girl else '2d2024')
        self.ink = rgb('241522' if girl else '23161b')
        self.face = Mesh('Face', self.dermis)
        self.lines = Mesh('Brows and lashes', painted('Eyeliner', .65, .13))
        self.eye_center, self.eye_width = ((30.69,15.21) if girl else (32.98,15.16))
        self.eyes = Mesh('Eyes', painted('Cornea', .14, .16))
        self.stars = Mesh('Catchlights', painted('Eye highlights', .28, .18, .36))
        self.lips = Mesh('Lips', painted('Lips', .39, .28))

    @lru_cache(512)
    def profile(self, z):
        i = next((j for j in range(len(PROFILE)-1) if PROFILE[j+1][0] >= z), len(PROFILE)-2)
        u = (z-PROFILE[i][0])/(PROFILE[i+1][0]-PROFILE[i][0])
        # Cubic Hermite interpolation avoids horizontal seams at the jaw.
        u = max(0,min(u,1))
        p,a,b,c = PROFILE[max(0,i-1)],PROFILE[i],PROFILE[i+1],PROFILE[min(i+2,len(PROFILE)-1)]
        def axis(k):
            v0=(b[k]-p[k])*(b[0]-a[0])/(b[0]-p[0])
            v1=(c[k]-a[k])*(b[0]-a[0])/(c[0]-a[0])
            return a[k]+(b[k]-a[k])*u*u*(3-2*u)+u*(1-u)*((1-u)*v0-u*v1)
        r, f, b, q = (axis(k) for k in (1,2,3,4))
        if not self.girl:
            r *= 1.032+.093*gauss((z+74)/27)
            f -= 2.81*gauss((z+82)/33)
            q += .041*gauss((z+54)/26)
        else:
            r *= 1-.035*gauss((z+80)/17)
            f += .71*gauss((z+76)/21)
        return r, f, b, q

    def aperture(self, k, side):
        """Upper and lower margins meet at the two canthi."""
        k = min(1,max(-1,k))
        tilt = k*(1.21 if self.girl else 1.15)+side*.28
        scale = (1.-k*k)**.74*(1+.028*side)
        top = (5.44 if self.girl else 4.67)*(1-.09*k)
        base = (4.11 if self.girl else 3.65)*(1+.11*k)
        caruncle = .30*gauss((k+.89)/.085)
        return tilt-base*scale+caruncle, tilt+top*scale-caruncle

    def contour(self, x, z):
        a = abs(x)
        side = 1 if x > 0 else -1
        # Orbital fat, tarsal plate, lower orbital ridge and lid crease.
        k = (a-self.eye_center)/self.eye_width
        lower, upper = self.aperture(k,side)
        fall = gauss(k*.97)
        y = 5.4*gauss((a-30)/21)*gauss((z-3)/14)
        y += 1.5*gauss((a-19)/6)*gauss((z+1)/8)
        y -= 3.5*fall*gauss((z-1)/9)
        y -= 1.3*fall*gauss((z-lower+1.3)/2.83)
        y += .54*fall*gauss((z-lower+5.2)/2.1)
        y -= 1.64*fall*gauss((z-upper-1.2)/2.5)
        y += (.78 if self.girl else .53)*fall*gauss((z-upper-3.35)/1.25)
        y -= (2.34 if self.girl else 3.75)*gauss((a-32)/22)*gauss((z-14)/7)
        # Cheek and temple, masseter and corner of the jaw.
        y -= 4.25*gauss((a-39)/20)*gauss((z+23)/16)
        y += 2.0*gauss((a-58)/13)*gauss((z-4)/15)
        y += 1.8*gauss((a-43)/14)*gauss((z+51)/16)
        y -= (1.3 if self.girl else 2.4)*gauss((a-49)/12)*gauss((z+61)/13)
        # Narrow bridge merging into a wider tip with rounded alar lobes.
        xx = x-.46*gauss((z+30)/11)
        a = abs(xx)
        if not self.girl:
            a *= .92
        nose = 5.46*gauss(xx/13.4)*gauss((z+9)/20)
        nose += 9.74*gauss(xx/8.5)*gauss((z+24)/15)
        nose += 10.53*gauss(xx/8.2)*gauss((z+33.6)/7.6)
        nose += 6.86*gauss((a-10.9)/4.75)*gauss((z+34.6)/5.9)
        nose += 4.23*gauss(xx/3.65)*gauss((z+39.4)/3.37)
        nose -= 2.13*gauss((a-8.35)/3.47)*gauss((z+38.6)/1.94)
        nose -= 1.8*gauss((a-16.4)/2.47)*gauss((z+35)/5.2)
        y -= nose*(.88 if self.girl else 1.14)
        # Philtrum, perioral muscles, dimples and the labiomental groove.
        y += .87*gauss(x/2.7)*gauss((z+47)/5.3)
        y -= 1.08*gauss((a-4)/2.7)*gauss((z+48)/5.7)
        y -= 4.73*gauss(x/19.4)*gauss((z+56)/12)
        y += 1.37*gauss((a-23)/4.1)*gauss((z+56)/5.2)
        y += (1.29+side*.31)*gauss((a-16+.46*(z+39))/4.7)*gauss((z+44)/9)
        y += .94*gauss(x/13)*gauss((z+69)/4)
        y -= 1.03*gauss(x/15.6)*gauss((z+82)/8.3)
        return y

    def y(self, x, z):
        r, f, b, q = self.profile(z)
        return (b+f)*.5 - (b-f)*.5*max(0, 1-(x/r)**2)**(.5*q)+self.contour(x,z)

    def paint(self, x, z):
        a = abs(x)
        c = mix(self.skin, rgb('f59789' if self.girl else 'e78d7a'),
                (.28 if self.girl else .20)*gauss((z+21)/13)*gauss((a-44)/24))
        c = mix(c, rgb('e78874'), .43*gauss(x/11)*gauss((z+34)/7))
        c = mix(c, rgb('b86558'), .40*gauss(x/11)*gauss((z+39)/3))
        c = mix(c, rgb('f2897b'), .26*gauss(x/22)*gauss((z+58)/9))
        c = mix(c, rgb('bf7465'), .31*gauss((a-33)/20)*gauss((z-6)/9))
        c = mix(c, rgb('db8f77'), .30*gauss((a-36)/22)*gauss((z+8)/6))
        c = mix(c, rgb('b77052'), .27*gauss((a-13.4)/5.1)*gauss((z+36)/4.8))
        c = mix(c, rgb('a25341'), .48*gauss((a-8.2)/3.4)*gauss((z+38.9)/2.7))
        c = mix(c, rgb('9e644d'), .27*gauss((a-15)/6)*gauss((z-2)/10))
        c = mix(c, rgb('a56750'), .21*gauss((a-32)/15)*gauss((z+10)/3))
        c = mix(c, rgb('ba7155'), .21*gauss((a-23)/5)*gauss((z+55)/4.8))
        c = mix(c, rgb('b96959'), .22*gauss(x/13)*gauss((z+64)/3.1))
        c = mix(c, rgb('ac614f'), .22*gauss((z-68)/32)+.17*gauss((z+98)/7))
        # Diffuse shadows and warmth, with subtle asymmetric pigmentation.
        c = mix(c,rgb('935747'), .23*gauss((a-16.4)/2.6)*gauss((z+35.5)/4.6))
        c = mix(c,rgb('804732'), .17*gauss((a-16+.45*(z+39))/4)*gauss((z+44)/10))
        c = mix(c,rgb('e5a18b'), .41*gauss((a-28)/17)*gauss((z+18)/12))
        c = mix(c,rgb('bb6c5c'), .15*gauss((a-56)/12)*gauss((z+22)/36))
        c = mix(c,rgb('995447'), .27*gauss((a-15)/14)*gauss((z+42)/2))
        c = mix(c,rgb('935747'), .26*gauss((a-24)/4)*gauss((z+56)/3))
        if not self.girl:
            c = mix(c,rgb('a58978'),.10*gauss(a/35)*gauss((z+69)/19))
        return tone(c, .99+.009*sin(3*x+cos(x*z))+.01*cos(x*.39+z*1.3))

    def sculpt(self):
        # Concentrate vertices around eyes / lips. Extend the mandible at the back.
        levels = list(range(-103,-73,2))
        levels += list(range(-73,-45))+[j/2 for j in range(-90,-54)]
        levels += list(range(-27,-11))+[j/2 for j in range(-22,26)]
        levels += [13,15,17,19,21,24,27,32,38,48,58,67,76,86,94,102,112,118,120]
        def base(u, v):
            z = levels[round(v*(len(levels)-1))]
            r, f, b, q = self.profile(z)
            t = 2*pi*(u-.5)
            # Denser angular sampling on the facial plane.
            t -= .67*sin(t)
            x, d = r*sin(t), cos(t)
            if d >= 0:
                y = self.y(x, z)
                color = self.paint(x,z)
            else:
                y = (f+b)*.5 - (b-f)*.5*d
                color = self.skin
            z += (7.7 if self.girl else 2.75)*max(0,(-z-70)/33)**1.42
            return (x,y,z), color
        self.face.grid(184, len(levels)-1, base, wrap=True)

    def stroke(self, mesh, sample, color, n=26, flip=False):
        """Paint curved strips with a normally interpolated width."""
        def strip(t, v):
            x, z, size, depth = sample(t)
            z += size*(v-.5)
            return (x,self.y(x,z)-depth,z),color
        mesh.grid(n, 2, strip, flip=flip)

    def eye(self, side):
        woman = self.girl
        center, width = self.eye_center,self.eye_width
        rng = Random(12+side)
        def surface(k,z,depth=0):
            x = side*(center+width*k)
            lo,hi = self.aperture(k,side)
            # Arc of the cornea sits forward of the scleral rim.
            d = .29+.074*max(0,hi-z)*max(0,z-lo)
            d += .39*gauss(k/.42)*gauss(z/3.1)
            return x,self.y(x,z)-d-depth,z

        def sclera(u,v):
            k = (2*u-1)*.9999
            lo,hi = self.aperture(k,side)
            c = mix(rgb('d3b8ae'),rgb('f5eee5'),1-k*k)
            c = mix(c,rgb('725b68'),.72*v**2.5+.17*k*k+.21*(1-v)**4)
            c = mix(c,rgb('c17b71'),.93*gauss((k+.94)/.147))
            return surface(k,lo+(hi-lo)*v),c
        self.eyes.grid(41,15,sclera,flip=side<0)

        radius = 6.22 if woman else 5.83
        offset, height = -.76+.16*side, .62+.29*side
        def iris(u,v):
            x = (u*2-1)*radius*.999
            k = (x+offset)/width
            h = sqrt(max(0,radius**2-x*x))
            lo,hi = self.aperture(k,side)
            lo,hi = max(lo,height-h),min(hi,height+h)
            z = lo+(hi-lo)*v
            y = (z-height)/radius
            r = sqrt((x/radius)**2+y*y)
            angle = atan2(x,y*radius)
            pupil = rgb('151115')
            c = mix(rgb('47302a'),rgb('845532' if woman else '714626'),-y+.17)
            c = mix(c,pupil,(r-.79)*5.7)
            c = mix(c,pupil,(.46-r)*23)
            c = mix(c,rgb('201519'),.93*max(0,y))
            c = tone(c,1+(.21*sin(43*angle)+.15*sin(21*angle+r*7))*gauss((r-.61)/.17))
            c = mix(c,rgb('95a9be'),.16*gauss((y-.37)/.27)*gauss((x+side*2)/3.5))
            return surface(k,z,.146),c
        self.eyes.grid(46,32,iris,flip=side<0)
        for x,z,w,h in [(-2.12*side,2.64,.61,.59),(-1.20*side,2.77,.27,.26),(2.61*side,-1.87,.29,.21)]:
            point = surface((offset+x)/width,z,.32)
            self.stars.oval(point,(w,.15,h),rgb('fff9f0'),10,6)

        # A raised waterline, lash roots, slightly hooded upper fold and tear duct.
        for upper in [False,True]:
            def margin(u,v):
                k = 1.998*u-.999
                x = side*(center+width*k)
                weight = max(0.,1-k*k)**.43
                lo,hi = self.aperture(k,side)
                z = (hi if upper else lo)+(1 if upper else -1)*weight*(4.25*v-.22)
                p = self.paint(x,z)
                relief = .17+.67*gauss((v-.12)/.20)+.47*gauss((v-.50)/.27)
                c = mix(p,rgb('ce8e76'),.51*gauss((v-.27)/.23))
                if upper:
                    c = mix(c,self.ink,1.18*gauss((v-.135)/.14)*(.78+.32*u))
                    c = mix(c,rgb('8f5340'),.51*gauss((v-.76)/.092))
                else:
                    c = mix(c,rgb('f7c7b8'),.73*gauss((v-.09)/.05))
                    c = mix(c,rgb('a06553'),.58*gauss((v-.24)/.15))
                    c = mix(c,rgb('df9580'),.38*gauss((v-.82)/.19))
                c = mix(c,self.paint(x,z), v**6)
                return (x,self.y(x,z)-relief*weight-.074,z),c
            self.face.grid(44,17,margin,flip=(side<0)==upper)
            count = 59 if upper else 35
            for i in range(count):
                k = -.70+1.66*(i+rng.random())/count
                x = side*(center+width*k)
                z = self.aperture(k,side)[upper]
                y = self.y(x,z)
                length = rng.uniform(1.8,4.2)*(1 if woman else .79)*(1 if upper else .53)
                amp = length*(.84 if upper else -.77)
                sweep = side*length*(.54+.28*k+rng.uniform(-.18,.16))
                def lash(u,v):
                    a = .103*(1-u**1.4)
                    p = x+sweep*u+(2*v-1)*a,y-.56-length*u,z+amp*(.92*u*u-.13*u)
                    return p,mix(self.brow,self.skin,.06 if upper else .25)
                self.lines.grid(4,1,lash,flip=not upper)

        def eyebrow(u):
            f = max(0.,min(1.,u))
            peak = sin(f*pi*.81)
            z = 18.48+3.75*peak-5*f*f if woman else 14.66+3.36*peak-2.21*f*f
            thickness = (3.77 if woman else 5.92)*(1-f**3)*(1-.59*gauss(f/.11))
            return side*(12.4+38.5*f),z+.31*side,thickness+1.71*max(.0,sin(pi*f))**.5

        def base(u,v):
            x,z,h = eyebrow(u)
            z += h*(v-.5)*1.31
            blend = (sin(pi*v)**1.31)*(.55 if woman else .64)*sin(pi*u)**.3
            return (x,self.y(x,z)-.18,z),mix(self.paint(x,z),self.brow,blend)
        self.face.grid(28,7,base,flip=side<0)
        for i in range(178 if woman else 223):
            f = rng.uniform(.01,.94)
            v = rng.uniform(-.56,.37)
            length = rng.uniform(.078,.185)*min(.92,.42+f*2)
            rise = rng.uniform(.16,.55)*(.92-f)*1.4
            tint = rng.uniform(.018,.35)
            radius = rng.uniform(.054,.114)
            def hair(u,j):
                x,z,h = eyebrow(f+u*length)
                z += h*(v+rise*u+.12*sin(u*pi))
                z += (2*j-1)*radius*(1-u**2)
                return (x,self.y(x,z)-.31-.24*sin(pi*u),z),mix(self.brow,self.skin,tint)
            self.lines.grid(4,1,hair,flip=side<0)

    def complexion(self):
        # A few subtle sun spots to break the mirror symmetry of the cheeks.
        marks = [(-42,-18,.51),(-30,-24,.22),(22,-69,.34)] if self.girl else [(37,-30,.50),(-28,-16,.36),(51,-18,.36)]
        for x,z,r in marks:
            def patch(u,v):
                xx,zz = x+r*(u*2-1),z+r*(v*2-1)
                d = ((xx-x)**2+(zz-z)**2)/r**2
                c = mix(self.paint(xx,zz),rgb("683f2b"),.89*exp(-2*d))
                return (xx,self.y(xx,zz)-.09,zz),c
            self.face.grid(5,5,patch)

    def mouth(self):
        w = 22.15 if self.girl else 24.44
        shadow, lip = (rgb('732e28'), rgb('d98377')) if self.girl else (rgb('753829'), rgb('c77e69'))
        def seam(k):
            smile = -57.1+3.54*k*k if self.girl else -60.7+2.01*k*k
            return smile-.19*gauss(k/.21)+.42*gauss((abs(k)-.30)/.17)+(.56 if self.girl else -.47)*k
        def patch(u,v):
            k = (u*2-1)*.9999
            x = k*w
            high = (5.8 if self.girl else 4.61) + .75*gauss((abs(k)-.26)/.19)-.57*gauss(k/.12)
            low = (7.3 if self.girl else 6.46)-.36*gauss(k/.13)
            h = (1-k*k)**1.19
            t = v*2-1
            z = seam(k)+t*(high if t>0 else low)*h
            c = mix(lip,self.paint(x,z),abs(t)**2.1)
            c = mix(c,shadow,.38*max(t,0)+.82*gauss(t/.18))
            c = mix(c,rgb('ffd4b7'),.32*gauss(k/.43)*gauss((v-.25)/.14))
            striae = sin(k*108+sin(9*k)+5*v)+.71*cos(k*137+4*v)
            c = tone(c,1+.042*striae*(1-abs(t))-.11*abs(k)**5)
            depth = .15+(.51+1.44*gauss((t-.46)/.39)+1.63*gauss((t+.47)/.47))*h*(1-t**4)
            depth += .08*striae*h*sin(pi*v)
            return (x,self.y(x,z)-depth,z),c
        self.lips.grid(86,26,patch)
        def smile(u):
            k = u*2-1
            return k*w,seam(k),.24+.6*gauss(k/.55)+.48*abs(k),.34+1.16*(1-k*k)**1.1
        self.stroke(self.lips,smile,shadow,54)
        for s in (-1,1):
            def nostril(u,v):
                x = .34+s*(4.13+7.39*u)*(1 if self.girl else 1.07)
                z = -39.78+.89*sin(pi*u)+1.58*u + (v-.52)*2.4*sin(pi*u)**.72
                tint = .85*gauss((u-.47)/.51)*gauss((v-.49)/.41)
                return (x,self.y(x,z)-.24,z),mix(self.paint(x,z),rgb('582d24'),tint)
            self.face.grid(15,8,nostril,flip=s<0)

    def ears(self, side):
        # Tilted pinna with an outer helix, forked antihelix and recessed concha.
        def pinna(u,v):
            a = 2*pi*u
            r = sin(pi*v)
            b = cos(pi*v)
            h = r*sin(a)
            d = r*cos(a)
            z = -10+26*h
            y = -2+14.5*d*(1+.24*h)+4.7*h
            cup = gauss((d+.09)/.37)*gauss((h+.06)/.44)
            ridge = gauss((r-.79)/.13)
            anti = gauss((r-.48)/.098)
            fold = 3.76*ridge+2.54*anti+1.95*gauss((d+.28)/.09)*gauss((h-.44)/.22)-5.5*cup
            x = (74 if self.girl else 76)+3.4*d+9.9*b+fold*max(0.,b)**.45
            t = .62*cup+.23*gauss((r-.64)/.16)+.15*gauss((h+.69)/.51)
            return (x*side,y,z),mix(self.skin,rgb('bd6147'),t)
        self.face.grid(42,34,pinna,flip=side>0,wrap=True)
        x = side*(80 if self.girl else 82)
        self.face.oval((x,-9,-13), (3.37,3.77,4.86),self.skin)

    def build(self):
        self.sculpt()
        self.mouth()
        self.complexion()
        for side in (-1,1):
            self.eye(side)
            self.ears(side)
        return [mesh.finish() for mesh in [self.face, self.eyes, self.stars, self.lines, self.lips]]


class Hairstyle:
    """Scalp and individually tapered clumps, tangent to the hairline."""
    def __init__(self, girl):
        self.girl = girl
        self.random = Random(302 if girl else 508)
        self.detail = Random(1903 if girl else 1825)
        self.base = rgb('211a1b' if girl else '1d1818')
        self.glint = rgb('624340' if girl else '52433e')
        fiber = painted('Silk hair', .36, .25)
        microdetail(fiber,True)
        self.hair = Mesh('Part and fringe', fiber)
        self.long = Mesh('Flow • lengths', fiber)

    def shade(self, z, phase, light=1.):
        value = .25*gauss((z-65-3*sin(phase))/13)
        value += .10*gauss((z-73-sin(phase*2))/4)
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
            color = tone(c, .91+.13*cos(angle)+.06*cos(3*angle+phase))
            return o+r*sin(angle)+n*cos(angle),color
        mesh.grid(edges,steps,ring,flip=True,wrap=True)

        # The main locks define mass. Fine ribbons vary in hue, separation
        # and twist along the same frame. Tips stray farther from the core.
        count = 10 if edges >= 8 else (1 if edges<5 else 2)
        for i in range(count):
            angle = self.detail.uniform(-1.49,1.49)
            spin = self.detail.uniform(-.58,.58)
            scale = self.detail.uniform(.074,.184)
            brightness = self.detail.choice([.49,.69,.86,1.24,1.39,1.67])
            fly = self.detail.uniform(1.9,5.1) if i<3 else self.detail.uniform(.13,.7)
            extension = self.detail.uniform(2,10) if i%3==0 else 0
            def fiber(u,v):
                o,r,n,c = cache[round(v*steps)]
                a = angle+spin*sin(v*pi*.76)
                surf = r*sin(a)+n*cos(a)
                offset = .04+fly*(.15+.85*sin(v*pi*.65)**2)
                p = o+surf+surf.normalized()*offset
                p += (r*cos(a)-n*sin(a)).normalized()*((u-.5)*scale*2*(1-v**4))
                p.z -= extension*v**7
                return p,tone(c,brightness)
            mesh.grid(1,steps,fiber,flip=True)

    def cap(self):
        def sample(u,v):
            t = 2*pi*u
            crop = max(0.,cos(t))
            edge = 1.84-.77*crop**4+.46*max(-cos(t),0)
            if not self.girl:
                edge -= .13+.09*gauss(cos(t)/.19)
            phi = (1-v)*edge+.002
            z = 18+115*cos(phi)
            x = (88 if self.girl else 89)*sin(t)*sin(phi)
            y = 6-108*cos(t)*sin(phi)
            return (x,y,z),self.shade(z,18*t,.81)
        self.hair.grid(61,25,sample,wrap=True)
        if not self.girl:
            return
        for side in (-1,1):
            # Sweep crown ridges from the part, exposing a narrow hairline.
            for i in range(9):
                t = -.82+i*.205
                start = (1.2*side, 6+106*sin(t), 18+113*cos(t), 2.1)
                path = [start]
                for j in range(1,6):
                    a = j*.29
                    x = (89 if self.girl else 91)*sin(a)
                    y = 6+108*sin(t)*cos(a*.82)
                    z = 18+113*cos(t)*cos(a)
                    path.append((side*x,y,z,5+6*cos(a*.85)))
                end = (-1 if self.girl else 10) - i*1.7
                path.append((side*(88 if self.girl else 87),y, end, 1))
                self.strand(path,side*1.56,.10,17,tint=self.random.uniform(.87,1.12))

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
                lift = ([8,6,12,2,-3] if s<0 else [7,14,7,5,5])[i]
                swing = ([-5,-2,7,4,0] if s<0 else [-7,-3,8,2,0])[i]
                points = [(s*(x+swing*(j/4)**3), y+2*j/4, z+lift*(j/4)**3,
                           w*(1.18-.53*(j/4)**3)) for j,(x,y,z,w) in enumerate(path)]
                core = [(x,y,z+(j/4)**4*[22,23,12,5,0][i],w) for j,(x,y,z,w) in enumerate(points)]
                self.strand(core,s*i*.126,.18,steps=20,tint=self.random.uniform(.93,1.12))
                # Split, uneven wisps below the fringe.
                for k in range(10):
                    shift = self.random.uniform(-6,6)
                    extra = self.random.uniform(-6,8)
                    pts = [(x+s*(k-5)*1.2+shift*(j/4)**3, y-2.14, z-extra*(j/4)**4,
                            w*self.random.uniform(.038,.097)) for j,(x,y,z,w) in enumerate(points)]
                    self.strand(pts,s*i*.13,.29,14,4,tint=self.random.uniform(.8,1.36))
        self.strand([(-3,-58,109,4),(-8,-94,84,4),(-3,-108,46,1.4),(-6,-102,17,.13)],-.05)
        self.strand([(-3,-58,109,2),(1,-95,82,3),(4,-110,41,1.3),(2,-106,11,.08)],.05)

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

    def fan(self,path,theta,sign):
        self.strand(path,theta,.27,19,tint=self.random.uniform(.90,1.13))
        for k in range(4):
            drop = self.random.uniform(-3,8)
            drift = self.random.uniform(-13,11)
            fine = [(x+sign*(k-2)*3+drift*(j/5)**3,y-w*.38,
                     z-drop*(j/5)**3,w*self.random.uniform(.017,.062))
                    for j,(x,y,z,w) in enumerate(path)]
            self.strand(fine,theta,.28,15,4,tint=self.random.uniform(.84,1.23))

    def crop(self):
        # Offset part with lifted roots, swept across the brow. Broad
        # shapes carry the silhouette, flyaways trace smaller arcs.
        for i in range(10):
            q = i/9
            end = 26+8*sin(1.3*pi*q)-17*q+self.random.uniform(-5,6)
            path = [(21-12*q,3+55*q,126,5),
                    (21-41*q,-55+22*q,118+10*sin(4*q),17),
                    (16-56*q,-93+39*q,93+14*sin(5*q),20),
                    (8-72*q,-106+55*q,69+9*sin(q*4),17),
                    (4-84*q,-107+60*q,45+5*sin(q*5),10),
                    (14-92*q,-102+66*q,end,.26)]
            self.fan(path,-.86*q,1)
        for i in range(6):
            q = i/5
            path = [(22-11*q,5+49*q,125,6),
                    (41,-37+29*q,117,15),
                    (45+24*q,-84+38*q,93,17),
                    (51+26*q,-87+44*q,66,16),
                    (52+31*q,-81+42*q,42,11),
                    (51+28*q,-72+36*q,24-26*q+self.random.uniform(-6,4),.27)]
            self.fan(path,.75+.61*q,-1)
        self.strand([(21,-30,122,4),(18,-79,105,9),(6,-103,81,15),
                     (-1,-111,56,8),(6,-109,33,4),(15,-104,22,.12)],.03,.43,19,tint=1.06)
        self.strand([(22,-30,122,4),(18,-79,105,7),(8,-106,81,8),
                     (2,-115,56,4),(11,-112,32,2),(22,-104,24,.12)],.03,.36,19,tint=1.12)
        self.strand([(25,-37,118,4),(34,-83,91,8),(36,-96,68,10),
                     (36,-103,47,5),(28,-99,31,.14)],.48,.29,18,tint=1.1)
        self.strand([(25,-37,118,2),(31,-84,91,4),(32,-98,68,3),
                     (31,-104,44,1.7),(26,-96,34,.13)],.46,.29,18,tint=1.3)
        for s in (-1,1):
            # The temple and short hairs along the hairline above the ear.
            for i in range(11):
                t = .81+i*.10
                x,y = s*sin(t),-cos(t)
                z = self.random.uniform(7,20)+2*i/10
                path = [(x*52,y*68,104,6),(x*81,y*103,59,11),
                        (x*85,y*105,31,9),(x*84,y*100,19,6),(x*82,y*97,z,.39)]
                self.strand(path,s*t,.26,12,tint=self.random.uniform(.84,1.17))
        for s in (-1,1):
            for i in range(5):
                path = [(s*52,-41+i*4,92,4), (s*74,-58+i*7,61,12),
                        (s*84,-46+i*6,39,10), (s*83,-31+i*3,14,7),
                        (s*80,-20+i*2,-17+i*2,.15)]
                self.strand(path,s*1.31,.26,13,tint=self.random.uniform(.87,1.11))
        for i in range(8):
            # Blend forehead into crown at the sides of the part.
            q = i/7
            path = [(21-18*q, 29+18*q, 126, 4),
                    (-19-19*q,18-31*q,121,11),
                    (-53-13*q,-3-37*q,100-12*q,10),
                    (-77+8*q,-13-39*q,59-8*q,11),
                    (-86+11*q,-12-43*q,23-8*q,.21)]
            self.strand(path,-1.51,.27,14,tint=self.random.uniform(.83,1.12))
        for i in range(18):
            theta=1.84+i*(2*pi-3.68)/17
            c, s = cos(theta), sin(theta)
            z_end = -26 - 39*(-c)+self.random.uniform(-5,5)
            path=[(22*s,12-40*c,122,4), (69*s,6-79*c,91,15), (84*s,7-104*c,30,15),
                  (83*s,7-105*c,-4,15), (73*s,10-88*c,z_end*.74,10), (65*s,9-67*c,z_end,1.4)]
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
