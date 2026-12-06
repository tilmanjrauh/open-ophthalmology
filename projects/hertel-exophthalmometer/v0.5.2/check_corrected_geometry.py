#!/usr/bin/env python3
"""Check V05.2 mirror/corner geometry and exported glass-fit clearances.

Uses the actual frozen head/cap meshes plus scalar CAD parameters. No mesh
mutation. The selected circular-seat datum is a construction reference, not
an established anatomical contact point or clinical calibration.
"""
from pathlib import Path
import argparse, ast, hashlib, json, math, re, sys
sys.dont_write_bytecode=True
from build_multimaterial_3mf import read_stl, require


def number(node,env):
    if isinstance(node,ast.Constant) and isinstance(node.value,(float,int)): return node.value
    if isinstance(node,ast.Name): return env[node.id]
    if isinstance(node,ast.UnaryOp):
        n=number(node.operand,env)
        if isinstance(node.op,ast.USub): return -n
        if isinstance(node.op,ast.UAdd): return n
    if isinstance(node,ast.BinOp):
        a,b=number(node.left,env),number(node.right,env)
        if isinstance(node.op,ast.Add): return a+b
        if isinstance(node.op,ast.Sub): return a-b
        if isinstance(node.op,ast.Mult): return a*b
        if isinstance(node.op,ast.Div): return a/b
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='sqrt':
        return math.sqrt(number(node.args[0],env))
    raise ValueError('Not a scalar declaration')


def parameters(path):
    p={'PI':math.pi}
    for key,expr in re.findall(r'^(\w+)\s*=\s*([^;]+);',path.read_text('utf-8'),re.M):
        try: p[key]=number(ast.parse(expr,mode='eval').body,p)
        except (ValueError,KeyError,SyntaxError): pass
    return p


def clip_polygon(poly,axis,bound,lower):
    if not poly: return []
    result=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        da=(a[axis]-bound)*(1 if lower else -1)
        db=(b[axis]-bound)*(1 if lower else -1)
        if da>=0: result.append(a)
        if (da>=0)!=(db>=0):
            t=da/(da-db)
            result.append(tuple(a[k]+t*(b[k]-a[k]) for k in range(3)))
    return result


def intruding_surface_count(vertices,faces,low,high):
    count=0
    for face in faces:
        poly=[vertices[i] for i in face]
        if any(max(p[k] for p in poly)<low[k] or min(p[k] for p in poly)>high[k] for k in range(3)): continue
        for k in range(3):
            poly=clip_polygon(poly,k,low[k],True)
            poly=clip_polygon(poly,k,high[k],False)
            if not poly: break
        if len(poly)>=3:
            a=poly[0];area=0
            for b,c in zip(poly[1:-1],poly[2:]):
                d=[b[k]-a[k] for k in range(3)];e=[c[k]-a[k] for k in range(3)]
                cross=[d[1]*e[2]-d[2]*e[1],d[2]*e[0]-d[0]*e[2],d[0]*e[1]-d[1]*e[0]]
                area+=math.sqrt(sum(v*v for v in cross))/2
            if area>1e-10: count+=1
    return count


def inspect(root):
    cad='hertel_bench_v05_2.scad';p=parameters(root/cad);c=math.sqrt(.5)
    radius=p['saddle_radius'];sx,sy=p['saddle_cx'],p['saddle_cy']
    cx,cy=p['mirror_cx'],p['mirror_cy']
    require(abs(cx-cy-5)<1e-10,'Reflective plane changed')
    require(abs(math.hypot(sx,sy)-radius)<1e-10,'Nominal contact datum no longer on corner cut')
    uc,nc=c*(sx-cx+sy-cy),c*(sx-cx-sy+cy)
    def clearance(u0,u1,n0,n1):
        u=max(u0,min(uc,u1));n=max(n0,min(nc,n1))
        return math.hypot(u-uc,n-nc)-radius
    distances={
        'nominal_glass':clearance(-p['mirror_length']/2,p['mirror_length']/2,0,p['mirror_thickness']),
        'full_nominal_pocket':clearance(-p['mirror_slot_length']/2,p['mirror_slot_length']/2,p['mirror_slot_front'],p['mirror_slot_back']),
        'end_guard':clearance(-p['mirror_guard_u_outer'],-p['mirror_guard_u_inner'],p['mirror_guard_front'],p['mirror_guard_back_outer']),
        'rear_wall':clearance(-p['mirror_guard_u_outer'],p['mirror_guard_u_outer'],p['mirror_guard_back_inner'],p['mirror_guard_back_outer']),
        'reused_cap_strip':clearance(-27,27,-2,5)}
    require(min(distances.values())>.8,'Patient cut-out invaded by glass or guarded frame')
    rounded_lip_distances={k:v-p['saddle_edge_radius'] for k,v in distances.items()}
    require(rounded_lip_distances['nominal_glass']>2 and
            rounded_lip_distances['full_nominal_pocket']>1.5,
            'Glass clearance lost to the conservative rounded-lip envelope')
    rear_intersection=[sx+math.sqrt(radius*radius-(-9-sy)**2),-9]
    medial_intersection=[-5,sy+math.sqrt(radius*radius-(-5-sx)**2)]
    require(math.hypot(-5-sx,-9-sy)<radius,'Original 90-degree corner not removed')
    low=[-p['mirror_length']/2+.005,.005,p['mirror_bottom']+.005]
    high=[p['mirror_length']/2-.005,p['mirror_thickness']-.005,p['mirror_bottom']+p['mirror_height']-.005]
    mesh_checks=[];sources=[cad]
    for side,name in [(1,'right'),(-1,'left')]:
        for kind in ['head','cap_body','cap_markings','cap_reference']:
            relative=name+'_'+kind+'.stl';m=read_stl(root/relative);sources.append(relative)
            verts=[]
            for x,y,z in m['vertices']:
                if kind.startswith('cap_'):
                    x+=side*p['mirror_tangent_shift'];y=-y+p['mirror_tangent_shift'];z=p['cap_bottom']+p['cap_height']-z
                x=side*x
                verts.append((c*(x-cx+y-cy),c*(x-cx-y+cy),z))
            count=intruding_surface_count(verts,m['triangles'],low,high)
            require(count==0,'Exported surface intrudes into nominal glass interior: '+relative)
            mesh_checks.append({'file':relative,'glass_interior_surface_intersections':count})
    # The nearest corner of the end guard has y<0. The incoming zero ray
    # approaches from lower x at y=0, so its perpendicular distance is -y.
    near_u=-p['mirror_guard_u_inner'];near_n=p['mirror_guard_front']
    nearest_y=cy+c*(near_u-near_n)
    ray_gap=-nearest_y
    require(ray_gap>.3,'Near guard occludes the ideal zero ray')
    require(p['mirror_guard_u_inner']*2==p['mirror_slot_length'],'Successful 51-mm glass opening changed')
    require(p['cap_bottom']<p['mirror_bottom']+p['mirror_height']<p['cap_bottom']+p['cap_height'],'Cap does not cover glass upper edge')
    require(p['mirror_guard_back_inner']<5 and p['mirror_guard_back_outer']>3.4,'Rear guard/cap seam no longer overlaps')
    require(p['mirror_guard_u_outer']>25.5 and p['mirror_guard_u_inner']<27,'End guard/cap seam no longer overlaps')
    require(abs(p['thread_clearance_d']-.5)<1e-9 and abs(p['cap_thread_clearance_d']-.5)<1e-9,'Working thread allowance changed')
    return {'status':'PASS','version':'V05.2','scope':'Analytic cut-out/guard projections and exported mesh-to-glass surface clipping; no physical validation.',
        'sources':[{'file':f,'sha256':hashlib.sha256((root/f).read_bytes()).hexdigest()} for f in sources],
        'corner_circle':{'radius_mm':radius,'centre_mm':[sx,sy],'rear_edge_intersection_mm':rear_intersection,'medial_edge_intersection_mm':medial_intersection,'nominal_datum_mm':[0,0],'original_corner_removed':True},
        'minimum_xy_clearance_outside_corner_circle_mm':distances,
        'conservative_enlarged_radius_for_top_bottom_rounding_mm':radius+p['saddle_edge_radius'],
        'clearance_to_conservative_rounded_lip_circle_mm':rounded_lip_distances,
        'mirror_centre_xy_mm':[cx,cy],'mirror_z_mm':[p['mirror_bottom'],p['mirror_bottom']+p['mirror_height']],
        'unchanged_reflective_plane':'x-y=5, before head reflection',
        'ideal_zero_incident_ray_perpendicular_guard_gap_mm':ray_gap,
        'continuous_end_and_back_guard_to_cap_overlap':True,
        'glass_fit_checks':mesh_checks,'glass_box_inset_for_surface_checks_mm':.005,
        'limitations':['Curved seat datum is a chosen construction reference, not a proven repeatable anatomical contact point.',
            'Glass separation is evaluated over its full XY footprint independently of height; assembled printed tolerances still require measurement.',
            'The R12 central contact curve is rounded by 0.8 mm at the upper/lower edges. The cap has only about 0.011 mm clearance to a conservative R12.8 circle; this is not a manufacturing or anatomical clearance allowance. Glass remains more than 2.3 mm outside that larger circle.',
            'Mesh clipping checks surface intrusion into a slightly inset nominal glass box, excluding intended floor contact; it is not a general solid self-intersection proof.',
            'Nominal guard ray clearance does not establish a viewing-angle tolerance or measured optical performance.']}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);ap.add_argument('--write',action='store_true');args=ap.parse_args()
    root=args.root.resolve();r=inspect(root)
    if args.write: (root/'CORRECTED_GEOMETRY_QA.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__': main()
