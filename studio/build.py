"""Run from project root: npm run models. Rebuilds the .blend and web assets."""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'studio'))
import garments, body, shoes, tops, heads, wind, finish, socks, varsity, textiles

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=wind.FPS
scene.frame_end=wind.LENGTH
out=root/'public/models'
out.mkdir(parents=True,exist_ok=True)
(out/'wind.json').write_text(json.dumps(wind.tracks,separators=(',',':')))
styles=['blazer','vest','cardigan','grey','poloWhite','poloNavy','track','tee','school','council']
groups={}
fabrics={}

def lettering(items):
    for ob in items:
        for m in ob.data.materials:
            if not m.name.startswith('Badge.Back.'):
                continue
            nt=m.node_tree
            normal=nt.nodes.new('ShaderNodeNormalMap')
            normal.location=(-370,-320)
            tex=nt.nodes.new('ShaderNodeTexImage')
            tex.location=(-720,-320)
            tex.image=bpy.data.images.load(str(root/'studio'/(m.name.split('.')[-1]+'-normal.png')))
            tex.image.colorspace_settings.name='Non-Color'
            tex.image.pack()
            nt.links.new(tex.outputs['Color'],normal.inputs['Color'])
            nt.links.new(normal.outputs['Normal'],nt.nodes['Principled BSDF'].inputs['Normal'])

def part(name, build, *args):
    old = set(scene.objects)
    build(*args)
    items=sorted(set(scene.objects)-old,key=lambda o:o.name)
    assert items, name
    groups[name]=items
    if name.startswith(('Yun','Jun')) and not name.endswith('court'):
        finish.fit(items,name.startswith('Yun'))
    if not name.endswith(('head','body')):
        finish.shade([o for o in items if not o.name.startswith('Year') and 'embroidered' not in o.name and 'satin stitched' not in o.name])
    textiles.apply([o for o in items if 'satin stitched' not in o.name])
    lettering(items)
    if name.endswith('-head'):
        for obj in items:
            if obj.data.as_pointer() in heads.HAIR_SECTIONS:
                wind.hair(obj,heads.HAIR_SECTIONS[obj.data.as_pointer()])
    elif not name.endswith(('-court','-body')):
        fabrics[name]=garments.bind(name,items,wind.tracks['yarn'])
    bpy.ops.object.select_all(action='DESELECT')
    for ob in items:
        ob.select_set(True)
        if ob.name.startswith('Year24'):
            ob.scale=(0,0,0)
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
             export_format='GLB',export_extras=True,export_vertex_color="ACTIVE",export_animations=any(o.data.shape_keys for o in items),export_morph_normal=False,
             export_animation_mode="ACTIVE_ACTIONS",export_frame_range=False,export_anim_slide_to_zero=True,
             export_yup=True, export_cameras=False, export_lights=False)
    for ob in items:
        if ob.name.startswith('Year24'):
            ob.scale=(1,1,1)
    print('Saved', name, len(items),'objects')

part('skirt',body.skirt)
for lower in ['trousers','shorts','joggers']:
    part(lower,body.pants,lower)
for girl,code in [(True,'Yun'),(False,'Jun')]:
    part(code+'-body',body.body,girl)
    part(code+'-socks',socks.socks,girl)
    part(code+'-court',shoes.shoes,girl)
    part(code+'-head',heads.head,girl)
    for style in styles:
        part(code+'-'+style,varsity.jacket if style in ('school','council') else tops.top,girl,style)

(out/'fabric.json').write_text(json.dumps(fabrics,separators=(',',':')))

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
    for name in ['head','body','socks','court',*styles,'skirt' if code=='Yun' else 'trousers','shorts','joggers']:
        col=collection(folder,code+' / '+name)
        col.hide_viewport=col.hide_render=name in [*styles[1:],'shorts','joggers']
        for ob in groups.get(code+'-'+name,groups.get(name)):
            if code=='Jun' and name in ['joggers','shorts']:
                ob=ob.copy()
            else:
                scene.collection.objects.unlink(ob)
            col.objects.link(ob)
            ob.parent=ctrl
            if ob.name.startswith('Year24'):
                ob.hide_viewport=ob.hide_render=True

for mat in bpy.data.materials:
    if mat.use_nodes:
        shader=mat.node_tree.nodes.get('Principled BSDF')
        if shader:
            shader.inputs['Sheen Tint'].default_value=(1.,1.,1.,1.)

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
