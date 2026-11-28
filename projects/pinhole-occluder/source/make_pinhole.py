# SPDX-FileCopyrightText: 2026 Tilman Julian Rauh
# SPDX-License-Identifier: CERN-OHL-S-2.0
# Source location: https://github.com/tilmanjrauh/open-ophthalmology
"""Parametric trial-frame pinhole; mm. Python 3 + numpy + Pillow.
Original design source. This release makes no clinical certification claim.
Run with --output-dir to choose where generated files are written.
"""
from pathlib import Path
import argparse, math, struct, json, zipfile
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw, ImageFont

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output-dir', type=Path, default=Path(__file__).resolve().parents[1] / 'generated',
                    help='output directory (default: project generated/ directory)')
args = parser.parse_args()
HERE = args.output_dir.resolve()
HERE.mkdir(parents=True, exist_ok=True)
N = 1440
R = 18.95
HOLE = 0.625
MEMBRANE = 0.96
HEIGHT = 2.4
CHAMFER = 0.16
HANDLE_END_CENTER = 26.45
HANDLE_HALF_WIDTH = 4.5

def outer_radius(a):
    c, s = math.cos(a), math.sin(a)
    radius = R
    # Union of disk with a capsule from x=16 to 26.45, width 9.
    if c > 0:
        if abs(s) > 1e-12:
            t = HANDLE_HALF_WIDTH / abs(s)
            if 16 <= t*c <= HANDLE_END_CENTER:
                radius = max(radius, t)
        disc = HANDLE_HALF_WIDTH**2 - HANDLE_END_CENTER**2*s*s
        if disc >= 0:
            t = HANDLE_END_CENTER*c + math.sqrt(disc)
            if t*c >= HANDLE_END_CENTER:
                radius = max(radius, t)
    return radius

angles = np.arange(N)*2*math.pi/N
outside = np.array([outer_radius(a) for a in angles])
# Ordered closed section from outer bottom, up and inward, down aperture.
profiles = [
    (outside-CHAMFER, 0), (outside, CHAMFER),
    (outside, HEIGHT-CHAMFER), (outside-CHAMFER, HEIGHT),
    (16.95, HEIGHT), (16.75, HEIGHT-.2),
    (16.75, MEMBRANE+.2), (16.55, MEMBRANE),
    (HOLE, MEMBRANE), (HOLE, CHAMFER), (HOLE+CHAMFER, 0),
]
verts = np.concatenate([np.column_stack((r*np.cos(angles), r*np.sin(angles), np.full(N,z))) for r,z in profiles])
faces = []
for ring in range(len(profiles)):
    nextring=(ring+1)%len(profiles)
    for i in range(N):
        j=(i+1)%N
        a,b,c,d=ring*N+i,ring*N+j,nextring*N+j,nextring*N+i
        faces.extend(((a,b,c),(a,c,d)))
faces=np.array(faces,dtype=np.int32)
tri=verts[faces]
volume=float(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6)
if volume<0:
    faces=faces[:,::-1].copy()
    volume=-volume
edges=Counter(tuple(sorted((int(a),int(b)))) for f in faces for a,b in zip(f,np.roll(f,-1)))
assert all(n==2 for n in edges.values()), 'mesh not watertight'
directed=Counter((int(a),int(b)) for f in faces for a,b in zip(f,np.roll(f,-1)))
assert all(directed[(b,a)]==n for (a,b),n in directed.items())
assert len(verts)-len(edges)+len(faces)==0, 'not genus-one single-aperture solid'
assert np.all(np.linalg.norm(np.cross(verts[faces[:,1]]-verts[faces[:,0]],verts[faces[:,2]]-verts[faces[:,0]]),axis=1)>1e-12)

def stl(path, offsets):
    triangles=np.concatenate([verts[faces]+np.array(o) for o in offsets])
    normals=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    records=np.zeros(len(triangles),dtype=[('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')])
    records['n']=normals; records['v']=triangles
    path.write_bytes(b'Snappie trial-frame pinhole 37.9mm / aperture1.25mm'.ljust(80,b' ')+struct.pack('<I',len(triangles))+records.tobytes())

stl(HERE/'Pinhole_38mm_1p25mm.stl',[(0,0,0)])
# 2 columns x 5 rows, centered on a 270 mm build plate.
offsets=[(100+c*58,47+r*44,0) for r in range(5) for c in range(2)]
stl(HERE/'Pinhole_10x_layout.stl',offsets)
vs=''.join(f'<vertex x="{x:.7f}" y="{y:.7f}" z="{z:.7f}"/>' for x,y,z in verts)
fs=''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in faces)
items=''.join(f'<item objectid="1" transform="1 0 0 0 1 0 0 0 1 {x} {y} {z}"/>' for x,y,z in offsets)
model=f'<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">10 trial-frame pinholes, 37.9 mm / 1.25 mm</metadata><resources><basematerials id="2"><base name="Black" displaycolor="#111111FF"/></basematerials><object id="1" name="Pinhole_1p25" type="model" pid="2" pindex="0"><mesh><vertices>{vs}</vertices><triangles>{fs}</triangles></mesh></object></resources><build>{items}</build></model>'
with zipfile.ZipFile(HERE/'Pinhole_10x_geometry.3mf','w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    z.writestr('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    z.writestr('3D/3dmodel.model',model)

report=dict(units='mm',diameter_nominal=R*2,aperture_nominal=HOLE*2,membrane=MEMBRANE,rim_thickness=HEIGHT,
            handle_width=HANDLE_HALF_WIDTH*2,overall_length=R+HANDLE_END_CENTER+HANDLE_HALF_WIDTH,vertices=len(verts),triangles=len(faces),
            watertight=True,oriented=True,connected_components=1,euler_characteristic=0,volume_mm3=volume,
            approximate_PLA_mass_10x_g=10*volume*1.24/1000,quantity=10,layout_offsets=offsets,
            physical_dimensions_verified=False)
(HERE/'geometry_check.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')

im=Image.new('RGB',(1500,900),'#f3f4f5'); d=ImageDraw.Draw(im)
fontroot=Path('C:/Windows/Fonts')
def font(size):
    # Preview fonts only; geometry is independent of the selected font.
    for candidate in (fontroot/'arial.ttf', Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'), Path('/System/Library/Fonts/Supplemental/Arial.ttf')):
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default(size=size)
d.text((65,40),'STENOPAEISCHE LOCHBLENDE',font=font(38),fill='#17202b')
d.text((65,95),'38-mm-Probierglasformat | 1,25-mm-Oeffnung | 10 Exemplare',font=font(25),fill='#4b5663')
def plan(cx,cy,scale):
    pts=[(cx+rr*math.cos(a)*scale,cy-rr*math.sin(a)*scale) for rr,a in zip(outside,angles)]
    d.polygon(pts,fill='#121417')
    r=16.75*scale; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill='#282b30',outline='#42464d',width=2)
    r=HOLE*scale; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill='#f3f4f5')
plan(440,450,11)
d.line((231,705,649,705),fill='#53616e',width=2)
for x in [231,649]:d.line((x,688,x,722),fill='#53616e',width=2)
d.text((310,727),'CAD-Durchmesser 37,9 mm',font=font(23),fill='#17202b')
d.line((440,450,760,290),fill='#6d7782',width=2)
d.text((770,260),'Zentrales Loch',font=font(25),fill='#17202b')
d.text((770,299),'Sollmass 1,25 mm',font=font(23),fill='#53616e')
d.text((920,407),'Rand: 2,4 mm',font=font(26),fill='#17202b')
d.text((920,455),'Mitte: 0,96 mm',font=font(26),fill='#17202b')
d.text((920,503),'Griffbreite: 9 mm',font=font(26),fill='#17202b')
d.text((920,551),'Flach, ohne Stuetzen',font=font(26),fill='#17202b')
d.text((65,830),'Eigener Prototyp. Lochmass, Lichtdichtheit und Sitz nach dem Druck pruefen.',font=font(23),fill='#53616e')
im.save(HERE/'Pinhole_preview.png')
print(json.dumps(report,indent=2))
