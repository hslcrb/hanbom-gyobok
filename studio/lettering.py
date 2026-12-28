"""Reconstruct embroidery in the 819 x 2048 product sheet coordinate system.
Requires Inkscape, numpy, scipy, Pillow and fonttools[woff]. Artwork stays
vector until the last step. No typefaces need to load in the browser.
"""
from math import atan2,cos,sin,radians,degrees
from pathlib import Path
from subprocess import run
from xml.etree import ElementTree
from PIL import Image
import numpy as np
from scipy.ndimage import distance_transform_edt
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

base=Path(__file__).resolve().parent
brush=TTFont(base.parent/'node_modules/@fontsource/yellowtail/files/yellowtail-latin-400-normal.woff2')
roman=TTFont('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf')
artwork=base.parent/'public/artwork'
artwork.mkdir(exist_ok=True)
paths=''.join(f'<path d="{e.get("d")}"/>' for e in ElementTree.parse(base.parent/'hanbom-emblem.svg').iter('{http://www.w3.org/2000/svg}path'))

def outlines(text,font):
    glyphs=font.getGlyphSet()
    bounds,pen=BoundsPen(glyphs),SVGPathPen(glyphs)
    x=0
    for c in text:
        g=glyphs[font.getBestCmap()[ord(c)]]
        for target in [pen,bounds]:
            g.draw(TransformPen(target,(1,0,0,1,x,0)))
        x+=g.width
    x0,y0,x1,y1=bounds.bounds
    return pen.getCommands(),(x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0

def label(text,font,x,y,w,h,angle=0):
    shape,x0,y0,width,height=outlines(text,font)
    return (f'<path transform="translate({x:g},{y:g}) rotate({angle:g}) '
            f'scale({w/width:.8f},{-h/height:.8f}) translate({-x0:g},{-y0:g})" d="{shape}"/>')

def arc(text,side):
    """Fit upright letters to the annulus without letting adjacent serifs touch."""
    sweep,height,scale = {1:(180,12.9,.00845), -1:(120,10.7,.00745)}[side]
    radius=69.8
    widths=[4.4 if c==' ' else outlines(c,roman)[3]*scale for c in text]
    # Bound each glyph by its two *inner* corners. Equal angular tracking
    # between the bounding wedges also clears the corners at the outer rim.
    spans=[2*degrees(atan2(w/2,radius-height/2)) for w in widths]
    tracking=(sweep-sum(spans))/(len(text)-1)
    assert tracking>.25, (text,tracking)
    # Dots are centred at (+/-66,20). Keep a clear sector on both sides.
    dot_angle=degrees(atan2(66,-side*20))
    assert dot_angle-sweep/2>5
    start=-sweep*.5
    out=[]
    for c,w,span in zip(text,widths,spans):
        angle=start+span*.5
        start+=span+tracking
        if c!=' ':
            a=radians(angle)
            out.append(label(c,roman,520+radius*sin(a),1126-side*radius*cos(a),w,height,angle*side))
    assert abs(start-tracking-sweep/2)<1e-6
    return ''.join(out)

# Reference detail H, x=107..235 y=1027..1175. Internal notches differ in depth.
H='M0 0H61V36H52V51H76V36H67V0H128V36H120V111H128V148H67V111H76V91H52V111H61V148H0V111H9V36H0Z'
glyphs=[H,'M0 148V117H10L36 0H92L118 117H128V148H71V117H81L78 103H50L47 117H57V148Z M56 78H72L64 34Z',
'M0 0H49L84 74V32H73V0H128V32H119V148H78L44 75V116H55V148H0V116H9V32H0Z',
'M0 0H102L122 20V61L110 73L122 85V128L102 148H0V116H10V32H0Z M48 32V58H81V32Z M48 90V116H81V90Z',
'M3 22L25 0H103L125 22V126L103 148H25L3 126Z M46 33H82V115H46Z',
'M0 0H48L64 49L80 0H128V32H120V116H128V148H73V116H83V67L64 111L45 67V116H55V148H0V116H8V32H0Z']
# Centred samples on the arch of the black back-detail panel. Separate widths
# preserve the narrow B and wide M. The red diagram has a lower arch.
centres=[(396,1030,-46,45),(443,996,-28,44),(493,977,-10,42),
         (543,978,8,41),(592,996,27,43),(641,1028,45,49)]

def crest(council):
    img=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="360 940 320 329" fill="white">',
         '<defs><g id="shield">'+paths+'</g>',
         '<clipPath id="flower"><circle cx="221.5" cy="218" r="154"/></clipPath></defs>',
         '<g id="applique" fill-rule="evenodd" stroke="#d4d3d4" stroke-width="5" stroke-linejoin="round">']
    for char,d,(x,y,a,w) in zip('HANBOM',glyphs,centres):
        img.append(f'<path id="{char}" transform="translate({x},{y+(0 if council else 7)}) rotate({a}) scale({w/128},.335) translate(-64,-74)" d="{d}"/>')
    img.append('</g>')
    if council:
        img.append('<g id="seal" fill="none" stroke="white">')
        for r,b in [(86.3,1.3),(83,0.7),(59.6,1.1)]:
            img.append(f'<circle cx="520" cy="1126" r="{r}" stroke-width="{b}"/>')
        img+=['</g>',arc('HANBOM HIGH SCHOOL',1),arc('STUDENT COUNCIL',-1)]
        for side in (1,-1):
            img.append(f'<g transform="translate(520 1126) scale({side} 1)"><circle cx="66" cy="20" r="1.7"/>')
            img.append('<path d="M-8 52Q50 46 52 -9Q48 47 -8 54Z"/>')
            # A tapered rachis and two ranks of curved lanceolate leaves.
            for i in range(10):
                a=4.6+i*9.45
                img.append(f'<g transform="rotate({-a}) translate(0 49) scale({1-i*.023})">'
                           '<path d="M0 -.4 Q1 -7 10.8 -10 Q10 -4 0 -.4Z M0 .4 Q5 7 12 4 Q9 -.5 0 .4Z"/></g>')
            img.append('</g>')
        img.append('<g clip-path="url(#flower)" transform="translate(468 1063) scale(.235)"><use href="#shield"/></g>')
        img.append(label('1980',roman,520,1158,12,5))
        img.append(label('Hanbom High School Student Council',brush,520,1243,239,14))
    else:
        img.append('<use href="#shield" transform="translate(450 1054) scale(.314)"/>')
        img.append(label('Hanbom High School',brush,520,1242,192,20))
    img.append('</svg>')
    return '\n'.join(img)

def render(name):
    svg=artwork/(name+'.svg')
    svg.write_text(crest(name=='council'))
    target=base/(name+'.png')
    run(['inkscape',str(svg),'-w','1536','-o',str(target)],check=True)
    rgba=np.array(Image.open(target).convert('RGBA'))
    mask=rgba[:,:,3]
    d=distance_transform_edt(mask>120)
    v,u=np.indices(d.shape)
    edge=np.exp(-((d-4)/3)**2)
    angle=np.where(v<495,.48,-.61)
    yarn=np.cos((u*np.cos(angle)+v*np.sin(angle))*2.55)
    height=.35*np.minimum(1,d/12)+.4*edge+.055*yarn
    ny,nx=np.gradient(height)
    norm=np.stack((-nx,ny,np.ones_like(nx)*.48),axis=-1)
    norm/=np.linalg.norm(norm,axis=2,keepdims=True)
    norm[mask<16]=(0,0,1)
    rgb=np.clip(rgba[:,:,:3].astype(float)-8-12*edge[:,:,None]+7*yarn[:,:,None],0,255)
    rgba[:,:,:3]=rgb
    rgba[mask==0,:3]=255
    Image.fromarray(rgba).save(target)
    Image.fromarray(np.uint8((norm+1)*127.5)).save(base/(name+'-normal.png'))

for name in ['school','council']:
    render(name)

# Read the very same traced coordinates the Blender mesh uses, without bpy.
import ast
module=ast.parse((base/'varsity.py').read_text())
digits=next(ast.literal_eval(n.value) for n in module.body if isinstance(n,ast.Assign)
            and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='NUMERALS')
detail=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 418">',
        '<path fill="#68101e" d="M0 0H320V208H0Z"/><path fill="#fafafa" d="M320 0H640V418H0V208H320Z"/>',
        f'<path transform="translate(96 30)" stroke="#d7d7d7" stroke-width="4" fill="white" d="{H}"/>',
        f'<g transform="translate(414 22) scale(.30)" fill="#aa1847">{paths}</g>']
for i,value in enumerate('2425'):
    d=''.join('M'+'L'.join(f'{x},{y}' for x,y in loop)+'Z' for loop in digits[value])
    detail.append(f'<path transform="translate({63+(i//2)*320+(i%2)*106} 246) scale(1.44)" stroke="#cbcbcb" stroke-width="3.2" fill="white" fill-rule="evenodd" d="{d}"/>')
detail.append('</svg>')
(artwork/'details.svg').write_text('\n'.join(detail))
