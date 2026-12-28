"""Anatomy and pattern pieces. Profiles are measured in millimetres, floor up."""
from math import pi, sin, cos, exp
import bpy
import anatomy

def material(name, color, rough=.61):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    rgb = tuple(((n/255 + .055)/1.055)**2.4 for n in bytes.fromhex(color))
    mat.diffuse_color = (*rgb, 1.)
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = mat.diffuse_color
    bsdf.inputs['Roughness'].default_value = rough
    if name.startswith('Skin'):
        bsdf.inputs['Subsurface Weight'].default_value = .05
        bsdf.inputs['Subsurface Scale'].default_value = .006
    if name.startswith(('Cotton', 'Wool', 'Knit')):
        bsdf.inputs['Sheen Weight'].default_value = .11
    return mat

def grid(name, mat, rows, closed=True, cap=False):
    n, m = len(rows[0]), len(rows)
    v = [(x*.001, y*.001, z*.001) for row in rows for x,y,z in row]
    faces = []
    for j in range(m-1):
        for i in range(n - (not closed)):
            a = j*n+i
            b = j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    if cap:
        faces += [tuple(reversed(range(n))), tuple(range(n*(m-1), n*m))]
    data = bpy.data.meshes.new(name)
    data.from_pydata(v, [], faces)
    data.materials.append(mat)
    for f in data.polygons:
        f.use_smooth = len(f.vertices)==4
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return obj

def samples(points, count):
    for i in range(len(points)-1):
        a,b,c,d = points[max(0,i-1)],points[i],points[i+1],points[min(i+2,len(points)-1)]
        for j in range(count):
            t=j/count
            yield tuple(q+.5*t*(r-p+t*(2*p-5*q+4*r-s+t*(3*(q-r)+s-p))) for p,q,r,s in zip(a,b,c,d))
    yield points[-1]

def tube(name, mat, profile, sign=1, n=24, step=3, cap=True):
    return grid(name, mat, [[(x*sign+w*sin(t*2*pi/n), y-d*cos(t*2*pi/n),z)
            for t in range(n)] for z,x,y,w,d in samples(profile,step)],cap=cap)

def body(girl):
    skin = material('Skin.Peach' if girl else 'Skin.Honey','f6ceb4' if girl else 'efbe9f',.54)
    nail = material('Nails.Rose','f4bdaf' if girl else 'e3af98',.39)

    base = material('Cotton.Underlayer','434758')
    anatomy.visible_anatomy(girl,skin,nail)
    tube('Body core',base,[(855,0,0,130,81),(900,0,0,145,94),(1000,0,0,125,88),
            (1090,0,0,126 if girl else 142,85),(1215,0,0,151 if girl else 162,92),
            (1300,0,0,155 if girl else 165,81),(1345,0,0,140,66),(1363,0,0,44,42)],n=40)
    for side in [-1,1]:
        tube('Safety shorts',base,[(812,68,0,72,80),(840,67,0,74,84),(859,65,0,77,86),
                                    (927,64,0,77,87)],side)

def skirt():
    wool = material('Wool.Camel','c19f89',.8)
    thread = material('Stitch.Hem','a68470')
    # Two inverted pleats each side of the centre panel. Insert a return fold under each blade.
    pattern = [(0,0,0),(.17,0,0),(.315,0,0),(.39,0,0),(.407,2,0),(.412,1,0),
          (.414,-4,0),(.30,-11,0),(.329,-14,0),(.468,-7,0),(.54,-2,0),
          (.69,0,0),(.815,1,0),(.825,0,0),(.827,-3,0),(.735,-9,0),
          (.754,-12,0),(.888,-6,0),(.98,0,0),(1.16,0,0),(1.36,0,0),(pi/2,0,0)]
    def ring(z,w,d,offset=0):
        row = []
        flare = min(1,max(0,(846-z)/270))
        for q in range(4):
            for angle,dr,_ in (pattern[:-1] if q%2==0 else pattern[:0:-1]):
                a = (q+1)*pi/2-angle if q%2 else q*pi/2+angle
                r = offset+dr*(.20+.80*flare)+flare*(.9*cos(17*a)+1.7*sin(10*a+.9*flare))
                row.append(((w+r)*sin(a),-(d+r)*cos(a),z+flare*(1.45*sin(a*7)+1.8*sin(a*4))))
        return row
    rows=[ring(*p) for p in samples([(557,208,152),(559,209,153),(573,208,152),
             (697,192,137),(821,180,126),(906,173,121),(984,154,112),(1025,145,109)],4)]
    grid('Pleats',wool,rows)
    grid('Hem lining',wool,[ring(574,204,149),ring(558,205,150),ring(557,208,152)])
    grid('Hem topstitch',thread,[ring(z,208.7,152.8) for z in (569,570)])
    tube('Skirt band',wool,[(990,0,0,155,114),(1019,0,0,150,112),(1026,0,0,148,111)],n=64,cap=False)

def pants(style):
    sport = style != 'trousers'
    mat = material('Nylon.Ink','1c1e2d',.6) if sport else material('Wool.Camel','c19f89',.8)
    line = material('Jersey.Tape','e8e8eb')
    seam = material('Stitch.Inseam','292b3e' if sport else 'af8c79')
    if style=='shorts':
        p=[(535,92,0,86,90),(540,92,0,87,91),(595,91,0,86,92),(705,89,0,86,96)]
    elif sport:
        p=[(99,94,0,53,62),(113,94,0,54,62),(128,94,0,53,62),(145,94,0,64,68),
           (160,94,0,61,65),(207,94,0,62,67),(395,90,3,65,70),(480,89,-4,69,73),
           (519,89,-5,71,75),(620,88,0,76,84),(701,87,0,82,93)]
    else:
        p=[(85,94,1,66,76),(89,94,1,67,77),(134,94,3,66,71),(151,94,2,68,74),
           (178,94,3,64,69),(325,93,4,62,67),(443,89,1,61,68),(482,88,-5,63,69),
           (545,86,-3,66,76),(685,85,0,78,89)]
    p += [(760,83,0,86,101),(805,79,0,90,116),(858,73,0,96,116),
          (920,71,0,99,118),(984,70,0,89,108),(1020,68,0,87,106)]
    # Bring two individual leg patterns into a shared upper seat surface.
    for s in (-1,1):
        def pt(section,t,delta=0):
            z,x,y,w,d=section
            r=delta
            if not sport:
                r+=3.2*exp(-(sin(t)*12)**2)
            wrinkle=(exp(-((z-146)/50)**2)*3.9 + exp(-((z-477)/63)**2)*2.1+
                    exp(-((z-796)/70)**2)*1.7)
            r+= wrinkle*sin(.123*z+3.4*sin(t)+1.2*s)*(.45+.55*cos(2*t))
            r+= (1.4 if sport else .65)*sin(13*t+z*.008)
            f=min(1,max(0,(z-740)/94))
            # Open the inner leg seam to a half ellipse above the crotch.
            u=(s*t+pi/2)%(2*pi)
            x0=(1-f)*(x*s+(w+r)*sin(t))+f*s*(x+w+r)*sin(u*.5)
            yp=-(d+r)*((1-f)*cos(t)+f*cos(u*.5))
            return (x0,y+yp,z)
        prof=list(samples(p,4))
        angles=[s*(i*2*pi/50-pi/2+.0005) for i in range(50)]
        angles.append(s*(3*pi/2-.0005))
        grid('Leg panel',mat,[[pt(k,t) for t in angles[::s]] for k in prof])
        for angle in ([-.22,0,.22] if sport else [0]):
            span=.061 if sport else .015
            grid('Side tape' if sport else 'Pressed seam',line if sport else seam,
              [[pt(k,t+s*(pi/2+angle),1.1) for t in (-span,0,span)] for k in prof],False)
        grid('Folded cuff',mat,[[pt(k,i*pi/24,1) for i in range(48)] for k in prof[:5]])
    tube('Waistband',mat,[(977,0,0,163,117),(990,0,0,162,116),(1025,0,0,156,112)],n=64,cap=False)
