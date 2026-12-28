"""Run from project root: npm run models. Rebuilds the .blend and web assets."""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'studio'))
import body, shoes, tops, heads, wind, finish

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=wind.FPS
scene.frame_end=wind.LENGTH
out=root/'public/models'
out.mkdir(parents=True,exist_ok=True)
(out/'wind.json').write_text(json.dumps(wind.tracks,separators=(',',':')))
styles=['blazer','vest','cardigan','grey','poloWhite','poloNavy','track','tee']
groups={}

def part(name, build, *args):
    old = set(scene.objects)
    build(*args)
    items=sorted(set(scene.objects)-old,key=lambda o:o.name)
    assert items, name
    groups[name]=items
    if name.startswith(('Yun','Jun')) and not name.endswith('court'):
        finish.fit(items,name.startswith('Yun'))
    if not name.endswith(('head','body')):
        finish.shade(items)
    for obj in items:
        if obj.name.startswith('Flow'):
            wind.bind(obj,'hair')
        elif name=='skirt':
            wind.bind(obj,'hem')
        elif args and args[-1] in styles:
            wind.bind(obj,'shirt')
    bpy.ops.object.select_all(action='DESELECT')
    for ob in items:
        ob.select_set(True)
    scene.frame_set(1)
    for ob in items:
        if ob.data.shape_keys:
            for k in ob.data.shape_keys.key_blocks:
                k.value=0
    # Exporter maps Blender sheen tint to glTF directly, regardless of weight.
    for mat in bpy.data.materials:
        if mat.use_nodes:
            shader=mat.node_tree.nodes.get('Principled BSDF')
            if shader and shader.inputs['Sheen Weight'].default_value:
                shader.inputs['Sheen Tint'].default_value=(.12,.12,.13,1.)
    bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')), use_selection=True,
             export_format='GLB',export_extras=True,export_vertex_color="ACTIVE",export_animations=False,export_morph_normal=False,
             export_yup=True, export_cameras=False, export_lights=False)
    print('Saved', name, len(items),'objects')

part('skirt',body.skirt)
for lower in ['trousers','shorts','joggers']:
    part(lower,body.pants,lower)
for girl,code in [(True,'Yun'),(False,'Jun')]:
    part(code+'-body',body.body,girl)
    part(code+'-court',shoes.shoes,girl)
    part(code+'-head',heads.head,girl)
    for style in styles:
        part(code+'-'+style,tops.top,girl,style)

def collection(parent,name):
    col=bpy.data.collections.new(name)
    parent.children.link(col)
    return col

for code,dx,scale in [('Yun',-.31,1.),('Jun',.31,1.055)]:
    folder=collection(scene.collection,code)
    ctrl=bpy.data.objects.new(code+' · root',None)
    folder.objects.link(ctrl)
    ctrl.empty_display_size=.07
    ctrl.location.x=dx
    ctrl.rotation_euler.z=-dx*.3
    ctrl.scale=(scale,)*3
    for name in ['head','body','court',*styles,'skirt' if code=='Yun' else 'trousers','shorts','joggers']:
        col=collection(folder,code+' / '+name)
        col.hide_viewport=col.hide_render=name in [*styles[1:],'shorts','joggers']
        for ob in groups.get(code+'-'+name,groups.get(name)):
            if code=='Jun' and name in ['joggers','shorts']:
                ob=ob.copy()
            else:
                scene.collection.objects.unlink(ob)
            col.objects.link(ob)
            ob.parent=ctrl

# Add small scale material relief for Cycles without baking a lighting direction into the GLB.
for mat in bpy.data.materials:
    fabric=mat.name.split('.')[0]
    if mat.use_nodes:
        shader=mat.node_tree.nodes.get('Principled BSDF')
        if shader:
            shader.inputs['Sheen Tint'].default_value=(1.,1.,1.,1.)
    if not mat.use_nodes or fabric not in ['Wool','Knit','Nylon','Jersey','Cotton','Silk'] and not mat.name.startswith('Court'):
        continue
    nt=mat.node_tree
    coord=nt.nodes.new('ShaderNodeTexCoord')
    coord.location=(-920,-280)
    tex=nt.nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=720 if fabric=='Knit' else 1550
    tex.location=(-710,-280)
    nt.links.new(coord.outputs['Object'],tex.inputs['Vector'])
    bump=nt.nodes.new('ShaderNodeBump')
    bump.location=(-430,-230)
    bump.inputs['Strength'].default_value=.32
    bump.inputs['Distance'].default_value=.00046 if fabric=='Knit' else .00017
    if fabric=='Knit':
        ribs=nt.nodes.new('ShaderNodeTexWave')
        ribs.wave_type='BANDS'
        ribs.bands_direction='X'
        ribs.inputs['Scale'].default_value=173
        ribs.inputs['Distortion'].default_value=.24
        ribs.location=(-710,-630)
        nt.links.new(coord.outputs['Object'],ribs.inputs['Vector'])
        yarn=nt.nodes.new('ShaderNodeMath')
        yarn.operation='MULTIPLY'
        yarn.location=(-470,-630)
        nt.links.new(tex.outputs['Fac'],yarn.inputs[0])
        nt.links.new(ribs.outputs['Fac'],yarn.inputs[1])
        nt.links.new(yarn.outputs[0],bump.inputs['Height'])
    else:
        nt.links.new(tex.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'],nt.nodes['Principled BSDF'].inputs['Normal'])

def aim(obj,location,target):
    obj.location=location
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()

rig=collection(scene.collection,'Atelier')
for name,pos,power,size,color in [
    ('Key',(-2.1,-3,3.8),202,3.1,(1,.94,.89)),
    ('Fill',(2,-2,2),89,2.6,(.84,.90,1)),
    ('Rim',(1,1.5,3.2),132,2,(1,.95,.89))]:
    light=bpy.data.lights.new(name,'AREA')
    light.energy,light.shape,light.size,light.color=power,'DISK',size,color
    obj=bpy.data.objects.new(name,light)
    rig.objects.link(obj)
    aim(obj,pos,(0,0,1))
scene.world=bpy.data.worlds.new('Studio')
scene.world.color=(.37,.40,.44)
cam=bpy.data.cameras.new('Portrait')
camera=bpy.data.objects.new('Portrait',cam)
rig.objects.link(camera)
aim(camera,(0,-6,1.37),(0,0,.9))
cam.type='ORTHO'
cam.ortho_scale=2.04
scene.camera=camera
scene.render.resolution_x,scene.render.resolution_y=1440,1800
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=False
scene.render.film_transparent=True
scene.view_settings.view_transform='Standard'
scene.view_settings.exposure=-.24
scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
        area.spaces.active.shading.color_type='MATERIAL'
        area.spaces.active.shading.type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Hanbom.blend'),compress=True)
