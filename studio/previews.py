"""blender -b Hanbom.blend -t 3 --python-exit-code 1 -P studio/previews.py"""
from pathlib import Path
import bpy
from mathutils import Vector

scene=bpy.context.scene
base=Path(__file__).resolve().parents[1]/'public'/'previews'
base.mkdir(exist_ok=True)
scene.cycles.use_denoising=False
scene.cycles.max_bounces=3
scene.cycles.samples=10
scene.render.image_settings.file_format='WEBP'
scene.render.image_settings.quality=94
camera=scene.camera
def shoot(name,x,z,width,res,angle=0):
    camera.location=(x+angle,-6,z+.5)
    camera.rotation_euler=(Vector((x,0,z))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=width
    scene.render.resolution_x=scene.render.resolution_y=res
    scene.render.filepath=str(base/(name+'.webp'))
    bpy.ops.render.render(write_still=True)

shoot('pair',0,.90,1.95,1240)
shoot('Yun',-.31,1.535,.36,240)
shoot('Jun',.31,1.535*1.055,.36*1.055,240)
bpy.data.collections['Jun'].hide_render=True
for col in bpy.data.collections['Yun'].children:
    col.hide_render=True
for style in ['blazer','vest','cardigan','grey','poloWhite','poloNavy','track','tee','school','council','court']:
    col=bpy.data.collections['Yun / '+style]
    col.hide_render=False
    if style=='court':
        shoot(style,-.31,.056,.43,320,5)
    else:
        short=style in ['poloWhite','poloNavy','tee']
        shoot(style,-.31,1.18 if short else 1.12,.61 if short else .67,320,-.85)
    col.hide_render=True
