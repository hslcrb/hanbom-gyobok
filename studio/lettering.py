"""Digitise the jacket backs from the supplied diagrams, no raster product art.
python -m pip install pillow numpy scipy 'fonttools[woff]'
"""
from io import BytesIO
from math import cos,sin,radians
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from scipy.ndimage import distance_transform_edt
from fontTools.ttLib import TTFont

base=Path(__file__).resolve().parent
f=TTFont(base.parent/'node_modules/@fontsource/yellowtail/files/yellowtail-latin-400-normal.woff2')
script=BytesIO()
f.flavor=None
f.save(script)
script.seek(0)
brush=ImageFont.truetype(script,120)
roman=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',100)
school=Image.open(base/'badge.png').getchannel('A')
# Slab forms plotted in a 32 x 40 grid. Inner contours follow the fabric cut.
H='0,0 14,0 14,6 11,6 11,16 21,16 21,6 18,6 18,0 32,0 32,6 29,6 29,34 32,34 32,40 18,40 18,34 21,34 21,24 11,24 11,34 14,34 14,40 0,40 0,34 3,34 3,6 0,6'
A='0,40 0,34 3,34 11,0 21,0 29,34 32,34 32,40 18,40 18,34 21,34 20,29 12,29 11,34 14,34 14,40|13,23 19,23 16,10'
N='0,0 11,0 22,22 22,6 19,6 19,0 32,0 32,6 29,6 29,40 21,40 10,18 10,34 13,34 13,40 0,40 0,34 3,34 3,6 0,6'
B='0,0 24,0 30,5 30,16 26,20 30,24 30,35 24,40 0,40 0,34 3,34 3,6 0,6|11,7 22,7 22,16 11,16|11,24 22,24 22,33 11,33'
O='1,6 7,0 25,0 31,6 31,34 25,40 7,40 1,34|9,7 23,7 23,33 9,33'
M='0,0 11,0 16,15 21,0 32,0 32,6 29,6 29,34 32,34 32,40 19,40 19,34 22,34 22,17 16,31 10,17 10,34 13,34 13,40 0,40 0,34 3,34 3,6 0,6'
def text(label,font):
    image=Image.new('L',(2200,240))
    ImageDraw.Draw(image).text((24,10),label,font=font,fill=255)
    return image.crop(image.getbbox())

def paste(canvas,layer,x,y,w,h,rotation=0):
    layer=layer.resize((int(w),int(h)),Image.Resampling.LANCZOS)
    layer=layer.rotate(rotation,resample=Image.Resampling.BICUBIC,expand=True)
    canvas.paste(255,(int(x-layer.width/2),int(y-layer.height/2)),layer)

def art(council):
    img=Image.new('L',(1536,1584))
    draw=ImageDraw.Draw(img)
    for i,poly in enumerate((H,A,N,B,O,M)):
        glyph=Image.new('L',(320,400))
        for k,line in enumerate(poly.split('|')):
            points=[tuple(int(v)*10 for v in p.split(',')) for p in line.split()]
            ImageDraw.Draw(glyph).polygon(points,255 if k==0 else 0)
        a=(i-2.5)*16.7
        paste(img,glyph,768+790*sin(radians(a)),948-790*cos(radians(a)),190,242,-a)
    if council:
        x,y=768,876
        for r,b in [(416,6),(400,3),(290,4)]:
            draw.ellipse((x-r,y-r,x+r,y+r),outline=255,width=b)
        for label,spacing,direction in [('HANBOM HIGH SCHOOL',10,1),('STUDENT COUNCIL',9.6,-1)]:
            for j,char in enumerate(label):
                if char==' ':continue
                a=(j-(len(label)-1)/2)*spacing
                glyph=text(char,roman)
                paste(img,glyph,x+343*sin(radians(a)),y-direction*343*cos(radians(a)),
                      min(56,glyph.width*.76),66,-a*direction)
        for s in (-1,1):
            draw.ellipse((x+s*332-9,y+64,x+s*332+9,y+82),fill=255)
            # Opposite leaves grow from a common, tapering branch.
            stem=[(x+s*221*sin(radians(i)),y+221*cos(radians(i))) for i in range(-8,93)]
            draw.line(stem,fill=255,width=5)
            for i in range(10):
                a=radians(4+i*8.75)
                cx=x+s*221*sin(a)
                cy=y+221*cos(a)
                for tilt in [-1,1]:
                    angle=a+tilt*.88
                    dx,dy=s*57*cos(angle),-57*sin(angle)
                    draw.polygon([(cx,cy),(cx+dx*.46-11*sin(angle),cy+dy*.46-s*11*cos(angle)),
                        (cx+dx,cy+dy),(cx+dx*.46+11*sin(angle),cy+dy*.46+s*11*cos(angle))],255)
        flower=school.crop((72,70,443,435))
        paste(img,flower,x,y-28,348,345)
        paste(img,text('1980',roman),x,y+172,74,28)
        paste(img,text('Hanbom High School Student Council',brush),768,1438,1210,92)
    else:
        paste(img,school,768,884,646,787)
        paste(img,text('Hanbom High School',brush),768,1428,990,113)
    mask=np.array(img)
    d=distance_transform_edt(mask>120)
    v,u=np.indices(d.shape)
    # Satin stitches cross the edges, parallel yarns lie on the face of the appliqué.
    edge=np.exp(-((d-4)/3)**2)
    angle=np.where(v<462,.48,-.61)
    yarn=np.cos((u*np.cos(angle)+v*np.sin(angle))*2.55)
    height=.35*np.minimum(1,d/12)+.4*edge+.055*yarn
    ny,nx=np.gradient(height)
    norm=np.stack((-nx,ny,np.ones_like(nx)*.48),axis=-1)
    norm/=np.linalg.norm(norm,axis=2,keepdims=True)
    norm[mask<16]=(0,0,1)
    color=np.uint8(np.clip(245-36*edge+6*yarn,0,255))
    key='council' if council else 'school'
    Image.fromarray(np.stack((color,color,color,mask),axis=-1)).save(base/(key+'.png'))
    Image.fromarray(np.uint8((norm+1)*127.5)).save(base/(key+'-normal.png'))

for council in [False,True]:
    art(council)
