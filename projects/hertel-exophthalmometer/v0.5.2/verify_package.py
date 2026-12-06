#!/usr/bin/env python3
"""Read-only V05.2 file, mesh, material-layout and base-scale checks.

No mesh repair, installation, network access, slicing or printer operation.
Optional installed lib3mf provides an additional strict format readback.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

sys.dont_write_bytecode=True
from build_multimaterial_3mf import (require, read_stl, checked_stats,
    check_placements, verify_multimaterial_3mf, lib3mf_check)
from build_plates import load_meshes, resolve_objects, safe_path
from check_scale import inspect as inspect_scale
from check_corrected_geometry import inspect as inspect_geometry
from check_cap_scale import inspect as inspect_caps


def sha(path):
    data = path.read_bytes()
    if path.suffix in ('.scad', '.svg'):
        data = data.replace(b'\r\n', b'\n')
    return hashlib.sha256(data).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--no-lib3mf',action='store_true')
    args=parser.parse_args();root=args.root.resolve()
    inventory=json.loads((root/'inventory.json').read_text('utf-8'))
    require(inventory['design_version']=='V05.2','Wrong inventory version')
    expected={row['file'] for row in inventory['parts']}
    actual={p.relative_to(root).as_posix() for p in root.glob('*.stl') if p.is_file()}
    require(expected==actual,'STL inventory mismatch')
    summaries=[]
    for row in inventory['parts']:
        path=safe_path(root,row['file'])
        require(sha(path)==row['sha256'],'Source mesh identity changed: '+row['id'])
        mesh=read_stl(path);mesh['allow_multiple_shells']=row.get('allow_multiple_shells',False)
        stats=checked_stats(mesh)
        require(abs(stats['min_xyz_mm'][2]-row['expected_min_z_mm'])<2e-5,
                'Manufacturing Z changed: '+row['id'])
        require(max(abs(a-b) for a,b in zip(stats['size_mm'],row['size_mm']))<2e-5,
                'Mesh dimensions changed: '+row['id'])
        summaries.append({'id':row['id'],'triangles':stats['triangles'],
                          'closed_shells':stats['connected_shells'],'topology':'PASS'})
    export=json.loads((root/'EXPORT_RECORD.json').read_text('utf-8'))
    for row in export['source_snapshot']:
        require(sha(safe_path(root,row['path']))==row['sha256'],'CAD changed since exports')
    for row in export['exports']:
        require(sha(safe_path(root,row['file']))==row['sha256'],'Exported STL changed')
    carry=json.loads((root/'CARRIED_FORWARD_PARTS.json').read_text('utf-8'))
    for row in carry['parts']:
        require(sha(safe_path(root,row['file']))==row['sha256'],'Retained V05.1 part changed')
    expected_layouts={'V05_2_upgrade.multimaterial.3mf','V05_2_caps_only.multimaterial.3mf','V05_2_complete_build.multimaterial.3mf'}
    require({p.name for p in root.iterdir() if p.suffix.lower()=='.3mf'}==expected_layouts | {'U1_complete_marked.3mf'},
            'Unexpected layout file inventory')
    layouts=[]
    for name in ['upgrade','caps_only','complete']:
        plan=json.loads((root/(name+'.json')).read_text('utf-8'))
        meshes,_=load_meshes(root,plan);objects=resolve_objects(plan,meshes)
        placement=check_placements(objects,meshes,plan['bed_size_mm'],plan['margin_mm'],plan['keepouts'])
        path=safe_path(root,plan['layout_file'])
        readback=verify_multimaterial_3mf(path,meshes,objects,plan['materials'])
        independent=({'status':'NOT_RUN','reason':'Explicit --no-lib3mf'} if args.no_lib3mf
                     else lib3mf_check(path,meshes,objects,plan['materials']))
        layouts.append({'file':plan['layout_file'],'physical_pieces':len(objects),
                        'material_component_instances':sum(len(o['parts']) for o in objects),
                        'placement':placement['status'],'readback':readback['status'],
                        'lib3mf':independent})
    scale=inspect_scale(root)
    corrected_geometry=inspect_geometry(root)
    cap_scale=inspect_caps(root)
    artwork=json.loads((root/'OPTICAL_SCALE_ARTWORK_QA.json').read_text('utf-8'))
    require(sha(root/'Skalenblatt_V05_1.pdf')==artwork['pdf_sha256'],'Optical scale PDF changed')
    for row in artwork['scale_files']:
        require(sha(safe_path(root,row['file']))==row['sha256'],'Optical scale artwork changed')
    require(sha(root/'U1_complete_marked.3mf') ==
            '18b7d61d064b6771cb2d43855bd7dcf19afe9f49a344c5f9fce575c8933a67ce',
            'U1 layout changed')
    print(json.dumps({'status':'PASS: digital checks','U1_layout_sha256':'PASS',
                      'source_mesh_types':len(summaries),'meshes':summaries,
                      'alternative_jobs':layouts,'scale_and_base':scale['status'],
                      'corrected_geometry':corrected_geometry['status'],'cap_scale':cap_scale['status'],'optical_artwork':'PASS',
                      'tick_count':scale['tick_count'],'material_islands':scale['closed_material_islands'],
                      'limitations':'Digital checks cannot establish physical fit, calibration or clinical performance.',
                      'actions':'Read-only; no repairs, slicing, network or printer actions.'},indent=2))


if __name__=='__main__':
    main()
