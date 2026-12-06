#!/usr/bin/env python3
"""Build the three alternative V05.2 single-plate multipart 3MF jobs.

Builds local geometry and material-role metadata only. No slicing, printer
profiles, machine G-code, network operation or printer action is performed.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from build_multimaterial_3mf import (read_stl, bounds, require,
                                   write_multimaterial_3mf)


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe_path(root, relative):
    rel = Path(relative)
    require(not rel.is_absolute() and '..' not in rel.parts, 'Unsafe relative path')
    path = root / rel
    require(not path.is_symlink() and path.resolve().is_relative_to(root.resolve()),
            'Path escapes project root')
    return path


def load_meshes(root, plan):
    meshes, source_records = {}, []
    for part in plan['parts']:
        require(part['id'] not in meshes, 'Duplicate part id')
        file = safe_path(root, part['stl'])
        require(file.is_file(), 'Missing completed STL: ' + part['stl'])
        mesh = read_stl(file)
        mesh.update(material=part['material'],
                    allow_multiple_shells=part.get('allow_multiple_shells', False))
        meshes[part['id']] = mesh
        source_records.append({'part':part['id'], 'file':part['stl'],
                               'sha256':file_hash(file),
                               'size_bytes':file.stat().st_size})
    return meshes, source_records


def resolve_objects(plan, meshes):
    """Translate each logical assembly as a unit, never its inlay separately."""
    objects = []
    for item in plan['objects']:
        points = [point for key in item['parts'] for point in meshes[key]['vertices']]
        lo, _ = bounds(points)
        objects.append({'name':item['name'], 'parts':list(item['parts']),
                        'translation_mm':[item['min_xy_mm'][0]-lo[0],
                                          item['min_xy_mm'][1]-lo[1], -lo[2]]})
    require(len(objects)==plan['physical_printed_pieces'], 'Physical piece count mismatch')
    require(sum(len(o['parts']) for o in objects)==plan['material_component_instances'],
            'Material component count mismatch')
    rail = [o for o in objects if 'rail_body' in o['parts']]
    require((plan['job']=='caps_only' and not rail) or
            (len(rail)==1 and rail[0]['parts']==['rail_body','rail_markings']),
            'Rail body/inlay must remain together in one object')
    for side in ['right','left']:
        caps=[o for o in objects if side+'_cap_body' in o['parts']]
        require(len(caps)==1 and caps[0]['parts']==[side+'_cap_body',side+'_cap_markings',side+'_cap_reference'],
                'Each cap must retain all three aligned material volumes')
    return objects


def render_plate_preview(path_prefix, plan, report):
    """Draw explicitly labelled bounding boxes and the reserved tower region."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    fig = plt.figure(figsize=(9.0,10.3), facecolor='white')
    ax = fig.add_axes([0.10,0.28,0.82,0.65])
    ax.set_xlim(0,270); ax.set_ylim(0,270); ax.set_aspect('equal')
    ax.set_xticks(range(0,271,30)); ax.set_yticks(range(0,271,30))
    ax.grid(True,color='#d9e0e4',linewidth=0.65)
    ax.set_xlabel('X / mm'); ax.set_ylabel('Y / mm')
    ax.set_facecolor('#f5f7f8')
    legend = []
    for i,obj in enumerate(report['placement']['objects'],1):
        lo,hi = obj['min_xyz_mm'],obj['max_xyz_mm']
        env = obj['reserved_xy_envelope_mm']
        rail = 'rail_body' in obj['parts']
        color = '#4993a5' if rail else '#3e4651'
        ax.add_patch(Rectangle((env[0],env[1]),env[2]-env[0],env[3]-env[1],
                              facecolor='none',edgecolor=color,linewidth=0.7,
                              linestyle=(0,(4,3))))
        ax.add_patch(Rectangle((lo[0],lo[1]),hi[0]-lo[0],hi[1]-lo[1],
                              facecolor=color,edgecolor=color,alpha=0.20,linewidth=1.1))
        ax.text((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,str(i),ha='center',va='center',
                fontsize=9,fontweight='bold',color='#17252d')
        cap=any(key.endswith('_cap_body') for key in obj['parts'])
        label = ('rail: clear + black' if rail else obj['parts'][0].replace('_body','').replace('_',' ')+(' (clear / black / gold)' if cap else ''))
        legend.append(f'{i}. {label}')
    for keepout in plan['keepouts']:
        x0,y0,x1,y1 = keepout['xy_box_mm']
        tx0,ty0,tx1,ty1 = keepout['nominal_tower_xy_box_mm']
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,facecolor='#f4dec0',
                              edgecolor='#a8702c',linewidth=0.8,linestyle=(0,(4,3)),alpha=0.6))
        ax.add_patch(Rectangle((tx0,ty0),tx1-tx0,ty1-ty0,facecolor='none',
                              edgecolor='#a8702c',linewidth=1.0))
        ax.text((x0+x1)/2,(y0+y1)/2,'RESERVED\n40 x 40 mm\ntower footprint',
                fontsize=6.8,ha='center',va='center',color='#725022')
    title = 'Hertel V05.2 | '+{'upgrade':'Upgrade plate','caps_only':'Measuring caps only','complete':'Complete-build plate'}[plan['job']]
    fig.text(0.10,0.970,title,fontsize=17,fontweight='bold',color='#19313d')
    fig.text(0.10,0.946,f"{plan['physical_printed_pieces']} printed pieces | {plan['material_component_instances']} material components | one 270 x 270 mm plate",
             fontsize=10.2,color='#465962')
    cols = 2 if len(legend)>6 else 1
    rows = (len(legend)+cols-1)//cols
    for index,line in enumerate(legend):
        col,index_in_col = divmod(index,rows)
        fig.text(0.10+col*0.43,0.225-index_in_col*0.023,line,fontsize=9.1,color='#253b46')
    foot = ('Solid rectangles show part bounding boxes, not detailed silhouettes. Dashed boxes reserve 5 mm per side.\n'
            'The tower area is empty space reserved for local slicing; no tower, supports or brims are generated.\n'
            'Choose one of the three alternative jobs. Geometry/material roles only; local U1 settings are required.')
    fig.text(0.10,0.035,foot,fontsize=8.0,color='#4c606b',linespacing=1.55)
    fig.savefig(str(path_prefix)+'.svg',format='svg')
    fig.savefig(str(path_prefix)+'.png',format='png',dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--no-previews',action='store_true',help='Skip optional Matplotlib SVG/PNG previews')
    args = parser.parse_args()
    root = args.root.resolve()
    jobs = []
    for relative in ['upgrade.json','caps_only.json','complete.json']:
        plan = json.loads(safe_path(root,relative).read_text('utf-8'))
        require(plan['design_version']=='V05.2' and plan['units']=='millimeter','Unexpected design or units')
        require(plan['sequence_mode']=='by_layer','Sequential toolhead clearances have not been assessed')
        meshes,source_records = load_meshes(root,plan)
        objects = resolve_objects(plan,meshes)
        output = safe_path(root,plan['layout_file'])
        result = write_multimaterial_3mf(output,plan['title'],meshes,objects,plan['materials'],
                    orca_metadata=True,bed=plan['bed_size_mm'],margin=plan['margin_mm'],
                    keepouts=plan['keepouts'])
        counts = Counter(key for item in objects for key in item['parts'])
        result.update(job=plan['job'],plan=relative,plan_sha256=file_hash(root/relative),
                      physical_printed_pieces=plan['physical_printed_pieces'],
                      material_component_instances=plan['material_component_instances'],
                      component_counts=dict(counts),source_meshes=source_records,
                      source_cad={'file':plan['source_cad'],
                                  'sha256':file_hash(safe_path(root,plan['source_cad']))},
                      filament_mapping=plan['local_filament_mapping'])
        if not args.no_previews:
            prefix = output.parent / output.name.replace('.multimaterial.3mf','.top-view')
            render_plate_preview(prefix,plan,result)
            result['previews']=[{'file':str((prefix.with_suffix(prefix.suffix+suffix)).relative_to(root)),
                                 'sha256':file_hash(prefix.with_suffix(prefix.suffix+suffix))}
                                for suffix in ['.svg','.png']]
        jobs.append(result)
    report = {'status':'PASS: geometry/material layout checks', 'design_version':'V05.2',
              'job_choice':'Choose one alternative job: five-piece upgrade, two caps only, or twelve-piece complete build.',
              'V05_2_physical_print_test':'Not performed in this authoring session',
              'clinical_validation':False, 'jobs':jobs,
              'scripts':[{'file':name,'sha256':file_hash(root/name)}
                         for name in ['build_plates.py','build_multimaterial_3mf.py']],
              'limitations':['Actual Snapmaker Orca GUI import, slicing and toolhead mapping have not been performed here.',
                             'Material roles describe transparent/black/golden-yellow project filaments, not loaded physical tool numbers.',
                             'The empty tower reservation must be checked against the tower footprint actually generated locally.',
                             'No machine profiles, actual G-code, printer action or physical V05.2 result is produced.']}
    dest = root/'PLATE_QA.json'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'status':report['status'],'jobs':[{
                     'file':j['file'],'physical_pieces':j['physical_printed_pieces'],
                     'material_component_instances':j['material_component_instances'],
                     'lib3mf':j['independent_lib3mf']['status']} for j in jobs]},indent=2))


if __name__=='__main__':
    main()
