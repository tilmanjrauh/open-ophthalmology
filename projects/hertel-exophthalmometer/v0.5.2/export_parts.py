#!/usr/bin/env python3
"""Export selected V05.2 manufacturing parts to a separate directory.

Requires installed OpenSCAD. The rail body receives a documented exact
front-face retriangulation when OpenSCAD emits zero-area tick-baseline faces;
no vertex positions or physical boundaries are changed. No geometric repair,
automatic installation, slicing, network use or printer action is performed.
Existing output requires explicit --overwrite.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode=True
from build_multimaterial_3mf import read_stl, checked_stats, require
from retriangulate_scale_face import retriangulate, write_binary


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--part',action='append',help='Repeat an inventory part id; default is all')
    parser.add_argument('--openscad',default='openscad')
    parser.add_argument('--overwrite',action='store_true')
    args=parser.parse_args();root=args.root.resolve();output=args.output.resolve()
    require(not output.is_relative_to(root),'Use a working output directory outside the frozen package')
    inventory=json.loads((root/'inventory.json').read_text('utf-8'))
    parts={p['id']:p for p in inventory['parts']}
    selected=list(dict.fromkeys(args.part or parts))
    require(all(p in parts for p in selected),'Unknown part id')
    executable=shutil.which(args.openscad)
    require(executable is not None,'OpenSCAD not installed; use supplied STL or provide --openscad')
    outputs=[output/(name+'.stl') for name in selected]+[output/'EXPORT_RECORD.json']
    if 'rail_body' in selected:
        outputs += [output/'rail_body.raw.stl', output/'rail_body.face_retriangulation.json']
    require(args.overwrite or not any(p.exists() for p in outputs),'Output exists; choose a fresh directory')
    output.mkdir(parents=True,exist_ok=True)
    def snapshot():
        return [{'path':p,'sha256':hashlib.sha256((root/p).read_bytes()).hexdigest()}
                for p in inventory['source_files']]
    source=snapshot();env=os.environ.copy()
    if sys.platform.startswith('linux') and not env.get('DISPLAY'):
        env.setdefault('QT_QPA_PLATFORM','offscreen')
    rows=[]
    for name in selected:
        part=parts[name]
        face_audit=None
        with tempfile.TemporaryDirectory(prefix='.hertel-v05_2-',dir=output) as temp:
            path=Path(temp)/(name+'.stl')
            command=[executable,'--hardwarnings','--export-format','binstl','-o',str(path),
                     '-D','part="'+part['cad_selector']+'"',str(root/inventory['source_files'][0])]
            run=subprocess.run(command,capture_output=True,text=True,env=env,timeout=900)
            require(run.returncode==0,'OpenSCAD export failed for '+name+'\n'+run.stderr)
            mesh=read_stl(path)
            if name=='rail_body':
                raw_mesh=mesh
                raw_digest=hashlib.sha256(path.read_bytes()).hexdigest()
                corrected,face_audit=retriangulate(raw_mesh)
                corrected_path=Path(temp)/'rail_body.retriangulated.stl'
                write_binary(corrected,corrected_path)
                mesh=read_stl(corrected_path)
                require(set(mesh['vertices'])==set(raw_mesh['vertices']),
                        'Front-face retriangulation moved or added a vertex')
                face_audit.update({'status':'PASS','input':'rail_body.raw.stl',
                                   'output':'rail_body.stl','input_sha256':raw_digest,
                                   'output_sha256':hashlib.sha256(corrected_path.read_bytes()).hexdigest()})
                shutil.copyfile(path,output/'rail_body.raw.stl')
                path=corrected_path
            mesh['allow_multiple_shells']=part.get('allow_multiple_shells',False)
            stats=checked_stats(mesh)
            require(abs(stats['min_xyz_mm'][2]-part['expected_min_z_mm'])<2e-5,
                    'Unexpected manufacturing Z for '+name)
            require(snapshot()==source,'CAD changed during export')
            path.replace(output/(name+'.stl'))
            if face_audit is not None:
                face_audit['written_mesh']=stats
                (output/'rail_body.face_retriangulation.json').write_text(
                    json.dumps(face_audit,indent=2)+'\n')
        rows.append({'part':name,'file':name+'.stl',
                     'sha256':hashlib.sha256((output/(name+'.stl')).read_bytes()).hexdigest(),
                     'mesh_checks':stats,'openscad_output':run.stderr.strip(),
                     'face_retriangulation_audit':
                         'rail_body.face_retriangulation.json' if face_audit is not None else None})
        print('Exported '+name,flush=True)
    report={'source_snapshot':source,'exports':rows,'geometric_repairs':False,
            'dimension_preserving_front_face_retriangulation': 'rail_body' in selected,
            'vertex_positions_moved_or_added':False,
            'scope':'Digital export/mesh checks only; no physical validation or printer operation.'}
    (output/'EXPORT_RECORD.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main()
