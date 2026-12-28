"""Wind response in rest space. Simulate three coupled, damped modes at 240 Hz.
Bake into editable Blender shape keys, and reuse the samples in the browser.
"""
from math import sin, cos, atan2, pi

FPS = 24
LENGTH = 8*FPS

def solve(stiffness, drag, coupling):
    x, v = [0.]*3, [0.]*3
    frames = []
    dt = 1/(FPS*10)
    for i in range(-LENGTH*20,LENGTH*10+1):
        t = 2*pi*i/(LENGTH*10)
        gust = .6*sin(t)+.35*sin(3*t+1)+.19*sin(5*t+.35)+.13*sin(9*t)
        for j in range(3):
            restoring = stiffness*((gust if j==0 else x[j-1])-x[j])
            transfer = coupling*(x[j+1]-x[j]) if j<2 else 0
            v[j] += (restoring + transfer - drag*v[j])*dt
        for j in range(3):
            x[j] += v[j]*dt
        if i>=0 and i%10==0:
            frames.append([round(y,5) for y in x])
    return frames

tracks = {'hair':solve(47,6.3,12), 'hem':solve(91,10,16), 'shirt':solve(128,13,38)}

def bind(ob, kind):
    # In local coordinates all panels share identical displacement along their joins.
    if kind=='hair':
        pin, span, amp = 1.456,.47,.070
    elif kind=='hem':
        pin, span, amp = .88,.32,.024
    else:
        pin, span, amp = 1.10,.18,.004
    if min(v.co.z for v in ob.data.vertices) >= pin:
        return
    ob['wind'] = kind
    ob.shape_key_add(name='Basis')
    keys=[ob.shape_key_add(name=kind+str(j),from_mix=False) for j in range(3)]
    for v in ob.data.vertices:
        x,y,z = v.co
        h = max(0,min((pin-z)/span,1))
        a = atan2(x,-y)
        sway = amp*h**1.55
        wave = sin(5*a-3*h)
        if kind=='hair':
            sway *= (.50 if y < .05 else 1.)*(.94+.16*sin(31*x))
        for j,k in enumerate(keys):
            # Quadratic interpolation of the wind field along each free edge.
            w = ((1-h)**2,2*h*(1-h),h*h)[j]
            d = sway*w
            k.data[v.index].co = (x+d, y+d*(.15*wave if kind=='hair' else .43*wave),
                                    z+d*(.09*cos(31*x) if kind=='hair' else .25*sin(a*3+j)))
    for j,k in enumerate(keys):
        k.slider_min, k.slider_max = -3,3
        for frame,s in enumerate(tracks[kind]):
            k.value=s[j]
            k.keyframe_insert(data_path='value',frame=frame+1)
