"""Low-profile court shoes. The last and section offsets here use millimetres.

Local X points to the outside of each foot, Y to the toes. The medial and
lateral quarters share the same underlying last as the eyestays and stripes.
"""
from copy import copy

import bpy
from math import cos, sin, sqrt, pi, radians, copysign
from mathutils import Vector


def _material(name, rgb, roughness):
    name = "Court · " + name
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        color = tuple(((n / 255 + .055) / 1.055)**2.4 for n in bytes.fromhex(rgb)) + (1.,)
        mat.diffuse_color = color
        node = mat.node_tree.nodes.get("Principled BSDF")
        node.inputs["Base Color"].default_value = color
        node.inputs["Roughness"].default_value = roughness
    return mat


def _steps(n):
    return [i / n for i in range(n + 1)]


def _interp(table, s):
    for a, b in zip(table, table[1:]):
        if s <= b[0]:
            t = max(0., (s-a[0])/(b[0]-a[0]))
            return tuple(x + t*(y-x) for x, y in zip(a[1:], b[1:]))
    return tuple(table[-1][1:])


# Stations: forward distance, lateral displacement, half-width, crown, spring.
_LAST = [
    (-65, 0, 0, 59, 3), (-64, 0, 9, 69, 3), (-62, 0, 16, 77, 2.5),
    (-59, 0, 23, 87, 2), (-55, 0, 29, 91, 1.5), (-50, 0, 34, 92, 1),
    (-43, 0, 38, 89, .5), (-34, 0, 41, 83, 0), (-24, 0, 42.5, 78, 0),
    (-12, 0, 43, 75, 0), (0, 0, 43, 74, 0), (12, 1, 42, 75, 0),
    (22, 1.5, 41, 79, 0), (31, 2, 40, 86, 0), (38, 2.5, 39.5, 92, 0),
    (44, 3, 39, 93, 0), (52, 3.5, 39, 90, 0), (62, 4, 39, 85, 0),
    (74, 4, 40, 80, 0), (87, 3, 42, 74, 0), (99, 2, 44, 69, 0),
    (111, 1, 45.5, 64.5, 0), (123, -.5, 46.5, 61, .2),
    (135, -1.5, 46.5, 58, .5), (146, -2.8, 45, 55.5, 1),
    (157, -4.3, 43, 54, 2), (166, -6, 40.5, 53, 3),
    (174, -7, 37, 52, 4.3), (181, -8, 33, 50.5, 5.8),
    (187, -9, 28.5, 49, 7.3), (192, -10, 23, 47, 9),
    (196, -11, 17, 43, 10), (198, -11, 12, 37, 11),
    (199, -11, 8, 33, 11.5), (200, -11, 0, 32, 12)
]


def _upper(s, angle, extra=0.):
    """Local surface from the centre of the vamp (0) to the sole (±pi/2)."""
    cx, w, crown, spring = _interp(_LAST, s)
    t = abs(angle)
    side = copysign(1., angle)
    heel = min(1., max(0., (50.-s)/35.))
    opening = min(.92*w, 35.*sqrt(max(0., 1.-((s+9.)/48.)**2)))
    x = opening + (max(w-2.4, 0.)-opening)*sin(t)**.93
    # The heel is padded and upright; progressively round off the toe box.
    z = 19. + spring + (crown-19.-spring) * max(0., cos(t))**(.8-.19*heel)
    # Both ends taper into the cupsole; shorten the toe and heel independently.
    inset = 4.3*max(0., (-s-33.)/32.)**2 - 3.8*max(0., (s-165.)/35.)**2
    return Vector((cx+side*(x+min(1., w/10.)*extra*sin(t)), s+inset, z+extra*cos(t)))


class _Shoe:
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.materials = []
        self.ids = []
        self.smooth = []

    def patch(self, mat, rows, reverse=False, smooth=True, loop=False, cap=False):
        """Rows of section samples, quads between adjacent sections."""
        if mat not in self.materials:
            self.materials.append(mat)
        idx = self.materials.index(mat)
        def face(f):
            self.faces.append(f[::-1] if reverse else f)
            self.ids.append(idx)
            self.smooth.append(smooth)
        n = len(rows[0])
        first = len(self.vertices)
        for i, row in enumerate(rows):
            k = len(self.vertices)
            self.vertices.extend(row)
            if not i:
                continue
            for j in range(n if loop else n - 1):
                h = (j+1)%n
                face((k-n+j, k-n+h, k+h, k+j))
        if cap:
            face(tuple(reversed(range(first, first+n))))
            face(tuple(range(k, k+n)))

    def cord(self, mat, points, wide, thick=None, sides=5, up=(0, 0, 1)):
        thick = wide if thick is None else thick
        rows = []
        for i, point in enumerate(points):
            along = (points[min(i+1, len(points)-1)]-points[max(0, i-1)]).normalized()
            lateral = Vector(up).cross(along).normalized()
            normal = along.cross(lateral)
            rows.append([point + wide*lateral*cos(2*pi*j/sides) +
                         thick*normal*sin(2*pi*j/sides) for j in range(sides)])
        self.patch(mat, rows, loop=True)

    def labeled(self, sign, tongue, black, rim):
        # Retain readable lettering on both shoes, following the label and cupsole.
        # The small paths are defined in the plane of each panel.
        marked = copy(self)
        for attr in ('vertices', 'faces', 'materials', 'ids', 'smooth'):
            setattr(marked, attr, getattr(self, attr).copy())

        def tag(x, y):
            return tongue(36.-1.78*y, sign*x/26., 1.05)

        def wall(x, y):
            s = -23.-sign*x*1.4
            cx, w, _, _ = _interp(_LAST, s)
            return Vector((cx+w+.17-.029*y, s, 9.+y*1.5))

        strokes = []
        for start, cap in [(-12.5, 4.), (-7.4, 6.), (-.15, 6.), (4.95, 4.)]:
            strokes.append([(start+2+1.58*cos(pi*t/8), 2+1.58*sin(pi*t/8))
                            for t in range(17)])
            strokes.append([(start+3.75, 0), (start+3.75, cap)])
        strokes += [[(-1.9, 0), (-1.9, 4.)], [(-1.9, 4.6), (-1.9, 6.)],
                    [(13.1, 3.), (12.8, 3.46), (12.1, 3.68), (11.18, 3.65),
                     (10.6, 3.36), (10.4, 2.98), (10.52, 2.48), (11.16, 2.19),
                     (12.6, 1.91), (13.0, 1.61), (13.12, 1.12), (12.87, .68),
                     (12.32, .38), (11.46, .33), (10.65, .6), (10.25, 1.18)]]
        for stroke in strokes:
            marked.cord(black, [tag(x, y) for x, y in stroke], .55, .31, 5, (0, 1, 1))
            marked.cord(rim, [wall(x, y) for x, y in stroke], .76, .48, 5, (1, 0, 0))
        return marked

    def create(self, sign, girl):
        # A natural, slight turn outwards about the ankle.
        theta = radians(5.5)
        scale = .968 if girl else 1.
        verts = [(sign*(94.+scale*(x*cos(theta)+s*sin(theta)))*.001,
                  scale*(x*sin(theta)-s*cos(theta))*.001, z*.001)
                 for x, s, z in self.vertices]
        name = "VL Court · " + ("L" if sign > 0 else "R")
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], [f[::-1] for f in self.faces] if sign > 0 else self.faces)
        for mat in self.materials:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set("material_index", self.ids)
        mesh.polygons.foreach_set("use_smooth", self.smooth)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj


def shoes(girl: bool):
    shoe = _Shoe()
    leather = _material("Porcelain leather", "F3F3F7", .39)
    welt = _material("Tumbled edge", "D1D0D3", .52)
    suede = _material("Oat suede", "CCC6BA", .91)
    textile = _material("Soft lining", "E3E3ED", .88)
    laces = _material("Flat laces", "FEFEFF", .81)
    thread = _material("Topstitch", "A9A6A9", .67)
    black = _material("Black leather", "19191E", .44)
    charcoal = _material("Eyelets", "43414A", .74)
    rubber = _material("Gum cupsole", "654D41", .76)
    rim = _material("Rubber bead", "72584B", .65)
    tread = _material("Tread", "503B31", .86)

    # Profile of the rubber cupsole. The undercut at the lip catches the light.
    perimeter = [(cx+side*w, s, lift) for side in [1, -1]
                 for s, cx, w, _, lift in (_LAST[:-1] if side == 1 else _LAST[:0:-1])]
    def ring(k, height):
        return [(x*k, 65+(s-65)*k**.55, height+spring) for x, s, spring in perimeter]
    shoe.patch(rubber, [ring(k, h) for k, h in [
        (.935, 1.4), (.978, 1.9), (.996, 3.), (1., 5.), (.99, 23.8),
        (.988, 24.4), (.969, 25.5), (.947, 26.), (.866, 26.)]], cap=True, loop=True)
    shoe.patch(rim, [ring(.99, 22.), ring(.996, 22.65), ring(.99, 23.)], loop=True)

    # Shallow chevron lug channels follow the toe spring on the underside.
    for s in range(-57, 190, 9):
        cx, w, _, spring = _interp(_LAST, s)
        def lug(z):
            return [(cx+w*.79*t, s+3*(i%2)+d, z+spring)
                    for d, direction in [(-3, range(7)), (3, range(6, -1, -1))]
                    for i in direction for t in [i/3.-1.]]
        shoe.patch(tread, [lug(0), lug(2.5)], smooth=False, loop=True, cap=True)

    for side in [-1, 1]:
        stations = [row[0] for row in _LAST]
        shoe.patch(leather, [[_upper(s, side*pi/2*t) for t in _steps(12)]
                             for s in stations], reverse=side < 0)
        # Curved, folded heel counter overlay and its seam.
        def heel(t, u, h):
            s = -65. + (-44.+19*t**2+65.)*u
            return _upper(s, side*t*pi/2, h)
        shoe.patch(leather, [[heel(t, u, 1.15) for t in _steps(9)]
                             for u in _steps(9)], reverse=side < 0)
        shoe.cord(welt, [heel(t, 1., 1.15) for t in _steps(16)], .68, up=(1, 0, 0))
        shoe.cord(thread, [heel(t, .91, 1.26) for t in _steps(16)], .32, up=(1, 0, 0))

        # The three panels wrap the last, meeting the underside of the eyestay.
        for i in range(3):
            def stripe(t, u, h):
                a = .48 + 1.09*t
                s = 50.+30.*i - 46.*(1.-(cos(a)/cos(.48))**.78) + 16.3*u
                return _upper(s, side*a, h)
            shoe.patch(black, [[stripe(t, u, h) for t in _steps(13)]
                               for u, h in [(0, .35), (.04, 1.3), (.96, 1.3), (1, .35)]],
                       reverse=side < 0)
            for u in (.09, .91):
                shoe.cord(charcoal, [stripe(t, u, 1.36) for t in _steps(13)], .23, sides=3,
                          up=(1, 0, 0))

        # Classic T cap: a narrow stem transitions smoothly into the toe guard.
        def toe(t, u, h):
            start, = _interp([(0., 136.), (.19, 136.), (.23, 146.), (.28, 157.),
                              (.35, 164.), (.48, 169.), (.66, 171.), (.87, 171.7),
                              (1., 171.)], t)
            s = start+(200-start)*u
            return _upper(s, side*pi/2*t, h)
        samples = [0., .1, .17, .19, .21, .23, .25, .28, .31, .35, .4, .48, .56,
                   .66, .77, .87, 1.]
        shoe.patch(suede, [[toe(t, u, 1.2) for t in samples] for u in
                           [0., .17, .32, .48, .57, .67, .75, .82, .89, .93, .96, .99, 1.]],
                   reverse=side < 0)
        shoe.cord(welt, [toe(t, 0., 1.) for t in samples], .76, up=(1, 0, 1))
        shoe.cord(thread, [toe(t, .065, 1.34) for t in samples], .29, up=(1, 0, 1))

    # Cushioning with an elliptical opening around the ankle.
    def collar(a, outward, rise):
        s = -9.+46.*sin(a)
        cx, w, crown, lift = _interp(_LAST, s)
        return Vector((cx + (35.+outward)*cos(a), s+outward*sin(a), crown+rise))
    collar_angles = [i*2*pi/40 for i in range(40)]
    shoe.patch(textile, [[collar(a, x, z) for a in collar_angles]
                         for x, z in [(6., -11.), (6., -3.), (5., 2.), (3., 4.),
                                      (0., 5.), (-3., 4.), (-5., 1.), (-6., -5.),
                                      (-5., -19.), (0., -35.)]], loop=True)
    shoe.cord(welt, [collar(a, 6.25, -5.) for a in collar_angles+[0]], .55)

    # Tongue and facing panels.
    def tongue(s, f, lift=0.):
        cx, w, crown, _ = _interp(_LAST, s)
        h, = _interp([(23, 109), (30, 106), (39, 101), (51, 94), (72, 84),
                      (90, 76), (110, 68), (125, 63), (147, 59)], s)
        return Vector((cx+f*(25.-.05*(s-30)), s + 15*max(0., (51.-s)/28.),
                       h-4*f*f+lift))
    shoe.patch(textile, [[tongue(s, 2*t-1) for t in _steps(12)]
                         for s in [23., 25., 30., 37., 41., 46., 51., 69.,
                                   80., 92., 104., 123., 130., 138., 147.]])
    shoe.cord(textile, [tongue(23., 2*t-1, -1.) for t in _steps(14)], 1.9)
    def facing(side, s, u, lift=0.):
        a = .44+.4*u
        p = _upper(s, side*a, 3.+lift)
        # Forward and rear ends roll around into the lace bed.
        if s < 43:
            p.y += (43.-s)*u*.85
        return p

    for side in [-1, 1]:
        shoe.patch(leather, [[facing(side, s, u, h) for u, h in [
            (0., -3.), (0., -.45), (.035, 0.), (.35, 0.), (.7, 0.), (.97, 0.),
            (1., -.5), (1., -3.5)]] for s in range(38, 145, 5)], reverse=side < 0)
        for u in [.12, .88]:
            shoe.cord(thread, [facing(side, s, u, .1) for s in range(39, 145, 5)], .29)
        shoe.cord(welt, [facing(side, s, 1.) for s in range(39, 145, 5)], .52)
        for i in range(6):
            s = 47.+17.*i
            shoe.patch(charcoal, [[facing(side, s+3.*r*sin(2*pi*t),
                                           .48+.20*r*cos(2*pi*t), .35)
                                   for t in _steps(10)[:-1]] for r in (1., .09)],
                       reverse=side < 0, loop=True)
        # Turn the bottom of the eyestay into a continuous rounded U.
        def fore(t, u, h):
            a = (.44+.4*u)*cos(pi*.5*t)
            d = (5.+12.*u)*sin(pi*.5*t)
            return _upper(143.+d, side*a, 3.+h)
        shoe.patch(leather, [[fore(t, u, h) for u, h in [
            (0., -3.), (0., -.45), (.035, 0.), (.35, 0.), (.7, 0.), (.97, 0.),
            (1., -.5), (1., -3.5)]] for t in _steps(9)], reverse=side < 0)
        for u in (.12, .88):
            shoe.cord(thread, [fore(t, u, .1) for t in _steps(10)], .29)
        shoe.cord(welt, [fore(t, 1., 0.) for t in _steps(10)], .52)

    # Flat tapes, with a small arch in each pass and alternating over/under.
    for i in range(6):
        for side in ([-1, 1] if i < 5 else [1]):
            s = 47.+17.*i
            a = facing(side, s, .48, 1.)
            b = facing(-side, s if i == 5 else s+17., .48, 1.)
            path = []
            for t in _steps(10):
                p = a.lerp(b, t)
                peak = tongue(p.y, (1.-2*t)*side, 3.9+side*1.55)
                p.z += (peak.z-p.z) * (1.-abs(2.*t-1.)**5)
                path.append(p)
            shoe.cord(laces, path, 4.1, 1.65, sides=8)

    # Woven tongue label.
    shoe.patch(leather, [[tongue(s, (t-.5)*1.35, .45) for t in _steps(10)]
                         for s in [24., 30., 36., 38.]])
    return [shoe.labeled(sign, tongue, black, rim).create(sign, girl) for sign in [-1, 1]]
