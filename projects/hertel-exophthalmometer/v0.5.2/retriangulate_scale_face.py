#!/usr/bin/env python3
"""Remove a known OpenSCAD front-scale triangulation defect without moving vertices.

Only exact zero-area triangles on the rail's front face (Y=0), along the
common tick baseline (Z approximately 0.6 mm), are eligible. Their removal
leaves collinear boundary edges; those are split at existing vertices, and
adjacent triangles are fanned to their unchanged opposite vertex. No surface
point, hole boundary, or nominal dimension is moved or added. All other
closed-manifold checks must pass before and after the operation.

The input is preserved. Both input/output digests and geometric checks are
written to the requested audit JSON. Standard-library only.
"""
from collections import defaultdict
from pathlib import Path
import argparse
import hashlib
import json
import math
import struct
import sys

sys.dont_write_bytecode = True
from build_multimaterial_3mf import read_stl, mesh_stats, require


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def subtract(a, b):
    return tuple(a[k]-b[k] for k in range(3))


def exact_zero_area(points, face):
    a,b,c=(points[i] for i in face)
    return cross(subtract(b,a),subtract(c,a)) == (0.0,0.0,0.0)


def edge_uses(faces):
    uses=defaultdict(list)
    for i,face in enumerate(faces):
        for a,b in zip(face,face[1:]+face[:1]):
            uses[tuple(sorted((a,b)))].append((i,a,b))
    return uses


def split_vertices(points, edge, candidates):
    a,b=edge;pa,pb=points[a],points[b]
    delta=subtract(pb,pa)
    axis=max(range(3),key=lambda k:abs(delta[k]))
    require(delta[axis]!=0, 'Coincident endpoint coordinates are not supported')
    found=[]
    for i in candidates:
        if i in edge:
            continue
        d=subtract(points[i],pa)
        t=d[axis]/delta[axis]
        if 0<t<1 and cross(d,delta)==(0.0,0.0,0.0):
            found.append((t,i))
    return [i for t,i in sorted(found)]


def retriangulate(mesh):
    before=mesh_stats(mesh)
    require(before['boundary_or_nonmanifold_edges']==0 and
            before['inconsistent_oriented_edges']==0 and
            before['duplicate_faces']==0 and before['connected_shells']==1 and
            before['signed_volume_mm3']>0,
            'Input must already be one closed consistently oriented solid')
    points=mesh['vertices'];faces=mesh['triangles']
    zero=[i for i,f in enumerate(faces) if exact_zero_area(points,f)]
    require(len(zero)==before['degenerate_faces'],
            'Only exact zero-area triangles are eligible; near-zero geometry rejected')
    candidates={v for i in zero for v in faces[i]}
    require(all(abs(points[v][1])<1e-12 and abs(points[v][2]-.6)<2e-5
                for v in candidates),
            'Degenerate triangles occur outside the known front tick baseline')
    removed=set(zero)
    retained=[f for i,f in enumerate(faces) if i not in removed]
    uses=edge_uses(retained)
    require(all(len(u) in (1,2) for u in uses.values()), 'Unexpected retained topology')
    boundary={e:u for e,u in uses.items() if len(u)==1}
    require(all(v in candidates for edge in boundary for v in edge),
            'Removal created a boundary beyond the exact collinear defect')
    splits={e:split_vertices(points,e,candidates) for e in boundary}
    splits={e:p for e,p in splits.items() if p}
    out=[];split_faces=0
    for face in retained:
        active=[]
        for k in range(3):
            a,b=face[k],face[(k+1)%3]
            key=tuple(sorted((a,b)))
            if key in splits:
                sequence=splits[key] if a==key[0] else list(reversed(splits[key]))
                active.append((k,[a]+sequence+[b]))
        require(len(active)<=1, 'Multiple split edges in one face require a different algorithm')
        if not active:
            out.append(face)
        else:
            split_faces+=1
            k,sequence=active[0];opposite=face[(k+2)%3]
            out.extend((a,b,opposite) for a,b in zip(sequence,sequence[1:]))
    result={'vertices':points,'triangles':out,'source_encoding':mesh['source_encoding']}
    after=mesh_stats(result)
    require(after['topology_pass'], 'Retriangulated surface failed the complete mesh topology gate')
    require(before['min_xyz_mm']==after['min_xyz_mm'] and
            before['max_xyz_mm']==after['max_xyz_mm'], 'Bounds changed')
    volume_change=abs(before['signed_volume_mm3']-after['signed_volume_mm3'])
    require(volume_change<1e-8, 'Signed volume changed beyond arithmetic roundoff')
    require({v for f in faces for v in f}=={v for f in out for v in f},
            'The set of used original vertices changed')
    report={'method':'Remove exact zero-area front tick-baseline triangles; split exposed collinear edges at existing vertices; fan unchanged adjacent surface triangles.',
            'source_degenerate_faces':len(zero),'removed_exact_zero_area_triangles':len(zero),
            'adjacent_faces_retriangulated':split_faces,'split_collinear_edges':len(splits),
            'vertices_moved':0,'vertices_added':0,'used_vertex_set_unchanged':True,
            'physical_boundaries_unchanged':True,'bounds_unchanged':True,
            'absolute_signed_volume_change_mm3':volume_change,
            'before':before,'after':after}
    return result,report


def write_binary(mesh,path):
    with path.open('wb') as stream:
        stream.write(b'Front-scale face retriangulation; original vertex positions'.ljust(80,b'\0'))
        stream.write(struct.pack('<I',len(mesh['triangles'])))
        for face in mesh['triangles']:
            values=[value for vertex in face for value in mesh['vertices'][vertex]]
            stream.write(struct.pack('<12fH',0,0,0,*values,0))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--audit',type=Path,required=True)
    args=p.parse_args()
    require(args.input.resolve()!=args.output.resolve(),'Preserve input: select a separate output path')
    source=read_stl(args.input)
    require(source['source_encoding']=='binary','Use OpenSCAD --export-format=binstl to preserve coordinates exactly')
    result,report=retriangulate(source)
    write_binary(result,args.output)
    reread=read_stl(args.output);roundtrip=mesh_stats(reread)
    require(roundtrip['topology_pass'],'Written binary STL failed validation')
    require(set(reread['vertices'])==set(source['vertices']),'Binary round trip changed vertex coordinates')
    report.update({'status':'PASS','input':str(args.input),'output':str(args.output),
                   'input_sha256':hashlib.sha256(args.input.read_bytes()).hexdigest(),
                   'output_sha256':hashlib.sha256(args.output.read_bytes()).hexdigest(),
                   'written_mesh':roundtrip})
    args.audit.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
