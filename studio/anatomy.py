"""Visible anatomy of the two clothed characters, in millimetres.

The hand uses continuous topology. Separate rings at the heel of the palm
bridge to each digit through the interdigital webs. The only overlays are
the thin keratin plates seated on the distal phalanges.
"""
from math import cos, sin, exp, pi, tau, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

import textiles


def bell(x, centre, width):
    return exp(-((x-centre)/width)**2)


def clamp(t):
    return min(1., max(0., t))


def profile(keys, steps):
    """Cubic sections through anatomical landmarks."""
    for k in range(len(keys)-1):
        a,b,c,d = keys[max(0,k-1)], keys[k], keys[k+1], keys[min(k+2,len(keys)-1)]
        for i in range(steps):
            s = i/steps
            yield tuple(q+.5*s*(r-p+s*(2*p-5*q+4*r-t+s*(3*(q-r)+t-p)))
                        for p,q,r,t in zip(a,b,c,d))
    yield keys[-1]


class Form:
    def __init__(self, name, material, side=1):
        self.name, self.material, self.side = name, material, side
        self.points = []
        self.faces = []

    def locate(self, p):
        x, y, z = p
        return Vector((self.side*x*.001, y*.001, z*.001))

    def add(self, p):
        self.points.append(self.locate(p))
        return len(self.points)-1

    def circle(self, count, point):
        return [self.add(point(i*tau/count)) for i in range(count)]

    def bridge(self, lower, upper, skip=()):
        assert len(lower) == len(upper)
        for i in range(len(lower)):
            if i not in skip:
                j = (i+1)%len(lower)
                self.faces.append((lower[i], lower[j], upper[j], upper[i]))

    def finish(self, smooth=False):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.points, [], [f[::self.side] for f in self.faces])
        mesh.materials.append(self.material)
        mesh.polygons.foreach_set('use_smooth', [True]*len(mesh.polygons))
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        if smooth:
            bpy.context.view_layer.objects.active = obj
            modifier = obj.modifiers.new('Subcutaneous smoothing', 'SUBSURF')
            modifier.levels = 1
            modifier.render_levels = 1
            bpy.ops.object.modifier_apply(modifier=modifier.name)
        return obj


def neck(skin, girl):
    obj = Form('Neck', skin)
    # The tapered throat follows the closed button line. The two broad
    # sternocleidomastoid ridges turn outwards under the jaw.
    sections = [(1310, 65, 56, 0), (1358, 49, 46, 0), (1388, 43, 43, 1),
                (1415, 39.5, 41, 2), (1436, 40, 41.5, 2), (1456, 43, 43, 2),
                (1476, 42, 45, 1), (1500, 42, 46, 1)]
    rows = []
    for z,w,d,cy in profile(sections, 6):
        def point(a):
            u, v = sin(a), cos(a)
            tendon = bell(abs(u), .39+.0058*(z-1395), .15)*bell(z, 1430, 43)
            larynx = bell(z, 1422, 9)*bell(u, 0, .25)
            r = (1.75*tendon+(1.3 if girl else 2.65)*larynx)*max(0,v)
            scale = 0 if girl else clamp((z-1390)/22)
            return ((w+scale*4+r)*u, cy-(d+r+scale*2)*v, z)
        rows.append(obj.circle(76, point))
    for a,b in zip(rows, rows[1:]):
        obj.bridge(a,b)
    obj.faces.extend((rows[0][::-1], rows[-1]))
    return obj.finish()


def leg(skin, side, girl):
    obj = Form('Leg', skin, side)
    # Centreline, transverse radius, anterior/posterior radius. The proximal
    # rings stay inside all lower garments. Preserve the sock opening below.
    sections = [
        (58,94,0,31,37), (116,94,2,32,36), (164,94,5,30.8,34.5),
        (195,94,7,31,35), (224,94,8,34,39), (267,93,8,40.5,45),
        (307,91,8,47,50), (340,88,7.5,49.8,51.5), (369,88,7,50,51.5),
        (398,89,6,46.6,51), (427,88,2,43.7,48), (449,86,0,43,47),
        (463,85,-2,43.5,47.5), (478,85,-3.8,45.7,49), (492,85,-4,46.7,51),
        (503,84.8,-3,46.6,51.5), (516,84.5,-1,47.8,53),
        (528,84,0,49.3,55), (545,84,1,52.6,59), (578,83,2,56.2,63),
        (615,82,2,60,66), (680,81,1,67,74), (739,78,0,73,82),
        (825,69,0,69,81), (907,64,0,70,78)
    ]
    rows = []
    for z,cx,cy,w,d in profile(sections, 3):
        def point(a):
            u, v = sin(a), cos(a)
            front, back = max(v,0), max(-v,0)
            lateral = u
            # Tendon of Achilles, paired gastrocnemius bellies, tibia ridge.
            r = 2.15*bell(z, 218, 54)*bell(u, 0, .29)*back
            r += ((4 if girl else 5.3)*bell(z, 342, 58)*bell(lateral, -.42, .49)
                  + 3.8*bell(z, 374, 50)*bell(lateral, .43, .44))*back
            r += 1.85*bell(z, 338, 92)*bell(lateral, .1, .17)*front
            r -= 1.35*bell(z, 312, 95)*bell(lateral, -.27, .38)*front
            r += 2.25*bell(z, 406, 24)*bell(lateral, .95, .14)
            # Patella, inferior notch, tibial tubercle and medial condyle.
            r += front*(7.4*bell(z, 486, 22)*bell(u, 0, .445)
                       +2.6*bell(z, 448, 12)*bell(u, .02, .27)
                       -1.6*bell(z, 459, 6)*bell(u, 0, .36)
                       -1.35*bell(z, 510, 6)*bell(u, 0, .42))
            r += 2.3*bell(z, 486, 19)*bell(lateral, -.89, .15)
            r += 3.05*bell(z, 530, 25)*bell(lateral, -.57, .32)*front
            r -= (3.65*bell(z, 467, 23)+1.1*bell(z, 465+5*u, 5))*back**3
            if not girl:
                r += 2.2*bell(z, 339, 90) + 1.1*bell(z, 515, 56)
            return (cx+(w+r)*u, cy-(d+r)*v, z)
        rows.append(obj.circle(40, point))
    for a,b in zip(rows, rows[1:]):
        obj.bridge(a,b)
    obj.faces.extend((rows[0][::-1], rows[-1]))
    return obj.finish()


class Arm(Form):
    """Palm loops use index zero on the thumb side and 18 on the ulnar side."""
    def __init__(self, skin, side, girl):
        super().__init__('Arm and hand', skin, side)
        self.girl = girl
        self.plates = []

    def locate(self, p):
        x, y, z = p
        # The back of the hand turns gently forwards as the fingers relax.
        rotation = (.22+.036*self.side)*clamp((940-z)/172.)
        centre = 242-.095*(z-750)
        xx, yy = x-centre, y+9.
        x = centre+xx*cos(rotation)+yy*sin(rotation)
        y = -9.-xx*sin(rotation)+yy*cos(rotation)
        if self.girl:
            k = clamp((1155.-z)/310.)
            x += (.075*k)*(centre-x)
            y *= 1.-.074*k
            z += 9.*clamp((846-z)/172.)
        return super().locate((x,y,z))

    def palm(self):
        rings = []
        # A shallow arch across the metacarpals. Each finger has four dorsal
        # and four palmar edges, and shares its web with its neighbours.
        for level, (z, xc, yc, depth, width, square) in enumerate([
            (738,244,-10,12.9,40,.99), (749,244,-10,14.6,40,.9),
            (758,243,-10,15.8,39,.80), (770,242,-9,16.8,37,.58),
            (781,241,-8,17.7,35,.39), (792,240,-6,18.3,32,.25),
            (800,239,-4,18.2,30,.11), (809,239,-2,18.5,28,.06),
            (817,238,-1,19.6,27,0), (824,237,0,20.6,27.1,0),
        ]):
            def palm_point(a):
                i = round(a*36/tau)
                f = sin(a)
                j = min(i, 36-i)
                t = clamp((j-1)/16)
                ty = -1 if j == 0 else 1 if j == 18 else 1.82*(t-.5)
                out = (-1 if i>18 else 1)*(.72+.27*sin(t*pi)**.55) if 0<j<18 else 0
                y = yc+width*(square*ty-(1.-square)*cos(a))
                x = xc+depth*(square*out+(1.-square)*f)
                thenar = bell(y,-29,14)*bell(z,770,26)*max(0.,-f)**.5
                hypothenar = bell(y,15,13)*bell(z,766,34)*max(0.,-f)**.5
                x -= 5.*thenar + 2.*hypothenar
                x -= 2.3*max(0.,f)*bell(y,21,12)
                x += (1.8*bell(z,771,35)+1.05*bell(z,743,9))*max(0.,f)*cos(t*8*pi-pi)
                arch = (3.*bell(t,.04,.24) + 9.*t**3-2.*f)*bell(z,738,12)
                return x, y, z+arch
            ring = self.circle(36, palm_point)
            if level:
                hole = (32,33,34,35,0) if 3<=level<=5 else ()
                self.bridge(rings[-1], ring, hole)
            rings.append(ring)
        return rings

    def upper(self, prev):
        # Styloid processes and wrist flexion creases. Cross-section rotates
        # towards the elbow ridge before widening into the upper arm.
        sections = [
            (831,236,0,20.8,27), (840,235,0,21,26.8), (853,234,0,22,27),
            (881,232,0,24,28.5), (913,229,0,26.6,31.2), (951,225,0,30.8,34.9),
            (983,222,0,33.4,37), (1006,220,0,34.7,38), (1026,218,1,34,37),
            (1046,216,1,32,35.3), (1057,215,1.5,31,34.2), (1064,214,2,31,34.5),
            (1075,213,1,31.8,35.3), (1091,211,0,33.1,36.5),
            (1120,208,0,35.5,39.1), (1154,203,0,38,41.4),
            (1215,196,0,41,45), (1295,183,0,42,46), (1330,174,0,35,40),
            (1348,169,0,19,22)
        ]
        for z,x,y,w,d in profile(sections, 2):
            def point(a):
                u,v = sin(a),cos(a)
                front, back = max(0,v),max(0,-v)
                r = 2.6*bell(z,830,8)*bell(u,.46,.36)*back
                r += 1.5*bell(z,836,13)*bell(u,-.1,.57)*front
                r -= 1.1*bell(z,838,4)*max(0,-u)
                r += 1.7*bell(z,988,67)*bell(u,.42,.51)*front
                r += 1.5*bell(z,974,72)*bell(u,-.74,.33)
                r += 3.8*bell(z,1064,10)*bell(u,.06,.37)*back
                r += 2.1*bell(z,1059,11)*bell(u,-.9,.18)
                r -= 1.55*bell(z,1060+6*u,5)*front**3
                r += 2.1*bell(z,1133,42)*front**2
                if self.girl:
                    r -= 1.25*bell(z,1040,89)
                return x+(w+r)*u,y-(d+r)*v,z
            ring = self.circle(36,point)
            self.bridge(prev,ring)
            prev = ring
        self.faces.append(prev)

    def fingers(self, base):
        web = [base[0]]
        for j in (5,9,13):
            middle = (self.points[base[j]]+self.points[base[36-j]])*.5
            middle.z += .003
            web.append(len(self.points))
            self.points.append(middle)
        web.append(base[18])
        for i,(height,width,flex) in enumerate([(65,9.35,13),(72,9.25,17),
                                              (67,8.9,20),(53,7.85,23)]):
            j = 1+i*4
            prev = ([web[i]] + base[j:j+5] + [web[i+1]] +
                    [base[36-k] for k in range(j+4,j-1,-1)])
            x,y,z = 244.-i*.35,-37.3+18.2*i,[739,738,740,744][i]
            flex += self.side*1.75
            def digit(t,a,r,x=x,y=y,z=z,height=height,width=width,flex=flex,i=i):
                # Natural cascade: index finger opens, pinky rests closer
                # to the palm. Cross-sections stay perpendicular to the arc.
                bend = 1.5*sin(pi*t) - flex*(.14*t+.86*t**2.35)
                dx = 1.5*pi*cos(pi*t)-flex*(.14+2.021*t**1.35)
                dy = [-5.,-1.,1.5,3.5][i]
                outward = sin(a)
                knuckle = bell(t,.424,.055)+.75*bell(t,.706,.044)
                rr = width*r
                rr += knuckle*(.8*max(0,outward)-.5*max(0,-outward))
                pad = 1.+.055*bell(t,.886,.068) if outward<0 else 1.
                xx, yy = rr*outward*pad,-rr*cos(a)
                return (x+bend+xx, y+dy*t+yy,
                        z-height*t+(dx*xx+dy*yy)/height)
            for t,r in [
                    (.072, .994), (.155,.955), (.295,.885), (.376,.915),
                    (.399,.955), (.428,.946), (.461,.949), (.498,.91),
                    (.572,.848), (.653,.821), (.691,.846), (.713,.847),
                    (.738,.81), (.805,.798), (.875,.795), (.924,.734),
                    (.969,.535), (.994,.269), (1.,.078)]:
                ring = self.circle(12,lambda a:digit(t,a,r))
                self.bridge(ring,prev)
                prev=ring
            self.faces.append(prev[::-1])
            self.plates.append((digit, pi*.5, .955-11./height))

    def thumb(self, rings):
        # The opening is part of the palm topology, including the thenar pad.
        prev = ([rings[5][j%36] for j in range(35,38)] +
                [rings[j][1] for j in (4,3)] +
                [rings[2][j%36] for j in range(37,31,-1)] +
                [rings[j][32] for j in (3,4)] +
                [rings[5][j] for j in (32,33,34)])
        def digit(t,a,r):
            # The saddle rotates from radial abduction into slight opposition.
            dx = -34.+27.*t
            dy = -52.+55.*t
            xx,yy = sin(a)*r*10., -cos(a)*r*(10.9-2.9*bell(t,.16,.18))
            return (234.-34.*t+13.5*t*t+xx, -56.-6.9*t+yy,
                    774.-55.*t+(dx*xx+dy*yy)/55.)
        for t,r in [(.145,1.23),(.246,1.12),(.341,1.075),(.442,1.01),
                    (.53,.97),(.576,1.),(.593,1.025),(.636,.96),(.696,.895),
                    (.779,.912),(.854,.91),(.918,.834),(.962,.61),
                    (.991,.29),(1.,.11)]:
            ring = self.circle(16,lambda a:digit(t,a,r))
            self.bridge(ring,prev)
            prev=ring
        self.faces.append(prev[::-1])
        self.plates.append((digit, 0., .71))

    def build(self):
        rows = self.palm()
        self.upper(rows[-1])
        self.fingers(rows[0])
        self.thumb(rows)
        return self.finish(smooth=True)


def nail_plates(arm, skin, polish):
    """Conform each plate to its smoothed nail bed, including recessed edges."""
    mesh = skin.data
    bvh = BVHTree.FromPolygons([v.co for v in mesh.vertices],
                               [f.vertices[:] for f in mesh.polygons])
    nails = Form('Nails', polish, arm.side)
    colors = []
    for digit, angle, root in arm.plates:
        prev = []
        for t in [0., .04, .09, .135, .17, .26, .43, .62, .79, .91, .97, 1.]:
            ring = []
            for j in range(15):
                u = j/7.-1.
                s = .963-(.963-root)*(t+.042*u*u-.1*t*u*u)
                a = angle + u*(.61 if angle==0. else .74)*(.94+.07*sin(t*pi))
                center = arm.locate(digit(s,a,0.))
                normal = (arm.locate(digit(s,a,1.))-center).normalized()
                p = bvh.ray_cast(center,normal,.017)[0]
                if p is None:
                    raise RuntimeError('Nail does not meet its fingertip')
                h = .32+.17*(1-u*u)-.72*(abs(u)**12+abs(2*t-1)**20)
                ring.append(len(nails.points))
                nails.points.append(p+normal*(h*.001))
                tip = clamp((.15-.05*u*u-t)*19)
                moon = .46*clamp((t-.84-.08*u*u)*18)
                border = max(abs(u)**8,t**10)
                blush = (.96,.72,.69) if arm.girl else (.89,.63,.56)
                colors.append(tuple((a+(b-a)*max(tip,moon))*(1-border*.11)
                                    for a,b in zip(blush,(.99,.925,.85)))+(1.,))
                if prev and j:
                    nails.faces.append((prev[j-1],prev[j],ring[j],ring[j-1]))
            prev = ring
    obj=nails.finish()
    attr=obj.data.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='POINT')
    attr.data.foreach_set("color_srgb",np.array(colors,dtype=np.float32).ravel())
    return obj


def _epidermis():
    """A repeatable 24 mm patch of shallow pores and finer skin texture."""
    name = 'Hanbom-epidermis.png'
    if name in bpy.data.images:
        return bpy.data.images[name]
    rng = np.random.default_rng(19)
    n = 256
    y,x = np.indices((n,n), dtype=float)/n
    h = .12*textiles._noise(rng,x,y,77,62)+.035*rng.standard_normal((n,n))
    # Unevenly spaced follicles with a tiny raised lip. Use modulo addressing
    # for seamless pores even when a follicle falls on the image boundary.
    j,i = np.indices((11,11))-5
    for sx,sy in rng.integers(0,n,(960,2)):
        radius = rng.uniform(.8,1.65)
        d = (i*i+.74*j*j)/(radius*radius)
        h[(sy+j)%n,(sx+i)%n] += .14*np.exp(-d*.24)-rng.uniform(.27,.72)*np.exp(-d)
    dx,dy = [np.roll(h,1,axis=k)-np.roll(h,-1,axis=k) for k in (1,0)]
    normal = np.stack((dx*.37,dy*.37,np.ones_like(dx)),axis=-1)
    normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
    pixels = np.rint(127.5*(normal[::-1]+1.)).astype(np.uint8)
    with TemporaryDirectory() as folder:
        path = Path(folder)/name
        path.write_bytes(textiles._png(pixels))
        image = bpy.data.images.load(str(path))
        image.colorspace_settings.name = 'Non-Color'
        image.pack()
        image.filepath_raw = '//textures/'+name
        image.packed_files[0].filepath = image.filepath_raw
    return image


def _finish(material, nail=False):
    nt = material.node_tree
    shader = nt.nodes['Principled BSDF']
    if shader.inputs['Base Color'].is_linked:
        return
    color = nt.nodes.new('ShaderNodeVertexColor')
    color.layer_name = 'COLOR_0'
    color.location = (-450,220)
    nt.links.new(color.outputs['Color'],shader.inputs['Base Color'])
    shader.inputs['IOR'].default_value = 1.46 if nail else 1.4
    shader.inputs['Specular IOR Level'].default_value = .41 if nail else .32
    if nail:
        shader.inputs['Coat Weight'].default_value = .09
        shader.inputs['Coat Roughness'].default_value = .31
        return
    shader.inputs['Subsurface Weight'].default_value = .115
    shader.inputs['Subsurface Scale'].default_value = .0022
    shader.inputs['Subsurface Radius'].default_value = (1.,.45,.25)
    normal = nt.nodes.new('ShaderNodeNormalMap')
    normal.location = (-330,-250)
    surface = nt.nodes.new('ShaderNodeTexImage')
    surface.image = _epidermis()
    surface.location = (-675,-250)
    nt.links.new(surface.outputs['Color'],normal.inputs['Color'])
    nt.links.new(normal.outputs['Normal'],shader.inputs['Normal'])


def _gaussian(x, centre, width):
    return np.exp(-((x-centre)/width)**2)


def _hand_tone(arm, mesh, points, normals, rgb):
    # Blush and small transverse compression lines follow each phalanx in
    # its own bent coordinate system. Leave the fitted nail beds untouched.
    x,y,z = points.T
    select = z < 824
    p = points[select]
    n = normals[select]
    pigment = rgb[select]
    for digit, angle, _ in arm.plates:
        thumb = angle == 0.
        for t in ((.315,.588) if thumb else (.02,.424,.712)):
            def centre(s):
                return np.asarray(arm.locate(digit(s,angle,0.)))*1000
            q = p-centre(t)
            axis = centre(t+.04)-centre(max(0.,t-.04))
            axis /= np.linalg.norm(axis)
            along = np.sum(q*axis,axis=1)
            distance = np.linalg.norm(q-along[:,None]*axis,axis=1)
            outer = np.clip(((15. if thumb else 12.)-distance)/3.5,0,1)
            pigment += (outer*_gaussian(along,0.,7.))[:,None]*np.array([2.,-12.,-11.])
            if t < .04:
                continue
            groove = _gaussian(along,.15,.78)+.62*_gaussian(along,2.25,.75)
            pigment -= (outer*groove)[:,None]*np.array([13.,18.,15.])
            p -= n*(outer*groove*.27)[:,None]
    points[select] = p
    rgb[select] = pigment
    # Darken only the small occluded webs in the portable vertex colours.
    tree = BVHTree.FromPolygons([v.co for v in mesh.vertices],
                                [f.vertices[:] for f in mesh.polygons])
    rays = [Vector((cos(i*2.4)*sqrt(1-v*v),sin(i*2.4)*sqrt(1-v*v),v))
            for i in range(16) for v in [(i+.5)/8-1.]]
    for i in np.flatnonzero(select):
        vert = mesh.vertices[int(i)]
        o = vert.co+vert.normal*.0003
        shadow = 0.
        for ray in rays:
            facing = ray.dot(vert.normal)
            if facing>.13:
                hit = tree.ray_cast(o,ray,.017)[3]
                if hit is not None:
                    shadow += facing*(1.-hit/.017)
        rgb[i] *= 1.-min(.32,.082*shadow)


def complexion(obj, girl, arm=None):
    mesh = obj.data
    # Use the same metric 24 mm UV repeat as the broad knit sample.
    textiles._project(mesh,['Knit'])
    count = len(mesh.vertices)
    p,n = np.empty((count,3),np.float32),np.empty((count,3),np.float32)
    mesh.vertices.foreach_get('co',p.ravel())
    mesh.vertices.foreach_get('normal',n.ravel())
    p *= 1000.
    x,y,z = p.T
    x = np.abs(x)
    front = np.maximum(-n[:,1],0)
    rgb = np.tile(np.array((232.,197.,181.) if girl else (222.,180.,157.)),(count,1))
    def tint(weight, delta):
        rgb[:] += weight[:,None]*np.array(delta)
    g = _gaussian
    # Warm under direct circulation, cooler on the thin tendon surfaces.
    if arm:
        tint(g(z,1058.,23.)*(.36+.64*np.abs(n[:,1])),(1.,-16.,-13.))
        tint(g(z,826.,17.),(-3.,-8.,-7.))
        tint(g(z,742.,16.),(1.,-6.,-5.))
        tint(g(z,695.,25.),(1.,-9.,-7.))
        vessel = g(x,225.+.04*(z-965)+2*np.sin(z*.091),2.4)
        tint(g(z,921.,72.)*front*vessel,(-7.,-1.,.5))
        _hand_tone(arm,mesh,p,n,rgb)
        mesh.vertices.foreach_set('co',(p*.001).ravel())
    elif obj.name.startswith('Leg'):
        # Patella, crease, upper shin, and the pressure line above the cuff.
        tint(g(z,487.,38.)*(.35+.65*front),(-3.,-18.,-15.))
        tint(g(z,462.,5.)*(1.-front),(-6.,-10.,-8.))
        tint(g(z,352.,79.)*g(x,91.,16.)*front,(2.,3.,7.))
        tint(g(z,162.,12.),(-8.,-11.,-9.))
    else:
        # Soft contact under the chin and around the collar, including
        # the lateral planes of the sternocleidomastoid muscle.
        tint(g(z,1462.,36.)*(.58+.42*front),(-45.,-47.,-46.))
        tint(g(x,27.+.23*(z-1430.),5.)*front,(-9.,-10.,-9.))
        tint(g(x,4.,10.)*g(z,1422.,12.)*front,(4.,3.,3.))
        tint(g(z,1413.+.004*x*x,1.9)*front,(-3.,-5.,-4.))
        tint(g(z,1399.,13.),(-9.,-11.,-10.))
    tint(np.sin(x*.19+y*.04)*np.cos(z*.16)+.55*np.sin(x*.61-z*.39),(1.,1.75,1.4))
    colors = np.ones((count,4),dtype=np.float32)
    colors[:,:3] = np.clip(rgb/255.,0.,1.)
    attr = mesh.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='POINT')
    attr.data.foreach_set('color_srgb',colors.ravel())
    mesh.update()


def visible_anatomy(girl, skin, nail):
    _finish(skin)
    _finish(nail, nail=True)
    complexion(neck(skin, girl),girl)
    for side in (-1,1):
        limb = Arm(skin,side,girl)
        obj = limb.build()
        complexion(obj,girl,limb)
        nail_plates(limb,obj,nail)
        complexion(leg(skin,side,girl),girl)
