"""Steady, small-amplitude yarn dynamics about the fitted, gravity-loaded pose.

Each intersection has two transverse DOFs. One follows each yarn family.
Lengths in m, mass per m², tensions in N/m, bending in Nm, bed in N/m³.
The motion is solved in space and time frequencies, not sampled from a swatch.
"""
from dataclasses import dataclass
import numpy as np
from scipy import fft
from scipy.ndimage import map_coordinates

PERIOD = 8
# Wind-load harmonics (cycles per loop, pressure in Pa, initial phase).
GUST = ((1, .73, -.95), (3, .37, -.15), (5, .18, 1.15))
WORKERS = 2


@dataclass(frozen=True)
class Fabric:
    pitch: tuple  # coursewise and lengthwise pitch in mm
    mass: float
    tension: tuple
    bending: float
    bed: float
    grip: float
    weave: str


# Estimated effective properties, not laboratory measurements. Leather.White
# models the textile backing bonded to the heavier PU face.
MATERIALS = {
    'TR': Fabric((10/18, 10/18), .39, (3.2, 2.6), 3.8e-5, 142, 6500, 'twill'),
    'Wool': Fabric((.85, .85), .31, (2.6, 2.2), 3.2e-5, 124, 5900, 'twill'),
    'Cotton': Fabric((.5, .5), .14, (2., 1.7), 9e-6, 98, 5500, 'plain'),
    'Nylon': Fabric((.4, .4), .16, (1.45, 1.25), 7e-6, 105, 4800, 'plain'),
    'Silk': Fabric((.3, .3), .11, (.95, .7), 4.5e-6, 90, 4400, 'satin'),
    'Knit': Fabric((3., 2.), .32, (1.6, 1.05), 1.6e-5, 136, 4000, 'loop'),
    'Crew': Fabric((1.71, 1.14), .21, (3.4, 2.6), 1.2e-5, 6100, 8500, 'loop'),
    'Jersey': Fabric((1.25, .833), .18, (1.1, .9), 8e-6, 86, 3900, 'loop'),
    'Leather': Fabric((.7, .7), .54, (4.7, 4.1), 8e-5, 225, 10000, 'plain'),
}


def basis(family, kind, row, col):
    """Exposed load fraction at each cell of the weave repeat."""
    if family == 'satin':
        face = (row-2*col) % 5 != 0
    elif family == 'loop':
        face = col % 2 == 0
    elif family == 'twill':
        face = (row-col) % 4 < 2
    else:
        face = (row-col) % 2 == 0
    return np.where(face, .78, .22).astype('f') if kind == 0 else np.where(face, .22, .78).astype('f')


def solve(load, fabric, step, omega, wrap, bed):
    """Diagonalise each chain's finite differences and solve each coupled pair.

    Axis 0 is free at the hem, supported at the shoulder/waist (DCT-IV).
    Axis 1 is periodic on wrapped panels and Neumann on open pieces.
    load, returned fields are complex phasors, shape [2, rows, cols].
    """
    _, ny, nx = load.shape
    dx, dy = step
    # Eigenvalues of -D². Bending uses (-D²)², i.e. curvature energy.
    x = np.arange(nx, dtype='f') * (np.pi / nx) * (1 if wrap else .5)
    y = (np.arange(ny, dtype='f') + .5) * (np.pi / (2*ny))
    lx = ((2/dx)*np.sin(x))**2
    ly = ((2/dy)*np.sin(y))**2
    tx, ty = fabric.tension
    kx = tx*lx + fabric.bending*lx*lx
    ky = ty*ly + fabric.bending*ly*ly
    # Static contact holds the two yarns together. A Kelvin-Voigt term
    # damps their relative slip. The knitted lattice models course tension
    # and the much softer chain of intermeshed loops along each wale.
    link = fabric.grip * (1 + 1j*omega*(.016 if fabric.weave == 'loop' else .009))
    damping = .81 * np.sqrt(fabric.mass*bed)
    dyn = (bed - fabric.mass*omega**2 + 1j*omega*damping) * .5
    a = kx[None, :] + np.complex64(dyn + link)
    b = ky[:, None] + np.complex64(dyn + link)
    link = np.complex64(link)
    with fft.set_workers(WORKERS):
        freq = fft.dct(load, type=4, axis=1, norm='ortho', overwrite_x=True)
        if wrap:
            freq = fft.fft(freq, axis=2, norm='ortho', overwrite_x=True)
        else:
            freq = fft.dct(freq, type=2, axis=2, norm='ortho', overwrite_x=True)
        # Avoid subtracting two large, nearly equal stiffness products.
        det = (a-link)*b + link*(b-link)
        p = (b*freq[0] + link*freq[1])/det
        freq[1] = (a*freq[1] + link*freq[0])/det
        freq[0] = p
        if wrap:
            freq = fft.ifft(freq, axis=2, norm='ortho', overwrite_x=True)
        else:
            freq = fft.idct(freq, type=2, axis=2, norm='ortho', overwrite_x=True)
        return fft.idct(freq, type=4, axis=1, norm='ortho', overwrite_x=True)


def arc(p, axis):
    seg = np.linalg.norm(np.diff(p, axis=axis), axis=-1).mean(axis=1-axis)
    return np.r_[0., np.maximum(seg, 1e-7).cumsum(dtype=np.float64)]


def panel(grid, material, wrap, bed_scale, measure=False):
    """Fit yarn stations by mean edge arclength. Transfer both families to
    garment vertices and keep slip/travel measurements at full resolution.
    """
    fabric = MATERIALS[material]
    p = np.concatenate((grid,grid[:,:1]),axis=1) if wrap else grid
    u,v = arc(p, 1), arc(p, 0)
    nx,ny = [fft.next_fast_len(max(3, round(1000*s[-1]/pitch)))
             for s,pitch in zip((u,v),fabric.pitch)]
    dx,dy = u[-1]/nx, v[-1]/ny
    u,v = u/dx, v/dy
    # A station sits at the centre of its pitch, not on the seam line.
    px = np.interp(np.arange(nx)+.5, u, np.arange(len(u))).astype('f')
    py = np.interp(np.arange(ny)+.5, v, np.arange(len(v))).astype('f')
    coords = np.array(np.broadcast_arrays(py[:,None],px[None,:]),dtype='f')
    def sample(field):
        return map_coordinates(field, coords, order=1, mode='nearest')

    # Smooth air loads use the actual folded/pleated model surface.
    x,y,z = p.transpose(2,0,1)
    dv,du = np.gradient(p,axis=(0,1))
    n = np.cross(du,dv)
    n /= np.maximum(np.linalg.norm(n,axis=-1,keepdims=True), 1.e-12)
    if wrap:
        n[:,0] = n[:,-1] = .5*(n[:,0]+n[:,-1])
    pressure = sample(.33+.67*np.abs(n[...,0]+.28*n[...,1]))
    phase = sample(3.6*x + 4.1*y - 2.4*z)
    row, col = np.ogrid[:ny,:nx]
    fraction = basis(fabric.weave, 0, row, col)
    bed = fabric.bed*bed_scale
    # Scalar deflection follows the oblique pressure direction at the fitted
    # surface. Keep a common frame at the seam, even on a sharp pleat.
    direction = np.stack([np.ones_like(x),.25+.23*np.sin(28*x+13*z),
                          .10*np.cos(17*x-10*y)],axis=-1)
    if wrap:
        direction = direction[:,:-1]
        u = u[:-1]
    corners = np.array(np.broadcast_arrays(v[:,None]-.5, u[None,:]-.5))
    fields, traces = [], []
    slip2 = travel2 = 0.
    for freq,amp,offset in GUST:
        ph = phase*(.42+.21*freq) + offset + freq*.79
        base = (pressure * amp) * (np.cos(ph)+1j*np.sin(ph))
        load = np.stack((base*fraction,base*(1-fraction))).astype('F',copy=False)
        ax,ay = solve(load, fabric, (dx,dy), freq*2*np.pi/PERIOD, wrap, bed)
        travel = (ax+ay)*.5
        slip2 += float(np.mean(np.abs(ax-ay)**2))*.5
        travel2 += float(np.mean(np.abs(travel)**2))*.5
        # Average the two families for rendering at cloth resolution. Preserve
        # the individual yarn solutions in an inspection window of this panel.
        if measure:
            i,j = int(ny*.19),nx//2
            i,j = min(i,ny-12), min(j,nx-12)
            traces.append(np.stack([a[i:i+12,j:j+12] for a in (ax,ay)]))
        if wrap:
            travel = np.concatenate([travel[:,-1:],travel,travel[:,:1]],axis=1)
        response = map_coordinates(travel, corners + np.array([0,int(wrap)])[:,None,None],
                                   order=1,mode='nearest')
        # Enforce the exact supported edge at the panel boundary.
        response[-1] = 0
        fields.extend([direction*response.real[...,None],-direction*response.imag[...,None]])
    result = np.stack(fields).astype('f')
    assert np.isfinite(result).all()
    report = dict(material=material, weave=fabric.weave, rows=ny, cols=nx,
                  pitchMM=[round(float(d*1000),5) for d in (dx,dy)],
                  rmsMM=round(travel2**.5*1000,6), slipMicron=round(slip2**.5*1.e6,5))
    if traces:
        # signed micrometre coefficients of actual crossing motions
        a = np.stack(traces)
        report['probe'] = dict(first=[i,j], um=np.rint(
            np.stack([a.real,-a.imag],axis=1)*1.e6).astype(int).tolist())
    return result,report
