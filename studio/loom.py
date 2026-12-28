"""Small 2-over-2 twill sample. Run Blender in background with -P studio/loom.py.

Units inside the position solver are yarn pitches. Each weft and warp owns
its own chain of particles. At intersections, signed normal constraints
enforce the over/under pattern. Finite tangential corrections model grip.
This visual demo uses effective, uncalibrated bending and drag coefficients.
"""
from pathlib import Path
from math import pi
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SIZE, SIDES, KEYS = 18, 8, 18
PITCH = .010 / SIZE
PERIOD, FPS = 3, 24
SUBSTEPS = 5
CRIMP = .181


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-8)


def normal(sheet):
    vertical, horizontal = np.gradient(sheet,axis=(0,1))
    return unit(np.cross(horizontal, vertical))


def simulate():
    row,col = np.indices((SIZE,SIZE))
    u = col/(SIZE-1)
    v = row/(SIZE-1)
    grid = np.stack((col-(SIZE-1)*.5, np.zeros_like(u), row-(SIZE-1)*.5),-1)
    over = np.where((row-col)%4 < 2, 1., -1.)[...,None]
    offset = normal(grid)*over*CRIMP
    rest = np.stack((grid+offset,grid-offset))
    p = rest.copy()
    velocity = np.zeros_like(p)
    # Each array is [yarn index, chain station, xyz].
    chains = (p[0],p[1].swapaxes(0,1))
    lengths = [np.linalg.norm(np.diff(chain,axis=1),axis=-1,keepdims=True)
               for chain in chains]
    period_steps = PERIOD*FPS*SUBSTEPS
    dt = 1/(FPS*SUBSTEPS)
    result = []
    for frame in range(period_steps*3):
        phase = 2*pi*(frame % period_steps)/period_steps
        prev = p.copy()
        # Effective loads on the swatch in a gentle breeze, in pitches/s².
        gust = 29*np.sin(phase+2.8*u+2*v)+18*np.cos(phase*2-4*v+3*u)
        velocity[...,1] += dt*gust
        velocity[...,2] -= dt*145
        velocity[...,0] += dt*13*np.sin(phase*2+v)
        p += dt*velocity
        p[:,-1] += grid[-1]-p[:,-1].mean(axis=0)
        for _ in range(5):
            center = p.mean(axis=0)
            # Bending resistance on the neutral plane preserves yarn crimp.
            p[:,:,1:-1] += .053*np.diff(center,n=2,axis=1)
            p[:,1:-1] += .053*np.diff(center,n=2,axis=0)
            for chain, length in zip(chains,lengths):
                # Alternate pairs can be projected independently.
                for start in (0,1):
                    a = chain[:,start:-1:2]
                    b = chain[:,start+1::2]
                    d = b-a
                    correction = .47*(d-unit(d)*length[:,start::2])
                    a += correction
                    b -= correction
            n = normal(p.mean(axis=0))*over
            sep = p[0]-p[1]
            gap = np.sum(sep*n,axis=-1,keepdims=True)
            tangential = sep-gap*n
            # A small cohesive force models pretension when moving apart.
            correction = (.5*np.minimum(gap-2*CRIMP,0)+.18*np.maximum(gap-2*CRIMP,0))*n
            correction += .19*tangential
            p[0] -= correction
            p[1] += correction
            p[:,-1] += grid[-1]-p[:,-1].mean(axis=0)
        velocity = (p-prev)*(.957/dt)
        if frame>=period_steps and frame%(period_steps//KEYS)==0:
            result.append(p.copy())

    # Blend two cycles of the settled solution to wrap continuously.
    loop = np.stack([(1-i/KEYS)*result[i+KEYS]+i/KEYS*result[i] for i in range(KEYS)])
    for sample in loop:
        separation = (sample[0]-sample[1])*normal(sample.mean(axis=0))*over
        assert separation.sum(axis=-1).min() >= 1.98*CRIMP, 'Crossing order lost'
    amplitude = np.ptp(loop[...,1],axis=0).max()*PITCH
    assert .0001 < amplitude < .01
    print('Peak to peak travel (mm)', amplitude*1000)
    return loop


def surface(p):
    n = normal(p.mean(axis=0))
    parts = []
    for warp in (False,True):
        strand = p[1].swapaxes(0,1) if warp else p[0]
        axis = n.swapaxes(0,1) if warp else n
        # Catmull-Rom half steps ease the sharp turns at each crossing.
        pad = np.pad(strand,((0,0),(1,1),(0,0)),mode='edge')
        mid = (9*(pad[:,1:-2]+pad[:,2:-1])-pad[:,:-3]-pad[:,3:])/16
        center = np.empty((SIZE,2*SIZE+1,3))
        center[:,1:-1:2] = strand
        center[:,2:-1:2] = mid
        center[:,0] = strand[:,0]-.45*(strand[:,1]-strand[:,0])
        center[:,-1] = strand[:,-1]+.45*(strand[:,-1]-strand[:,-2])
        tangent = unit(np.gradient(center,axis=1))
        axis = np.concatenate((axis[:,:1], np.repeat(axis,2,axis=1)),axis=1)
        width = unit(np.cross(axis,tangent))
        height = np.cross(tangent,width)
        t = np.arange(SIDES)[None,None,:,None]*(2*pi/SIDES)
        tube = (center[:,:,None,:] + width[:,:,None,:]*np.cos(t)*.458
                +height[:,:,None,:]*np.sin(t)*CRIMP)
        parts.append(tube.reshape(-1,3))
    return np.concatenate(parts)*PITCH


def weave(loop):
    vertices = [surface(p) for p in loop]
    faces = []
    stride = (2*SIZE+1)*SIDES
    for i in range(2*SIZE):
        # Seal the cut ends with the existing ring vertices.
        faces.append(tuple(reversed(range(i*stride,i*stride+SIDES))))
        faces.append(tuple(range((i+1)*stride-SIDES,(i+1)*stride)))
        for j in range(2*SIZE):
            for k in range(SIDES):
                start = i*stride+j*SIDES
                a,b = start+k,start+(k+1)%SIDES
                faces.append((a,b,b+SIDES,a+SIDES))
    mesh = bpy.data.meshes.new('Twill 2:2')
    mesh.from_pydata(vertices[0],[],faces)
    mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
    mesh.update()
    swatch = bpy.data.objects.new('TR crimson • twill 2:2',mesh)
    bpy.context.collection.objects.link(swatch)
    mat = bpy.data.materials.new('Crimson mélange')
    mat.use_nodes = True
    nt = mat.node_tree
    shader = nt.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value = .74
    shader.inputs['Sheen Weight'].default_value = .32
    shader.inputs['Sheen Tint'].default_value = (.3,.09,.08,1)
    tint = nt.nodes.new('ShaderNodeVertexColor')
    tint.layer_name = 'COLOR_0'
    tint.location = (-400,200)
    nt.links.new(tint.outputs['Color'],shader.inputs['Base Color'])
    # Microfibre shading for Cycles. Portable base yarn tint is per vertex.
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.location = (-690,-220)
    noise.inputs['Scale'].default_value = 510
    bump = nt.nodes.new('ShaderNodeBump')
    bump.location = (-330,-210)
    bump.inputs['Strength'].default_value = .35
    bump.inputs['Distance'].default_value = 1.4e-5
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],shader.inputs['Normal'])
    mesh.materials.append(mat)
    rng = np.random.default_rng(22)
    c = np.empty((2*SIZE,stride,4),dtype=np.float32)
    c[:SIZE,:,:3] = [.47,.076,.157]
    c[SIZE:,:,:3] = [.68,.137,.226]
    c[:,:,:3] *= rng.uniform(.87,1.12,(2*SIZE,1,1))
    c[:,:,:3] *= rng.uniform(.89,1.09,(2*SIZE,stride,1))
    c[:,:,3] = 1
    colors = mesh.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='POINT')
    colors.data.foreach_set('color_srgb',c.ravel())
    swatch.shape_key_add(name='Rest')
    for i,verts in enumerate(vertices[1:],1):
        key = swatch.shape_key_add(name='Gust %02d'%i,from_mix=False)
        key.data.foreach_set('co',verts.astype(np.float32).ravel())
        for k in (i-1,i,i+1):
            key.value = float(i==k)
            key.keyframe_insert(data_path='value', frame=k*FPS*PERIOD//KEYS)
    action = mesh.shape_keys.animation_data.action
    action.name = 'Breeze'
    for curve in action.fcurves:
        for point in curve.keyframe_points:
            point.interpolation = 'LINEAR'
    return swatch


def studio(scene):
    scene.world = bpy.data.worlds.new('Softbox')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.38,.36,.38,1)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.resolution_x = scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.unit_settings.length_unit = 'MILLIMETERS'
    bpy.ops.object.camera_add(location=(.003,-.017,.002))
    cam = scene.camera = bpy.context.object
    cam.rotation_euler = (-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_start = .0001
    cam.data.lens = 46
    for pos,energy in [((-.007,-.007,.009),.003),((.006,.003,.004),.002)]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        light = bpy.context.object
        light.rotation_euler = (-light.location).to_track_quat('-Z','Y').to_euler()
        light.data.energy = energy
        light.data.size = .009


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start = 0
    scene.frame_end = PERIOD*FPS
    scene.render.fps = FPS
    item = weave(simulate())
    studio(scene)
    scene.frame_set(0)
    bpy.ops.object.select_all(action='DESELECT')
    item.select_set(True)
    bpy.context.view_layer.objects.active = item
    target = ROOT/'public/models/loom.glb'
    target.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.export_scene.gltf(filepath=str(target),export_format='GLB',use_selection=True,
                              export_morph_normal=True,export_animations=True)
    assert target.stat().st_size < 5_000_000
    scene.frame_end -= 1
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Loom.blend'),compress=True)
