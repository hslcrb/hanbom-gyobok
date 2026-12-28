"""Small tileable tangent-space normals shared by the Blender and glTF materials.

Run apply() on the fitted pieces before binding shape keys. Physical tile sizes
are fixed on the garment, so the weave moves with the vertices during playback.
"""
from math import tau
from pathlib import Path
from tempfile import TemporaryDirectory
import struct
import zlib

import bpy
import numpy as np


# Physical repeat in mm and target RMS slope. These are artistic settings.
_SAMPLES = {
    'TR': (16*10./18, .23),   # match the 18 ends/cm 2/2 loom sample
    'Wool': (13.6, .25),
    'Silk': (6., .12),
    'Cotton': (8., .18),
    'Nylon': (6.4, .14),
    'Knit': (24., .34),
    'Jersey': (10., .23),
    'Embroidery': (10., .28),
    'Leather': (18., .16),
    'Rubber': (13., .18),
    'Suede': (9., .25),
}
_COURT = {
    'Porcelain leather': 'Leather', 'Black leather': 'Leather', 'Tumbled edge': 'Leather',
    'Flat laces': 'Cotton', 'Topstitch': 'Embroidery', 'Soft lining': 'Jersey',
    'Oat suede': 'Suede', 'Gum cupsole': 'Rubber', 'Rubber bead': 'Rubber', 'Tread': 'Rubber'
}


def _profile(material):
    if not material or not material.use_nodes:
        return None
    name = material.name
    group = name.split('.')[0]
    if group.startswith('Court · '):
        return _COURT.get(group.split(' · ')[1])
    return group if group in _SAMPLES else None


def _noise(rng, u, v, nx, ny):
    """Periodic value noise on a wrapped lattice."""
    data = rng.uniform(-1., 1., size=(ny, nx))
    x, y = nx*u, ny*v
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    tx, ty = x-i, y-j
    tx, ty = tx*tx*(3-2*tx), ty*ty*(3-2*ty)
    a = data[j%ny, i%nx]*(1-tx)+data[j%ny, (i+1)%nx]*tx
    b = data[(j+1)%ny, i%nx]*(1-tx)+data[(j+1)%ny, (i+1)%nx]*tx
    return a*(1-ty)+b*ty


def _leather(rng, u, v):
    # Soft plateaus separated by thin embossed channels. Wrap the nearest
    # two pore centres so a seam never appears at the edge of a tile.
    # Warp the channels at two scales to soften straight cell edges.
    u += .011*_noise(rng, u, v, 15, 15)+.004*_noise(rng, u, v, 39, 36)
    v += .009*_noise(rng, u, v, 17, 16)+.003*_noise(rng, u, v, 35, 39)
    n = 16
    cells = rng.uniform(.02, .98, size=(n, n, 2))
    x, y = n*u, n*v
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    distances = []
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            a, b = i+di, j+dj
            d = cells[b%n, a%n]
            distances.append(np.hypot(a+d[:,:,0]-x, b+d[:,:,1]-y))
    first, second = np.partition(distances, 1, axis=0)[:2]
    channels = np.exp(-((second-first)/.135)**2)
    return -(.54+.34*_noise(rng, u, v, 10, 10))*channels-.55*first


def _woven(group, u, v):
    # Each crossing has one continuous top yarn and a crimped lower yarn.
    # A two-pick float with a one-end shift forms the diagonal of 2/2 twill.
    n = 20 if group == 'Silk' else 16
    x, y = n*u, n*v
    i, j = np.rint(x), np.rint(y)
    if group in ('TR', 'Wool'):
        warp = np.tanh(2.2*np.sin((y-i+.5)*tau/4))
        weft = np.tanh(2.2*np.sin((x-j-.5)*tau/4))
    elif group == 'Silk':
        # Five-harness satin with a two-end step.
        warp = np.tanh(3*(.76-np.cos(tau*(y-2*i)/5)))
        weft = np.tanh(3*(np.cos(tau*(x-3*j)/5)-.76))
    else:
        warp = np.cos((y-i)*tau*.5)
        weft = -np.cos((x-j)*tau*.5)
    a = warp*.6-5*(x-i)**2+.04*np.sin(tau*(3*x+y))
    b = weft*.6-5*(y-j)**2+.04*np.sin(tau*(3*y-x))
    weave = np.maximum(a, b)
    if group == 'Nylon':
        # Slightly heavier paired filaments at even intervals.
        weave += .16*(np.cos(tau*u*2)**12+np.cos(tau*v*2)**12)
    elif group == 'Cotton':
        weave += .09*np.cos(tau*y)
    return weave


def _knitted(u, v):
    # Mirrored, overlapping legs of the V lean out of the previous stitch.
    # The thin angled ridges within each leg indicate the twist of the yarn.
    x, y = 8*u, 12*v
    dx = np.abs(x-np.rint(x))
    height = np.full_like(x, -1.2)
    for row in (-1, 0, 1):
        dy = y-np.floor(y)+row
        centre = .23+.19*(dy-.5)
        edge = ((dx-centre)/.19)**2+((dy-.5)/.76)**4
        twist = .08*np.cos(tau*(dx*6-dy*1.8))
        height = np.maximum(height, .87-.92*edge+twist)
    return height+.18*np.cos(tau*x)


def _normal_pixels(group):
    """Generate a periodic height field, differentiate it and encode OpenGL XYZ."""
    size = 192 if group in ('Knit', 'TR', 'Leather') else 128
    rng = np.random.default_rng(zlib.crc32(group.encode()))
    v, u = (np.indices((size, size), dtype=float)+.5)/size
    u += .004*_noise(rng, u, v, 6, 9)
    v += .004*_noise(rng, u, v, 8, 7)
    fine = _noise(rng, u, v, 80, 80)
    if group == 'Leather':
        height = _leather(rng, u, v)+.18*fine
    elif group == 'Suede':
        height = _noise(rng, u, v, 82, 33)+.55*fine
    elif group == 'Rubber':
        height = _noise(rng, u, v, 38, 38)+.68*fine
    elif group in ('Knit', 'Jersey'):
        height = _knitted(u, v)+.11*fine
    elif group == 'Embroidery':
        height = np.cos(tau*(u*24+v*9))+.2*np.sin(tau*(v*48-u*6))+.16*fine
    else:
        height = _woven(group, u, v)+(.24 if group == 'Wool' else .07)*fine
    dx, dy = [np.roll(height, 1, axis=k)-np.roll(height, -1, axis=k) for k in (1, 0)]
    gain = _SAMPLES[group][1]/np.sqrt(np.mean(dx*dx+dy*dy))
    normal = np.stack((dx*gain, dy*gain, np.ones_like(dx)), axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    # PNG rows begin at the top, unlike Blender UVs.
    # A two-code step in X/Y keeps the maximum angular error below one
    # degree and allows the small packed maps to compress more efficiently.
    pixels = normal[::-1]*127.5
    xy = pixels[:, :, :2]
    xy[:] = np.copysign(.5+2*np.rint((np.abs(xy)-.5)*.5), xy)
    return np.rint(127.5+pixels).astype(np.uint8)


def _png(rgb):
    # RGB8 data, no colour conversion or colour profile chunks.
    def chunk(kind, contents):
        return (struct.pack('>I', len(contents))+kind+contents+
                struct.pack('>I', zlib.crc32(kind+contents)))
    h, w, _ = rgb.shape
    header = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    scanlines = b''.join(b'\x00'+row.tobytes() for row in rgb)
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR', header)+
            chunk(b'IDAT', zlib.compress(scanlines, 9))+chunk(b'IEND', b''))


def _normal_image(group):
    name = 'Hanbom-'+group+'-normal.png'
    if name in bpy.data.images:
        return bpy.data.images[name]
    with TemporaryDirectory() as folder:
        path = Path(folder)/name
        path.write_bytes(_png(_normal_pixels(group)))
        image = bpy.data.images.load(str(path))
        image.colorspace_settings.name = 'Non-Color'
        image.pack()
        image.filepath_raw = '//textures/'+name
        image.packed_files[0].filepath = image.filepath_raw
    return image


def _connect(material, group):
    nt = material.node_tree
    shader = nt.nodes.get('Principled BSDF')
    if not shader or shader.inputs['Normal'].is_linked:
        return
    texture = nt.nodes.new('ShaderNodeTexImage')
    texture.name = 'Woven surface'
    texture.image = _normal_image(group)
    texture.location = (-680, -300)
    texture.extension = 'REPEAT'
    normal = nt.nodes.new('ShaderNodeNormalMap')
    normal.location = (-340, -300)
    normal.space = 'TANGENT'
    nt.links.new(texture.outputs['Color'], normal.inputs['Color'])
    nt.links.new(normal.outputs['Normal'], shader.inputs['Normal'])


def _project(mesh, profiles):
    """Project in metres, preferring vertical grain on upright panels."""
    if mesh.uv_layers or not len(mesh.loops):
        return
    vertices = np.empty(len(mesh.vertices)*3, dtype=np.float32)
    normals = np.empty(len(mesh.polygons)*3, dtype=np.float32)
    counts = np.empty(len(mesh.polygons), dtype=np.int32)
    material = np.empty_like(counts)
    indices = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.vertices.foreach_get('co', vertices)
    mesh.polygons.foreach_get('normal', normals)
    mesh.polygons.foreach_get('loop_total', counts)
    mesh.polygons.foreach_get('material_index', material)
    mesh.loops.foreach_get('vertex_index', indices)
    x, y, z = vertices.reshape((-1, 3))[indices].T
    normals = normals.reshape((-1, 3))
    axis = np.argmax(np.abs(normals), axis=1)
    direction = np.where(normals[np.arange(len(axis)), axis] < 0, -1., 1.)
    axis, direction = np.repeat(axis, counts), np.repeat(direction, counts)
    u = np.where(axis == 0, y, np.where(axis == 1, -x, x))*direction
    v = np.where(axis == 2, y, z)
    # Smaller loops for the finer cotton yarn used in socks.
    repeats = np.array([1000./_SAMPLES[key][0] if key else 1. for key in profiles])
    if mesh.name.startswith('Sock'):
        repeats *= 1.75
    uv = np.column_stack((u, v))*np.repeat(repeats[material], counts)[:, None]
    layer = mesh.uv_layers.new(name='Surface', do_init=False)
    layer.data.foreach_set('uv', uv.astype(np.float32).ravel())
    mesh.update()


def apply(items):
    """Bind once per shared material. Preserve badge and other pre-existing UVs."""
    for item in items:
        if item.type != 'MESH':
            continue
        mesh = item.data
        profiles = [_profile(m) for m in mesh.materials]
        if not any(profiles):
            continue
        _project(mesh, profiles)
        for material, profile in zip(mesh.materials, profiles):
            if profile:
                _connect(material, profile)
