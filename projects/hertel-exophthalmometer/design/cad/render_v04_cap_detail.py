"""Render V04 cap detail from the actual exported STL files.

Run: blender -b --python /absolute/path/render_v04_cap_detail.py
Requires Blender 4.x and Pillow in Blender's Python. Outputs a labelled PNG and
source-hash sidecar under design/. No mesh modifiers, repairs or printer actions.
The mirror is a nominal dimension reference, explicitly identified in the image.
"""
from pathlib import Path
import ast, hashlib, json, math, re, struct, tempfile
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

DESIGN=Path(__file__).resolve().parents[1]
CAD=DESIGN/'cad/hertel_bench_v04.scad'
S=.01

def value(node,env):
    if isinstance(node,ast.Constant) and isinstance(node.value,(int,float)):return node.value
    if isinstance(node,ast.Name):return env[node.id]
    if isinstance(node,ast.UnaryOp):
        x=value(node.operand,env)
        if isinstance(node.op,ast.USub):return -x
        if isinstance(node.op,ast.UAdd):return x
    if isinstance(node,ast.BinOp):
        a,b=value(node.left,env),value(node.right,env)
        if isinstance(node.op,ast.Add):return a+b
        if isinstance(node.op,ast.Sub):return a-b
        if isinstance(node.op,ast.Mult):return a*b
        if isinstance(node.op,ast.Div):return a/b
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='sqrt' and len(node.args)==1:
        return math.sqrt(value(node.args[0],env))
    raise ValueError('Unsupported CAD scalar expression')

P={'PI':math.pi}
for key,expr in re.findall(r'^(\w+)\s*=\s*([^;]+);',CAD.read_text(),re.M):
    try:P[key]=value(ast.parse(expr,mode='eval').body,P)
    except (ValueError,KeyError,SyntaxError):pass
required=['mirror_length','mirror_height','mirror_thickness','mirror_cx','mirror_cy','mirror_bottom','cap_bottom','cap_height','mirror_ceiling','pillar_u','pillar_n','cap_screw_height','cap_screw_shaft_length','cap_screw_knob_h','cap_thread_z0','cap_screw_seated_tip_z','thread_pitch']
assert all(k in P for k in required)

def triangles(path):
    data=path.read_bytes()
    if len(data)>=84:
        n=struct.unpack_from('<I',data,80)[0]
        if len(data)==84+50*n:
            return [[struct.unpack_from('<fff',data,84+50*i+12+12*j) for j in range(3)] for i in range(n)]
    ps=[tuple(map(float,line.split()[1:4])) for line in data.decode().splitlines() if line.split() and line.split()[0]=='vertex']
    return [ps[i:i+3] for i in range(0,len(ps),3)]

def material(name,col,metal=0,rough=.45):
    m=bpy.data.materials.new(name);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*col,1)
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    return m

def mesh(name,ts,mat,transform=lambda p:p,reverse=False):
    vs,fs,seen=[],[],{}
    for tri in ts:
        face=[]
        for p in tri:
            q=tuple(float(x)*S for x in transform(p))
            if q not in seen:seen[q]=len(vs);vs.append(q)
            face.append(seen[q])
        fs.append(list(reversed(face)) if reverse else face)
    data=bpy.data.meshes.new(name);data.from_pydata(vs,[],fs);data.update()
    ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

def load(part,mat,tr=lambda p:p,name=None):return mesh(name or part,triangles(DESIGN/'stl'/(part+'.stl')),mat,tr)

def uv(u,n,z):
    c=math.sqrt(.5)
    return (P['mirror_cx']+c*(u+n),P['mirror_cy']+c*(u-n),z)

def mirror_box(mat):
    a=P['mirror_length']/2;d=P['mirror_thickness'];z=P['mirror_bottom'];h=P['mirror_height']
    vs=[(-a,0,z),(a,0,z),(a,d,z),(-a,d,z),(-a,0,z+h),(a,0,z+h),(a,d,z+h),(-a,d,z+h)]
    qs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)]
    ts=[]
    for q in qs:ts.extend([[vs[q[0]],vs[q[1]],vs[q[2]]],[vs[q[0]],vs[q[2]],vs[q[3]]]])
    mesh('Nominal mirror reference',ts,mat,lambda p:uv(*p),reverse=True)

def render(mode,out):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    body=material('Printed head, illustrative teal',(.035,.23,.29))
    cap=material('Printed cap, illustrative orange',(.88,.39,.08))
    screw=material('Printed cap screw, original shallow grip',(.86,.47,.15))
    mirror=material('Nominal mirror reference',(.60,.73,.78),metal=.55,rough=.28)
    lift_cap=0 if mode=='assembled' else 9
    lift_screw=0 if mode=='assembled' else 19
    load('right_head',body)
    load('right_cap',cap,lambda p:(p[0],-p[1],P['cap_bottom']+P['cap_height']-p[2]+lift_cap))
    tip=P['cap_screw_seated_tip_z']+lift_screw
    angle=math.radians(360*(tip-P['cap_thread_z0'])/P['thread_pitch'])
    for u in [-P['pillar_u'],P['pillar_u']]:
        centre=uv(u,P['pillar_n'],tip)
        def screw_tr(p,centre=centre):
            x,y,z=p[0],-p[1],P['cap_screw_height']-p[2]
            return (centre[0]+x*math.cos(angle)-y*math.sin(angle),centre[1]+x*math.sin(angle)+y*math.cos(angle),centre[2]+z)
        load('mirror_cap_screw',screw,screw_tr,name='Cap screw '+str(u))
    mirror_box(mirror)
    floor=material('Neutral background',(.92,.94,.95),rough=.85)
    bpy.ops.mesh.primitive_plane_add(size=20,location=(0,0,-.003));bpy.context.object.data.materials.append(floor)
    target=Vector(tuple(v*S for v in uv(0,5,44 if mode=='assembled' else 53)))
    def light(name,loc,power,size):
        d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size
        o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc
        o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    light('Key',(-2.8,-3.2,4),220,3)
    light('Fill',(3,-1,2.2),80,2)
    light('Rim',(0,3,3),170,2.5)
    camera=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camera);bpy.context.collection.objects.link(cam)
    cam.location=target+Vector((1.50,-.90,1.00));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    camera.type='ORTHO';camera.ortho_scale=.83
    scene=bpy.context.scene;scene.camera=cam;scene.render.engine='CYCLES'
    scene.cycles.samples=40;scene.cycles.use_denoising=False
    scene.render.threads_mode='FIXED';scene.render.threads=4
    scene.world.color=(.30,.30,.30);scene.view_settings.view_transform='AgX'
    scene.render.resolution_x=1080;scene.render.resolution_y=880;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out)
    bpy.ops.render.render(write_still=True)

font_candidates=[Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),Path('C:/Windows/Fonts/arial.ttf')]
base_font=next((p for p in font_candidates if p.exists()),None)
def font(size,bold=False):
    if base_font:
        candidate=base_font.with_name('DejaVuSans-Bold.ttf') if base_font.name.startswith('DejaVu') else base_font.with_name('arialbd.ttf')
        return ImageFont.truetype(str(candidate if bold and candidate.exists() else base_font),size)
    return ImageFont.load_default(size=size)

with tempfile.TemporaryDirectory(prefix='hertel_v04_detail_') as temp:
    t=Path(temp)
    for mode in ['assembled','exploded']:render(mode,t/(mode+'.png'))
    image=Image.new('RGB',(2340,1425),'white');draw=ImageDraw.Draw(image);ink=(28,44,55);muted=(78,97,109)
    draw.rectangle((60,42,350,50),fill=(23,117,129))
    draw.text((60,76),'V04: screw-retained mirror caps',font=font(55,True),fill=ink)
    draw.text((62,151),'Two printed cap screws per head · four total · original shallow scalloped grip',font=font(31),fill=muted)
    draw.text((62,204),'Upper assembly detail; lower body cropped. Printed components are rendered from the actual STL files.',font=font(27),fill=muted)
    for mode,label,x in [('assembled','Assembled',60),('exploded','Exploded — illustrative separation',1200)]:
        draw.text((x,268),label,font=font(37,True),fill=ink)
        im=Image.open(t/(mode+'.png')).convert('RGB');image.paste(im,(x,325));draw.rectangle((x,325,x+1079,1204),outline=(214,222,227),width=2)
    draw.text((60,1245),'Custom RH Ø6 thread, 2 mm pitch · 0.50 mm diametral allowance · 11 mm shaft + 3 mm knob',font=font(29,True),fill=ink)
    draw.text((60,1294),'Nominal seated geometry: 7 mm insertion into the post · 1 mm bottom margin · 0.8 mm mirror headroom',font=font(28),fill=muted)
    draw.text((60,1342),'Mirror shown as a nominal dimension reference. Colours are illustrative; this is a digital geometry view.',font=font(27),fill=muted)
    out=DESIGN/'Hertel_V04_Screw_Cap_Detail.png';image.save(out)

sources={str(p.relative_to(DESIGN)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [CAD,DESIGN/'stl/right_head.stl',DESIGN/'stl/right_cap.stl',DESIGN/'stl/mirror_cap_screw.stl']}
meta={'renderer':'Blender '+bpy.app.version_string,'script':'cad/render_v04_cap_detail.py','source_sha256':sources,'CAD_scalar_parameters_used':{k:P[k] for k in required},'views':{'assembled':{'cap_lift_mm':0,'screw_lift_mm':0},'exploded':{'cap_lift_mm':9,'screw_lift_mm':19}},'scope':'Actual printed-part meshes, no geometry modifiers; nominal mirror reference; illustrative colours and exploded separation.','image':out.name,'image_sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
(DESIGN/'Hertel_V04_Screw_Cap_Detail_sources.json').write_text(json.dumps(meta,indent=2)+'\n')
print('Saved',out)
