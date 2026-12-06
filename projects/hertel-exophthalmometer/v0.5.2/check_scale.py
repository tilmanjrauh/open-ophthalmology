#!/usr/bin/env python3
"""Check actual front-scale meshes, front BASE index, and sampled inlay seating.

Standard-library only. Tests the exported X/Z graduation geometry, its upright
numerals, Y-depth pockets and the compensated front reader. It is not printer
calibration or physical/clinical validation. --write explicitly stores a report.
"""
from collections import defaultdict
from pathlib import Path
import argparse
import hashlib
import json
import math
import sys

sys.dont_write_bytecode = True
from build_multimaterial_3mf import read_stl, bounds, require


def components(mesh):
    parents = list(range(len(mesh['vertices'])))
    def find(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i
    for a,b,c in mesh['triangles']:
        parents[find(b)] = find(a)
        parents[find(c)] = find(a)
    groups = defaultdict(list)
    for face in mesh['triangles']:
        groups[find(face[0])].append(face)
    return list(groups.values())


def signed_volume(vertices, faces):
    ids = {i for face in faces for i in face}
    ref = [sum(vertices[i][k] for i in ids)/len(ids) for k in range(3)]
    terms=[]
    for face in faces:
        a,b,c=([vertices[i][k]-ref[k] for k in range(3)] for i in face)
        terms.append((a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])
                      +a[2]*(b[0]*c[1]-b[1]*c[0]))/6)
    return math.fsum(terms)


def projected_triangles(mesh, axes=(0,2), depth_axis=1, faces=None):
    """Store triangles in chosen planar axes, with remaining coordinate as depth."""
    out=[]
    for face in mesh['triangles'] if faces is None else faces:
        a,b,c=(tuple(mesh['vertices'][i][k] for k in (*axes,depth_axis)) for i in face)
        det=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(det)>1e-12:
            out.append((a,b,c,det,min(a[0],b[0],c[0]),max(a[0],b[0],c[0]),
                        min(a[1],b[1],c[1]),max(a[1],b[1],c[1])))
    return out


def surface_depths_at(triangles,u0,v0):
    hits=[]
    for a,b,c,det,x0,x1,y0,y1 in triangles:
        if not (x0-1e-8<=u0<=x1+1e-8 and y0-1e-8<=v0<=y1+1e-8):
            continue
        u=((b[1]-c[1])*(u0-c[0])+(c[0]-b[0])*(v0-c[1]))/det
        v=((c[1]-a[1])*(u0-c[0])+(a[0]-c[0])*(v0-c[1]))/det
        w=1-u-v
        if min(u,v,w)>=-1e-8:
            hits.append(u*a[2]+v*b[2]+w*c[2])
    return hits


def check_numerals(ink):
    """Probe all seven segment centres in every numeral, including absent strokes.

    The expected shapes advance in rail-local +X and rise in +Z. This catches
    a reversed digit order or flipped numeral plane in the exported geometry.
    The assembly Z180 rotation maps rail-local +X to examiner screen-right.
    """
    visible_faces=[f for f in ink['triangles']
                   if all(abs(ink['vertices'][i][1]-.2)<2e-5 for i in f)]
    front=projected_triangles(ink,faces=visible_faces)
    segments={0:{0,1,2,3,4,5},1:{1,2},2:{0,1,6,4,3},3:{0,1,6,2,3},
              4:{5,6,1,2},5:{0,5,6,2,3},6:{0,5,6,4,2,3},7:{0,1,2},
              8:{0,1,2,3,4,5,6},9:{0,1,2,3,5,6}}
    probes=[(.9,2.95),(1.55,2.275),(1.55,.925),(.9,.25),
            (.25,.925),(.25,2.275),(.9,1.6)]
    checks=0
    for number in range(0,161,10):
        digits=[int(d) for d in str(number)]
        width=len(digits)*1.8+(len(digits)-1)*.45
        x0=-59.5+number+(1.4 if number==0 else 0)-width/2
        for i,digit in enumerate(digits):
            for segment,(dx,dz) in enumerate(probes):
                actual=bool(surface_depths_at(front,x0+i*2.25+dx,4.2+dz))
                require(actual==(segment in segments[digit]),
                        'Numeral shape/orientation mismatch at label '+str(number))
                checks+=1
    return checks


def inspect(root):
    relative=['rail_body.stl','rail_markings.stl',
              'right_head.stl','left_head.stl']
    body,ink,right,left=[read_stl(root/p) for p in relative]
    pieces=components(ink)
    require(len(pieces)==201,'Expected 161 ticks and 40 numeral islands')
    body_triangles=projected_triangles(body)
    tick_rows=[];digit_count=0;sample_errors=[];volumes=[]
    for faces in pieces:
        ids={i for face in faces for i in face}
        lo,hi=bounds([ink['vertices'][i] for i in ids])
        require(abs(lo[1]-.2)<2e-5 and abs(hi[1]-.8)<2e-5,'Wrong front inlay Y range')
        volume=signed_volume(ink['vertices'],faces)
        require(volume>0,'Reversed or empty material island')
        volumes.append(volume)
        if lo[2]<1:
            centre=(lo[0]+hi[0])/2
            indicated=round(centre+59.5)
            require(0<=indicated<=160 and abs(centre-(-59.5+indicated))<2e-5,
                    'Tick position does not match millimetre pitch')
            kind='10mm' if indicated%10==0 else '5mm' if indicated%5==0 else '1mm'
            width,length={'10mm':(.65,2.8),'5mm':(.55,2.0),'1mm':(.45,1.4)}[kind]
            require(abs((hi[0]-lo[0])-width)<2e-5 and
                    abs((hi[2]-lo[2])-length)<2e-5 and abs(lo[2]-.6)<2e-5,
                    'Tick width/height/emphasis mismatch')
            tick_rows.append({'value_mm':indicated,'x_centre_mm':centre,'kind':kind})
        else:
            digit_count+=1
            require(abs(lo[2]-4.2)<2e-5 and abs(hi[2]-7.4)<2e-5,
                    'Numeral outside the 3.2-mm front label band')
        visible_faces=[face for face in faces
                       if all(abs(ink['vertices'][i][1]-lo[1])<1e-7 for i in face)]
        require(visible_faces,'No visible front face for material island')
        face=visible_faces[0]
        x,z=[sum(ink['vertices'][i][k] for i in face)/3 for k in (0,2)]
        hits=surface_depths_at(body_triangles,x,z)
        require(hits,'Missing body surface behind the front inlay sample')
        floor=min(hits)
        error=abs(floor-hi[1]);sample_errors.append(error)
        require(error<2e-5,'Inlay sample is not seated at the matching front pocket floor')
    tick_rows.sort(key=lambda row:row['value_mm'])
    require([row['value_mm'] for row in tick_rows]==list(range(161)),'Missing/duplicated ticks')
    require(digit_count==40,'Unexpected numeral component count')
    pitch_error=max(abs(tick_rows[i+1]['x_centre_mm']-tick_rows[i]['x_centre_mm']-1)
                    for i in range(160))
    require(pitch_error<2e-5,'Tick pitch error')
    numeral_probes=check_numerals(ink)

    pointer_points=[(-12.5,51.15,3.0),(-12.5,51.75,3.0)]
    pointer_errors=[min(max(abs(a-b) for a,b in zip(p,q)) for q in left['vertices'])
                    for p in pointer_points]
    require(max(pointer_errors)<2e-5,'Actual front BASE pointer is not at its expected reference')
    left_front=projected_triangles(left)
    aperture_checks=0
    for x in (-20,-13,-5):
        for z in (2.5,5,9.5):
            depths=surface_depths_at(left_front,x,z)
            require(not any(51.12+2e-5<y<65+2e-5 for y in depths),
                    'Front BASE aperture is obstructed at a sampled point')
            aperture_checks+=1
    left_top=projected_triangles(left,axes=(0,1),depth_axis=2)
    for x in (-20,-13,-5):
        top=surface_depths_at(left_top,x,45)
        require(top and abs(max(top)-13)<2e-5,'Upper guide bridge changed at a sampled point')

    # Derive HOME from the actual guide/contact band. Far optical pillars may
    # extend past X46 elsewhere, so the complete head bounding box is wrong here.
    guide_points=[p for p in right['vertices']
                  if 38.85-2e-5<=p[1]<=50.85+2e-5 and -2e-5<=p[2]<=13+2e-5]
    require(guide_points,'No HOME guide vertices in the rail-contact band')
    guide_lo,guide_hi=bounds(guide_points)
    require(abs(guide_lo[0]+12.5)<2e-5 and abs(guide_hi[0]-46)<2e-5,
            'HOME guide extrema changed in the rail-contact band')
    stop_points=[p for p in body['vertices'] if p[2]>8+2e-5]
    require(stop_points,'No integrated rail-stop vertices')
    local_stop_inner=max(p[0] for p in stop_points)
    require(abs(local_stop_inner+118)<2e-5,'Fixed-stop inner face changed')
    home=-local_stop_inner-guide_hi[0]
    zero_world=home+guide_lo[0]
    zero_local=-zero_world
    require(abs(home-72)<2e-5 and abs(zero_local+59.5)<2e-5,
            'Photo-left HOME or rail-local zero derivation changed')
    examples=[]
    for base in [80,100,105,110,120,130,134]:
        other_datum=home-base
        pointer_world=other_datum-12.5
        pointer_rail_local=-pointer_world
        reading=pointer_rail_local-zero_local
        require(abs(reading-base)<2e-5,'Front base-reading arithmetic mismatch')
        examples.append({'nominal_base_mm':base,'home_world_x':home,
                         'other_datum_world_x':other_datum,'pointer_world_x':pointer_world,
                         'pointer_rail_local_x':pointer_rail_local,'indicated_mm':reading})
    return {'status':'PASS',
            'scope':'Exported mesh dimensions, numeral orientation, sampled front aperture and material seating; not physical calibration.',
            'sources':[{'file':p,'sha256':hashlib.sha256((root/p).read_bytes()).hexdigest()} for p in relative],
            'closed_material_islands':len(pieces),'tick_count':len(tick_rows),
            'numeral_islands':digit_count,'numbered_values':list(range(0,161,10)),
            'numeral_segment_probes':numeral_probes,'upright_numerals_advance_in_rail_local_positive_x':True,
            'zero_tick_local_x_mm':zero_local,'zero_numeral_offset_mm':1.4,
            'maximum_tick_pitch_error_mm':pitch_error,
            'tick_lengths_1_5_10_mm':[1.4,2.0,2.8],'tick_widths_1_5_10_mm':[.45,.55,.65],
            'positive_signed_volume_all_material_islands':True,
            'minimum_island_volume_mm3':min(volumes),
            'sampled_inlay_floor_checks':len(sample_errors),
            'maximum_sampled_floor_mismatch_mm':max(sample_errors),
            'sample_limit':'One interior XZ sample per material island, seven segment probes per numeral digit and nine aperture samples; not a general collision or self-intersection proof.',
            'inlay_y_mm':[.2,.8],'inlay_z_mm':[.6,7.4],
            'marked_rail_face':'local Y=0, mapped to examiner/front +Y by assembly Z180 rotation',
            'nominal_mark_recess_mm':.2,'front_window_unreflected_x_mm':[4,21],
            'front_window_y_mm':[51.12,65],'front_window_z_mm':[2.2,9.8],
            'sampled_aperture_checks':aperture_checks,'upper_guide_bridge_samples':3,
            'base_reader_head':'CAD side -1; photo-right',
            'pointer_vertex_errors_mm':pointer_errors,'pointer_tip_z_mm':3,
            'home_head':'CAD side +1; photo-left, seated against integrated fixed stop',
            'home_guide_contact_band_x_mm':[guide_lo[0],guide_hi[0]],
            'base_examples':examples,'home_against_stop_required':True,
            'assembly_transform_assumption':'Rail and end stop rotate 180 degrees about Z and translate Y=50.85, Z=2; HOME at X=72, BASE at X=72-B.',
            'V05_1_physical_calibration':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args();root=args.root.resolve()
    report=inspect(root)
    if args.write:
        (root/'SCALE_AND_BASE_QA.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
