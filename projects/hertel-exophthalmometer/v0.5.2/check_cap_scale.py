#!/usr/bin/env python3
"""Independent checks of the V05.2 measuring-cap meshes and ideal projection.

Checks actual material prisms, per-side glyph orientation, same-value reference
positions, pocket seating, nominal +Y visibility, residual front wall and cap
envelope. The ideal optical calculation is not physical/clinical validation.
No geometry is modified. Python standard library only.
"""
from pathlib import Path
from collections import defaultdict
import argparse, hashlib, json, math, sys
sys.dont_write_bytecode=True
C=math.sqrt(.5)
N_VISIBLE=-1.8
N_FLOOR=-1.2
Z_BOTTOM=38.0
Z_TOP=42.0
TOL=1e-4


def require(condition,message):
    if not condition: raise AssertionError(message)


def components(mesh):
    parents=list(range(len(mesh['vertices'])))
    def find(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]];i=parents[i]
        return i
    for a,b,c in mesh['triangles']:
        parents[find(b)]=find(a);parents[find(c)]=find(a)
    groups=defaultdict(list)
    for face in mesh['triangles']: groups[find(face[0])].append(face)
    return list(groups.values())


def bounds(points):
    return ([min(p[k] for p in points) for k in range(3)],
            [max(p[k] for p in points) for k in range(3)])


def to_uvz(point,side):
    # Undo the preserved roof-down cap print orientation and its tangent
    # compensation; unreflect X only to inspect a common mirror UV frame.
    x,y,z=point
    ax=side*(x+side*2.1);ay=-y+2.1;az=42-z
    return (C*((ax-22.1)+(ay-17.1)),C*((ax-22.1)-(ay-17.1)),az)


def to_world(point):
    u,n,z=point
    return (22.1+C*(u+n),17.1+C*(u-n),z)


def projected_triangles(vertices,faces,axes=(0,2),depth=1):
    result=[]
    for face in faces:
        q=[(vertices[i][axes[0]],vertices[i][axes[1]],vertices[i][depth]) for i in face]
        a,b,c=q
        det=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(det)>1e-12:
            result.append((a,b,c,det,min(p[0] for p in q),max(p[0] for p in q),min(p[1] for p in q),max(p[1] for p in q)))
    return result


def hits_at(triangles,x,z):
    hits=[]
    for a,b,c,det,x0,x1,z0,z1 in triangles:
        if not (x0-1e-7<=x<=x1+1e-7 and z0-1e-7<=z<=z1+1e-7): continue
        u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(z-c[1]))/det
        v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(z-c[1]))/det
        w=1-u-v
        if min(u,v,w)>=-1e-7: hits.append(u*a[2]+v*b[2]+w*c[2])
    clean=[]
    for t in sorted(hits):
        if not clean or abs(t-clean[-1])>2e-5: clean.append(t)
    return clean


def point_on_front(triangles,u,z):
    return bool(hits_at(triangles,u,z))


def glyph_segments(d):
    return {0:{0,1,2,3,4,5},1:{1,2},2:{0,1,6,4,3},3:{0,1,6,2,3},4:{5,6,1,2},
            5:{0,5,6,2,3},6:{0,5,6,4,2,3},7:{0,1,2},8:{0,1,2,3,4,5,6},9:{0,1,2,3,5,6}}[d]


def optical_check():
    a=-math.sqrt(2)*N_VISIBLE
    max_error=0.;max_exact=0.;max_nearest=0.;count=0
    rows=[]
    for half in range(61):
        e=half/2
        for d in range(10,41,5):
            for Y in [150,300,600,1000]:
                for name,q in [('fixed18',18.),('exact',e),('nearest',math.floor(e+.5))]:
                    # Independent vector reflection in x-y=5, then a line/plane intersection.
                    T=(-d,e);normal=(C,-C);dot=(T[0]-5)*normal[0]+T[1]*normal[1]
                    V=(T[0]-2*dot*normal[0],T[1]-2*dot*normal[1]);E=(q+5,Y)
                    D=(V[0]-E[0],V[1]-E[1]);t=((5-a)-(E[0]-E[1]))/(D[0]-D[1])
                    P=(E[0]+t*D[0],E[1]+t*D[1]);k=P[0]-5
                    scalar=(e*(Y-a)+q*(d+5+a))/(Y+d+e+5-q)
                    error=abs(k-scalar);require(error<1e-10,'Cap vector/scalar projection disagrees');max_error=max(max_error,error)
                    bias=(q-e)*(d+e+5+a)/(Y+d+e+5-q)
                    require(abs((k-e)-bias)<1e-10,'Cap bias identity failed')
                    if name=='exact': max_exact=max(max_exact,abs(k-e));require(abs(k-e)<1e-10,'Matched guide not exact')
                    if name=='nearest':
                        bound=.5*(d+e+5+a)/(Y+d+e+5-q)
                        require(abs(k-e)<=bound+1e-10,'Nearest-guide ideal bound exceeded');max_nearest=max(max_nearest,abs(k-e))
                    count+=1
    for e in [0,10,18,20,30]:
        k=(e*(300-a)+18*(25+5+a))/(300+25+e+5-18)
        rows.append({'true_e_mm':e,'apparent_cap_k_mm':k,'bias_mm':k-e})
    return {'status':'PASS: ideal horizontal projection only','configurations':count,'forward_offset_mm':a,
            'maximum_vector_scalar_difference_mm':max_error,'maximum_exact_matched_guide_error_mm':max_exact,
            'maximum_nearest_guide_error_in_this_grid_mm':max_nearest,'fixed18_d25_Y300_examples':rows,
            'formula':'k=[e(Y-a)+q(d+5+a)]/[Y+d+e+5-q], a=2.545584412',
            'scope':'Does not model eye height, pitch/roll, visual interpolation across vertically separated objects, finite aperture, refraction, anatomical seating or print error.'}


def inspect(root,read_stl=None,mesh_dir=None):
    if read_stl is None:
        sys.path.insert(0,str(root))
        from build_multimaterial_3mf import read_stl
    mesh_dir=mesh_dir or root
    rows=[];sources=[]
    for side,name in [(1,'right'),(-1,'left')]:
        loaded={}
        for kind in ['body','markings','reference']:
            path=mesh_dir/(name+'_cap_'+kind+'.stl');m=read_stl(path)
            sources.append({'file':str(path.relative_to(root)) if path.is_relative_to(root) else path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
            loaded[kind]={'mesh':m,'uvz':[to_uvz(p,side) for p in m['vertices']]}
        body=loaded['body'];ink=loaded['markings'];gold=loaded['reference']
        ink_parts=components(ink['mesh']);gold_parts=components(gold['mesh'])
        require(len(ink_parts)==42,'Expected 30 black ticks and 12 black numeral islands')
        require(len(gold_parts)==1,'Expected one gold reference island')
        body_normal=projected_triangles(body['uvz'],body['mesh']['triangles'])
        body_world=projected_triangles([to_world(p) for p in body['uvz']],body['mesh']['triangles'])
        tick_values=[];digit_count=0;front_samples=[];pocket_errors=[];n_errors=[];black_intervals=[]
        for material,item,groups in [('black',ink,ink_parts),('gold',gold,gold_parts)]:
            vertices=item['uvz'];mesh=item['mesh']
            for faces in groups:
                ids={i for f in faces for i in f};lo,hi=bounds([vertices[i] for i in ids])
                n_errors.extend([abs(lo[1]-N_VISIBLE),abs(hi[1]-N_FLOOR)])
                require(max(abs(lo[1]-N_VISIBLE),abs(hi[1]-N_FLOOR))<TOL,'Wrong inlay normal depth/plane')
                if material=='black': black_intervals.append((lo[0],hi[0]))
                if material=='black' and hi[2]<39.5:
                    uc=(lo[0]+hi[0])/2;e=round((uc-1.8)/math.sqrt(2)+17.1)
                    require(e in range(31) and e!=18,'Unexpected black tick value')
                    wanted=math.sqrt(2)*(e-17.1)+1.8
                    width=.6 if e%10==0 else .5 if e%5==0 else .4
                    height=1.2 if e%5==0 else .8
                    require(abs(uc-wanted)<TOL and abs((hi[0]-lo[0])-width)<TOL,'Tick centre or width differs')
                    require(abs(lo[2]-38.2)<TOL and abs(hi[2]-(38.2+height))<TOL,'Tick height differs')
                    tick_values.append(e)
                elif material=='black':
                    digit_count+=1;require(lo[2]>=39.8-TOL and hi[2]<=41.8+TOL,'Numeral exceeds 2-mm label band')
                else:
                    uc=(lo[0]+hi[0])/2;wanted=math.sqrt(2)*(18-17.1)+1.8
                    require(abs(uc-wanted)<TOL and abs(hi[0]-lo[0]-.6)<TOL,'Gold reference has wrong centre or width')
                    require(abs(lo[2]-38.2)<TOL and abs(hi[2]-41.8)<TOL,'Gold stripe does not cover intended height')
                    gold_interval=(lo[0],hi[0])
                front=[f for f in faces if all(abs(vertices[i][1]-N_VISIBLE)<TOL for i in f)]
                require(front,'Missing exposed coloured face')
                samples=[]
                for f in front:
                    u=sum(vertices[i][0] for i in f)/3;z=sum(vertices[i][2] for i in f)/3
                    samples.append((u,N_VISIBLE,z));front_samples.append((u,N_VISIBLE,z))
                # One interior face point per island measures normal floor seating.
                u,n,z=samples[0];hits=hits_at(body_normal,u,z)
                require(hits,'No cap body at inlay floor')
                behind=[v for v in hits if v>N_VISIBLE+1e-3]
                require(behind,'No pocket floor behind inlay')
                floor=min(behind);error=abs(floor-N_FLOOR);pocket_errors.append(error)
                require(error<TOL,'Inlay is not seated at actual pocket floor: '+str((name,material,u,z,hits,error)))
        require(sorted(tick_values)==[v for v in range(31) if v!=18],'Black tick inventory mismatch')
        require(digit_count==12,'Numeral inventory mismatch')
        gaps=[max(gold_interval[0]-b, a-gold_interval[1]) for a,b in black_intervals]
        require(min(gaps)>0,'Black/gold projected material intervals overlap')
        # Every exposed front-face triangle supplies a visibility sample. Cast
        # toward world +Y from its real ink surface through the sheared mouth.
        occluded=[];maximum_front_body_delta=-1e9
        for u,n,z in front_samples:
            x,y,z=to_world((u,n,z));hits=hits_at(body_world,x,z)
            if hits:
                delta=max(hits)-y;maximum_front_body_delta=max(maximum_front_body_delta,delta)
                if delta>2e-4: occluded.append((u,z,delta))
        require(not occluded,'Cap body occludes exposed inlay along nominal +Y sightline: '+str(occluded[:3]))
        # Glyph tests in screen coordinates, independently of authoring transform.
        # Image-right h=-side*u; each complete number must read left-to-right.
        front_faces=[f for f in ink['mesh']['triangles'] if all(abs(ink['uvz'][i][1]-N_VISIBLE)<TOL for i in f)]
        front_ink=projected_triangles(ink['uvz'],front_faces)
        glyph_probes=0
        w,h,r,gap=1.7,2.0,.2,.45
        segment_points=[(w/2,h-r),(w-r,3*h/4),(w-r,h/4),(w/2,r),(r,h/4),(r,3*h/4),(w/2,h/2)]
        for value in range(0,31,5):
            digits=list(map(int,str(value)));width=len(digits)*w+(len(digits)-1)*gap
            uc=math.sqrt(2)*(value-17.1)+1.8;hc=-side*uc
            for i,digit in enumerate(digits):
                for seg,(px,pz) in enumerate(segment_points):
                    screen_h=hc-width/2+i*(w+gap)+px;u=-side*screen_h;z=39.8+pz
                    actual=point_on_front(front_ink,u,z);expected=seg in glyph_segments(digit)
                    require(actual==expected,f'Wrong/upright glyph probe {name} value{value} digit{i} segment{seg}')
                    glyph_probes+=1
        # At the gold reference in the lower pocket band the actual front wall
        # spans n=-1.2 to the original mirror slot front n=-0.4.
        ug=math.sqrt(2)*(18-17.1)+1.8;hits=[v for v in hits_at(body_normal,ug,38.6) if v>N_VISIBLE+1e-3]
        require(len(hits)>=2,'Missing wall section at reference stripe')
        require(abs(hits[0]-N_FLOOR)<TOL and abs(hits[1]-(-.4))<TOL,'Mirror-slot/front-wall section changed')
        remaining=hits[1]-hits[0];require(remaining>=.8-TOL,'Front wall thinner than0.8mm')
        # Material union must retain exactly the old cap external envelope.
        all_print=[p for item in loaded.values() for p in item['mesh']['vertices']]
        newlo,newhi=bounds(all_print)
        # Frozen V04/V05.1 cap bounds, in its retained print coordinates.
        reference_bounds={'right': ([-0.5060958862304688, -35.50609588623047, 0.0], [43.89188003540039, 8.891881942749023, 4.0]), 'left': ([-43.89188003540039, -35.50609588623047, 0.0], [0.5060958862304688, 8.891881942749023, 4.0])}
        oldlo,oldhi=reference_bounds[name]
        env_error=max(abs(a-b) for a,b in zip(newlo+newhi,oldlo+oldhi))
        require(env_error<TOL,'Measuring cap envelope changed')
        refs=[{'value_mm':e,'u_mm':math.sqrt(2)*(e-17.1)+1.8,'x_mm':e+5,'y_mm':e-math.sqrt(2)*N_VISIBLE} for e in [0,5,10,15,18,20,25,30]]
        rows.append({'side':side,'part_prefix':name+'_cap','black_islands':len(ink_parts),'gold_islands':1,'black_ticks':sorted(tick_values),'numeral_islands':digit_count,'glyph_on_off_probes':glyph_probes,'glyph_direction':'upright from examiner; values increase image-left' if side==1 else 'upright from examiner; values increase image-right','front_face_triangle_visibility_samples':len(front_samples),'occluded_nominal_plus_Y_samples':len(occluded),'maximum_body_surface_minus_ink_y_mm':maximum_front_body_delta,'sampled_inlay_floor_checks':len(pocket_errors),'maximum_floor_error_mm':max(pocket_errors),'maximum_inlay_plane_error_mm':max(n_errors),'minimum_black_gold_u_gap_mm':min(gaps),'actual_remaining_front_wall_mm':remaining,'cap_external_envelope_max_error_mm':env_error,'nominal_mark_references':refs})
    return {'status':'PASS','version':'V05.2','sources':sources,'cap_checks':rows,'ideal_projection':optical_check(),'limitations':['Checks electronic geometry, material boundaries and nominal rays, not manufacturing performance or clinical accuracy.','Visibility is sampled at every exposed inlay-face triangle centroid along nominal +Y; finite observer angle and print tolerances require physical checks.','Cap and front film occupy different heights; the optical formula models horizontal projection only.','The gold18 reference is not a universal fixed alignment for all measurements. Retain mirror strips for supplemental bench comparison.']}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);ap.add_argument('--mesh-dir',type=Path);ap.add_argument('--write',action='store_true');args=ap.parse_args();root=args.root.resolve()
    sys.path.insert(0,str(root));from build_multimaterial_3mf import read_stl
    report=inspect(root,read_stl,args.mesh_dir.resolve() if args.mesh_dir else None)
    if args.write: (root/'CAP_SCALE_QA.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__': main()
