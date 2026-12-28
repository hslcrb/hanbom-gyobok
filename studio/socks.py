"""Fitted cotton socks. Model sections rotate from the calf to the sole."""
from math import cos, sin, pi, copysign, exp
import bpy
from body import material
from shoes import foot_position, foot_size


# Rear and front station (forward distance, height), half-width, lateral
# displacement, rib depth. Plantar side rides on the cushioned footbed.
# Heel is -56 mm and tip is +184 mm before grading to each student's size.
_SECTIONS = [
    (-35, 158, 26, 158, 27, 0, 0),
    (-41, 161, 31, 161, 32, 0, .14),
    (-42, 161, 32, 161, 33, 0, .24),
    (-43, 160, 33, 160, 34, 0, .3),
    (-43.5, 158, 33.5, 158, 34.5, 0, .32),
    (-43, 156, 33, 156, 34, 0, .3),
    (-43.5, 155, 33.5, 155, 34.5, 0, .4),
    (-43, 149, 33.5, 149, 34, 0, .46),
    (-42, 139, 34, 139, 34, 0, .46),
    (-42.7, 135, 35, 135, 34.5, 0, .4),
    (-42, 133, 34, 133, 34, 0, .15),
    (-43, 130, 35, 130, 34.8, 0, .15),
    (-42.5, 127, 35, 127, 34.5, 0, .14),
    (-41, 124, 35, 124, 34, 0, .12),
    (-41.5, 120, 36, 120, 34.6, 0, .12),
    (-43, 117, 37, 117, 35.3, 0, .12),
    (-42, 113, 35.5, 113, 34.2, 0, .12),
    (-41, 109, 36, 109, 34.7, 0, .12),
    (-41, 104, 37, 104, 35.1, 0, .11),
    (-41, 99, 36.5, 99, 34.5, 0, .1),
    (-42, 93, 37, 93, 34.8, 0, .09),
    (-44, 86, 39, 88, 35, 0, .06),
    (-47, 79, 42, 84, 35, .25, 0),
    (-51, 71, 46, 80, 35, .25, 0),
    (-54, 63, 51, 76, 35, .25, 0),
    (-56, 53, 57, 74, 35, 0, 0),
    (-55, 43, 64, 72, 34.5, .1, 0),
    (-51, 34, 68, 70, 34, .5, 0),
    (-43, 27, 73, 68, 33.4, 1, 0),
    (-32, 23, 78, 66, 33, 1.8, 0),
    (-18, 22, 84, 63, 33, 2, 0),
    (-3, 22, 90, 61, 32.7, 2.7, 0),
    (10, 23, 95, 59, 32.5, 3.3, 0),
    (25, 25, 101, 57, 32.8, 3.6, 0),
    (40, 27, 106, 55, 33.4, 3.4, 0),
    (59, 28, 111, 54, 35.2, 3, 0),
    (73, 26, 116, 53, 37, 2, 0),
    (90, 24, 121, 52, 38, .7, 0),
    (106, 23, 126, 51, 39, 0, 0),
    (120, 23, 132, 50, 40, -1, 0),
    (130, 23.5, 138, 49, 40, -1.7, 0),
    (139, 24, 145, 48, 39, -2.7, 0),
    (147, 25, 150, 47, 37.8, -3.5, 0),
    (152, 26, 153, 47, 36, -4.3, 0),
    (154, 26.4, 154, 47.6, 36, -4.8, 0),
    (156, 27, 156, 47, 35, -5.4, 0),
    (162, 28, 162, 46.4, 32, -6.8, 0),
    (168, 29, 168, 46, 29, -9.2, 0),
    (173, 30, 173, 45, 25, -11, 0),
    (177, 31, 177, 44, 19, -12, 0),
    (181, 32, 181, 42.5, 12.5, -13, 0),
    (183, 33, 183, 41, 8, -14, 0),
    (184, 35, 184, 39.5, 3, -15, 0),
]


def _point(section, a, sign, girl):
    back, low, front, high, w, offset, rib = section
    x, y = sin(a), -cos(a)
    # Small diagonal gathers below the ribbed cuff and behind the heel.
    wave = sin(2*a+.5*sign)+.3*sin(5*a)
    fold = exp(-((high-118.)/13.)**2)
    # A light twist in the wales with a scalloped bind-off at the top.
    ripple = rib*cos(40*a + .036*(high-145.))
    if 134 <= high <= 159:
        ripple *= 1.25
    w += ripple
    t = (1.+y)*.5
    s = back+(front-back)*t+ripple*y
    z = low+(high-low)*t + wave*(.4+fold*1.55)*min(1., rib*9.)
    if high >= 158:
        z += .24*cos(40*a)
    # The cuff follows the calf more closely than the padded heel.
    if not girl and high > 103:
        fit = min(1., (high-103.)/31.)
        w -= 1.45*fit
        s *= 1.-.045*fit
    # Medial arch and ball of the foot. Keep the forefoot wide and flat.
    if front > 51:
        z += 5.7*exp(-((s-49.)/34.)**2)*max(0., -x)**2
        ease = min(1., max(0., (front-100.)/40.))
        x = copysign(abs(x)**(1.-.17*ease), x)
    # Small folds across the linked toe seam.
    if front > 143:
        z += .32*exp(-((s-154.)/5.)**2)*y*sin(28*a)
    return foot_position(offset+w*x, s, z, sign, girl)


def socks(girl: bool):
    yarn = material('Knit.Crew', 'f6f5f1', .82)
    cuff = material('Knit.Ribbed cuff', 'eeeee9', .84)
    heel = material('Knit.Reinforced', 'e6e5e3', .9)
    n = 120
    result = []
    for sign in (-1, 1):
        verts = [_point(section, 2*pi*j/n, sign, girl)
                 for section in _SECTIONS for j in range(n)]
        faces, ids = [], []
        for i in range(len(_SECTIONS)-1):
            for j in range(n):
                a, b = i*n+j, i*n+(j+1)%n
                faces.append((a, b, b+n, a+n)[::sign])
                if i < 10:
                    ids.append(0 if i in (4, 9) else 1)
                elif i >= 44 or (23 <= i < 31 and cos(2*pi*j/n) > .55):
                    ids.append(2)
                else:
                    ids.append(0)
        faces.append(tuple(range(len(verts)-n, len(verts)))[::sign])
        ids.append(2)
        name = 'Sock · ' + ('L' if sign > 0 else 'R')
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        for mat in [yarn, cuff, heel]:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index', ids)
        mesh.polygons.foreach_set('use_smooth', [True]*len(faces))
        mesh.update()
        sock = bpy.data.objects.new(name, mesh)
        sock['foot_length_mm'] = foot_size(girl)
        bpy.context.collection.objects.link(sock)
        result.append(sock)
    return result
