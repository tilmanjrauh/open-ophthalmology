#!/usr/bin/env python3
"""Build/check aligned multipart 3MF geometry with logical material assignments.

No printer presets, process presets, toolhead mapping, G-code or network actions.
Standard 3MF component geometry preserves local alignment. Optional Orca metadata
maps parts to logical filaments only; local slicer/toolhead mapping must be checked.

The STL/topology helpers are retained from the project's V04 build_layouts.py.
"""
from collections import defaultdict
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
sys.dont_write_bytecode = True
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
RELS = "http://schemas.openxmlformats.org/package/2006/relationships"
TYPES = "http://schemas.openxmlformats.org/package/2006/content-types"
MODEL_REL = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"
MODEL_TYPE = "application/vnd.ms-package.3dmanufacturing-3dmodel+xml"
REL_TYPE = "application/vnd.openxmlformats-package.relationships+xml"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"
MODEL_PATH = "3D/3dmodel.model"
CONFIG_PATH = "Metadata/model_settings.config"
IDENTITY = [1,0,0,0,1,0,0,0,1]
DESCRIPTION = ("Hertel V05.2 geometry and logical material assignments only. "
               "No machine profiles, temperatures, toolhead mapping or G-code. "
               "Keep each aligned rail or cap with all its material volumes in one object. "
               "Map logical filaments 1/2/3 to transparent/black/golden yellow locally.")


def require(condition, message):
    if not condition:
        raise ValueError(message)

def read_stl(path):
    """Read binary STL (including 'solid' headers) or ordinary ASCII STL.

    Exact equal vertex coordinates are deduplicated; no tolerance-based repair
    or welding is performed. Source normals and binary colour attributes are
    not used to modify geometry.
    """
    data = path.read_bytes()
    raw_faces = []
    binary_count = struct.unpack_from("<I", data, 80)[0] if len(data) >= 84 else -1
    if binary_count >= 0 and len(data) == 84 + 50 * binary_count:
        for index in range(binary_count):
            record = struct.unpack_from("<12fH", data, 84 + 50 * index)
            raw_faces.append(tuple(tuple(record[3 + 3 * k:6 + 3 * k]) for k in range(3)))
        encoding = "binary"
    else:
        text = data.decode("ascii")
        points = []
        facet_count = 0
        for line in text.splitlines():
            fields = line.strip().split()
            if fields and fields[0].lower() == "facet":
                facet_count += 1
            if fields and fields[0].lower() == "vertex":
                require(len(fields) == 4, "Malformed STL vertex: %s" % path.name)
                points.append(tuple(float(value) for value in fields[1:]))
        require(len(points) % 3 == 0 and len(points) == 3 * facet_count,
                "ASCII STL facet/vertex count mismatch: %s" % path.name)
        raw_faces = [tuple(points[i:i + 3]) for i in range(0, len(points), 3)]
        encoding = "ascii"
    require(raw_faces, "Empty STL: %s" % path.name)
    vertices, triangles, lookup = [], [], {}
    for face in raw_faces:
        indices = []
        for point in face:
            require(all(math.isfinite(value) for value in point), "Non-finite STL coordinate")
            if point not in lookup:
                lookup[point] = len(vertices)
                vertices.append(point)
            indices.append(lookup[point])
        triangles.append(tuple(indices))
    return {"vertices": vertices, "triangles": triangles, "source_encoding": encoding}

def bounds(vertices):
    lo = [min(vertex[axis] for vertex in vertices) for axis in range(3)]
    hi = [max(vertex[axis] for vertex in vertices) for axis in range(3)]
    return lo, hi

def mesh_stats(mesh):
    vertices, triangles = mesh["vertices"], mesh["triangles"]
    require(vertices and triangles, "Empty mesh")
    lo, hi = bounds(vertices)
    edges = defaultdict(list)
    degenerate = 0
    duplicate = 0
    seen = set()
    ref = tuple(sum(point[axis] for point in vertices) / len(vertices) for axis in range(3))
    volume_terms = []
    for face_index, face in enumerate(triangles):
        require(len(face) == 3 and all(0 <= i < len(vertices) for i in face), "Invalid triangle index")
        face_key = tuple(sorted(face))
        duplicate += face_key in seen
        seen.add(face_key)
        a, b, c = (vertices[i] for i in face)
        ab = tuple(b[k] - a[k] for k in range(3))
        ac = tuple(c[k] - a[k] for k in range(3))
        cross = (ab[1] * ac[2] - ab[2] * ac[1],
                 ab[2] * ac[0] - ab[0] * ac[2],
                 ab[0] * ac[1] - ab[1] * ac[0])
        degenerate += len(set(face)) < 3 or sum(v * v for v in cross) <= 1e-20
        ar, br, cr = (tuple(point[k] - ref[k] for k in range(3)) for point in (a, b, c))
        volume_terms.append((ar[0] * (br[1] * cr[2] - br[2] * cr[1])
                             - ar[1] * (br[0] * cr[2] - br[2] * cr[0])
                             + ar[2] * (br[0] * cr[1] - br[1] * cr[0])) / 6.0)
        for i, j in ((face[0], face[1]), (face[1], face[2]), (face[2], face[0])):
            edges[tuple(sorted((i, j)))].append((face_index, 1 if i < j else -1))
    adjacency = [[] for _ in triangles]
    bad_edge_count = 0
    bad_orientation_count = 0
    for uses in edges.values():
        bad_edge_count += len(uses) != 2
        bad_orientation_count += len(uses) == 2 and uses[0][1] == uses[1][1]
        for first, _ in uses:
            adjacency[first].extend(second for second, _ in uses if second != first)
    remaining = set(range(len(triangles)))
    components = 0
    while remaining:
        components += 1
        stack = [remaining.pop()]
        while stack:
            for neighbour in adjacency[stack.pop()]:
                if neighbour in remaining:
                    remaining.remove(neighbour)
                    stack.append(neighbour)
    volume = math.fsum(volume_terms)
    return {
        "vertices": len(vertices), "triangles": len(triangles),
        "min_xyz_mm": lo, "max_xyz_mm": hi,
        "size_mm": [hi[i] - lo[i] for i in range(3)],
        "signed_volume_mm3": volume,
        "boundary_or_nonmanifold_edges": bad_edge_count,
        "inconsistent_oriented_edges": bad_orientation_count,
        "connected_shells": components, "degenerate_faces": degenerate,
        "duplicate_faces": duplicate,
        "topology_pass": (bad_edge_count == 0 and bad_orientation_count == 0
                          and components == 1 and degenerate == 0 and duplicate == 0 and volume > 0),
    }

def xml_bytes(element):
    ET.indent(element, space="  ")
    return ET.tostring(element, encoding="utf-8", xml_declaration=True)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked_stats(mesh):
    """Multiple shells allowed only when explicitly declared for material islands."""
    stats = mesh_stats(mesh)
    closed = (stats['boundary_or_nonmanifold_edges'] == 0
              and stats['inconsistent_oriented_edges'] == 0
              and stats['degenerate_faces'] == 0 and stats['duplicate_faces'] == 0
              and stats['signed_volume_mm3'] > 0)
    require(closed, 'Mesh must be closed, consistently oriented and nondegenerate')
    if not mesh.get('allow_multiple_shells', False):
        require(stats['connected_shells'] == 1, 'Unexpected disconnected solid')
    stats['single_shell_topology_pass'] = stats['topology_pass']
    stats['topology_pass'] = True
    stats['shell_policy'] = ('Multiple closed islands explicitly allowed for this material volume'
                            if mesh.get('allow_multiple_shells', False)
                            else 'One connected shell required')
    return stats


def assembly_bounds(obj, meshes):
    points = [p for key in obj['parts'] for p in meshes[key]['vertices']]
    lo, hi = bounds(points)
    delta = obj['translation_mm']
    return ([lo[k] + delta[k] for k in range(3)],
            [hi[k] + delta[k] for k in range(3)])


def check_placements(objects, meshes, bed=(270,270,270), margin=5,
                     keepouts=()):
    records = []
    require(len({o['name'] for o in objects}) == len(objects), 'Duplicate build name')
    for obj in objects:
        require(obj['parts'], 'Empty assembly')
        require(len(obj['parts']) == len(set(obj['parts'])), 'Repeated component within assembly')
        require(all(key in meshes for key in obj['parts']), 'Unknown component')
        require(len(obj['translation_mm']) == 3 and
                all(math.isfinite(v) for v in obj['translation_mm']), 'Invalid translation')
        lo, hi = assembly_bounds(obj, meshes)
        require(abs(lo[2]) < 1e-6, 'Logical assembly must sit on Z=0: '+obj['name'])
        require(hi[2] <= bed[2], 'Assembly too tall')
        envelope = [lo[0]-margin,lo[1]-margin,hi[0]+margin,hi[1]+margin]
        require(envelope[0] >= 0 and envelope[1] >= 0 and
                envelope[2] <= bed[0] and envelope[3] <= bed[1],
                'Assembly reserved envelope outside nominal plate: '+obj['name'])
        records.append({'name':obj['name'],'parts':obj['parts'],
                        'min_xyz_mm':lo,'max_xyz_mm':hi,
                        'reserved_xy_envelope_mm':envelope,
                        'translation_mm':list(obj['translation_mm'])})
    comparisons = 0
    for i, first in enumerate(records):
        a = first['reserved_xy_envelope_mm']
        for second in records[i+1:]:
            b = second['reserved_xy_envelope_mm']
            require(not (min(a[2],b[2]) > max(a[0],b[0]) and
                         min(a[3],b[3]) > max(a[1],b[1])),
                    'Assembly envelopes overlap: '+first['name']+' / '+second['name'])
            comparisons += 1
        for keepout in keepouts:
            b = keepout['xy_box_mm']
            require(not (min(a[2],b[2]) > max(a[0],b[0]) and
                         min(a[3],b[3]) > max(a[1],b[1])),
                    'Assembly overlaps reserved area: '+first['name']+' / '+keepout['name'])
    return {'status':'PASS','build_items':len(records),'objects':records,
            'pairwise_envelope_checks':comparisons,'bed_size_mm':list(bed),
            'margin_mm':margin,'reserved_regions':list(keepouts),
            'scope':'Nominal geometry placement; actual slicer brims, supports and prime tower are not generated.'}


def write_multimaterial_3mf(path, title, meshes, objects, materials,
                          orca_metadata=True, bed=(270,270,270), margin=5,
                          keepouts=()):
    """Write aligned components; each objects entry becomes exactly one build item.

    meshes: {key:{vertices, triangles, material:0-based, allow_multiple_shells:bool}}
    objects: [{name, parts:[mesh key, ...], translation_mm:[x,y,z]}]
    materials: [{name, displaycolor:'#RRGGBBAA', logical_extruder:1-based}]
    """
    path = Path(path)
    require(materials and len(materials) <= 4, 'Expected one to four material roles')
    for mat in materials:
        require(re.fullmatch(r'#[0-9A-Fa-f]{8}', mat['displaycolor']), 'Invalid RGBA material display color')
        require(type(mat['logical_extruder']) is int and 1 <= mat['logical_extruder'] <= 4,
                'Logical extruder outside 1..4')
    mesh_stats_report = {}
    for key, mesh in meshes.items():
        require(type(mesh['material']) is int and 0 <= mesh['material'] < len(materials), 'Unknown material')
        mesh_stats_report[key] = checked_stats(mesh)
    used = {part for obj in objects for part in obj['parts']}
    require(used == set(meshes), 'Unreferenced or missing mesh resources')
    placement = check_placements(objects, meshes, bed, margin, keepouts)
    ET.register_namespace('', CORE)
    model = ET.Element('{%s}model'%CORE, {'unit':'millimeter',XML_LANG:'en-US'})
    for key,value in [('Title',title),('Application','Hertel V05.2 portable component exporter'),
                      ('Description',DESCRIPTION)]:
        ET.SubElement(model,'{%s}metadata'%CORE,{'name':key}).text=value
    resources=ET.SubElement(model,'{%s}resources'%CORE)
    base=ET.SubElement(resources,'{%s}basematerials'%CORE,{'id':'1'})
    for mat in materials:
        ET.SubElement(base,'{%s}base'%CORE,{'name':mat['name'],'displaycolor':mat['displaycolor']})
    mesh_ids={key:i+2 for i,key in enumerate(meshes)}
    for key,mesh in meshes.items():
        node=ET.SubElement(resources,'{%s}object'%CORE,{
            'id':str(mesh_ids[key]),'type':'model','name':key,'pid':'1','pindex':str(mesh['material'])})
        mesh_node=ET.SubElement(node,'{%s}mesh'%CORE)
        vertices=ET.SubElement(mesh_node,'{%s}vertices'%CORE)
        for point in mesh['vertices']:
            ET.SubElement(vertices,'{%s}vertex'%CORE,{axis:format(v,'.17g') for axis,v in zip('xyz',point)})
        faces=ET.SubElement(mesh_node,'{%s}triangles'%CORE)
        for face in mesh['triangles']:
            ET.SubElement(faces,'{%s}triangle'%CORE,{key:str(v) for key,v in zip(('v1','v2','v3'),face)})
    build=ET.SubElement(model,'{%s}build'%CORE)
    config=ET.Element('config')
    next_id=2+len(meshes)
    assembly_ids={}
    for index,obj in enumerate(objects):
        oid=next_id+index
        assembly_ids[obj['name']]=oid
        node=ET.SubElement(resources,'{%s}object'%CORE,{'id':str(oid),'type':'model','name':obj['name']})
        components=ET.SubElement(node,'{%s}components'%CORE)
        cfg_obj=ET.SubElement(config,'object',{'id':str(oid)})
        ET.SubElement(cfg_obj,'metadata',{'key':'name','value':obj['name']})
        for key in obj['parts']:
            ET.SubElement(components,'{%s}component'%CORE,{'objectid':str(mesh_ids[key])})
            part=ET.SubElement(cfg_obj,'part',{'id':str(mesh_ids[key]),'subtype':'normal_part'})
            ET.SubElement(part,'metadata',{'key':'name','value':key})
            mat=materials[meshes[key]['material']]
            ET.SubElement(part,'metadata',{'key':'extruder','value':str(mat['logical_extruder'])})
        ET.SubElement(build,'{%s}item'%CORE,{'objectid':str(oid),
            'transform':' '.join(format(v,'.17g') for v in IDENTITY+list(obj['translation_mm']))})
    types=ET.Element('Types',{'xmlns':TYPES})
    for ext,kind in [('rels',REL_TYPE),('model',MODEL_TYPE)]:
        ET.SubElement(types,'Default',{'Extension':ext,'ContentType':kind})
    if orca_metadata:
        ET.SubElement(types,'Default',{'Extension':'config','ContentType':'application/xml'})
    relationships=ET.Element('Relationships',{'xmlns':RELS})
    ET.SubElement(relationships,'Relationship',{'Target':'/'+MODEL_PATH,'Id':'rel0','Type':MODEL_REL})
    payload={'[Content_Types].xml':xml_bytes(types),'_rels/.rels':xml_bytes(relationships),MODEL_PATH:xml_bytes(model)}
    if orca_metadata:
        payload[CONFIG_PATH]=xml_bytes(config)
    path.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for name,data in payload.items():
            info=zipfile.ZipInfo(name,(2026,12,1,0,0,0))
            info.external_attr=0o644<<16
            archive.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    checks=verify_multimaterial_3mf(path,meshes,objects,materials,orca_metadata)
    return {'status':'PASS','file':path.name,'sha256':sha256(path),
            'size_bytes':path.stat().st_size,'mesh_resources':len(meshes),
            'component_assemblies':len(objects),'build_items':len(objects),
            'geometry_and_material_roles_only':True,'printer_profiles_or_gcode':False,
            'mesh_checks':mesh_stats_report,'placement':placement,'readback':checks,
            'independent_lib3mf':lib3mf_check(path,meshes,objects,materials)}


def verify_multimaterial_3mf(path, meshes, objects, materials, orca_metadata=True):
    expected_payload={'[Content_Types].xml','_rels/.rels',MODEL_PATH}
    if orca_metadata:
        expected_payload.add(CONFIG_PATH)
    with zipfile.ZipFile(path) as z:
        require(len(z.namelist())==len(expected_payload) and set(z.namelist())==expected_payload,
                'Unexpected archive content or machine data')
        require(z.testzip() is None,'Corrupt ZIP member')
        root=ET.fromstring(z.read(MODEL_PATH))
        config=ET.fromstring(z.read(CONFIG_PATH)) if orca_metadata else None
    require(root.attrib.get('unit')=='millimeter','Wrong units')
    resources=root.find('{%s}resources'%CORE)
    base=resources.find('{%s}basematerials'%CORE)
    require(len(base)==len(materials),'Material count mismatch')
    for actual,expected in zip(base,materials):
        require(actual.attrib=={'name':expected['name'],'displaycolor':expected['displaycolor']},'Material mismatch')
    by_id={int(obj.attrib['id']):obj for obj in resources if obj.tag=='{%s}object'%CORE}
    mesh_ids={key:i+2 for i,key in enumerate(meshes)}
    require(len(by_id)==len(meshes)+len(objects),'Resource count mismatch')
    for key,expected in meshes.items():
        actual=by_id[mesh_ids[key]]
        require(actual.attrib['name']==key and actual.attrib['pid']=='1' and
                int(actual.attrib['pindex'])==expected['material'],'Mesh name/material mismatch')
        mesh=actual.find('{%s}mesh'%CORE)
        points=[tuple(float(p.attrib[k]) for k in 'xyz') for p in mesh.find('{%s}vertices'%CORE)]
        faces=[tuple(int(f.attrib[k]) for k in ('v1','v2','v3')) for f in mesh.find('{%s}triangles'%CORE)]
        require(points==[tuple(p) for p in expected['vertices']] and
                faces==[tuple(f) for f in expected['triangles']],'Mesh coordinates/topology changed')
    build=root.find('{%s}build'%CORE)
    require(len(build)==len(objects),'Build count mismatch')
    for index,(actual,expected) in enumerate(zip(build,objects)):
        oid=2+len(meshes)+index
        require(int(actual.attrib['objectid'])==oid,'Build reference mismatch')
        transform=[float(v) for v in actual.attrib['transform'].split()]
        require(transform==IDENTITY+list(expected['translation_mm']),'Build transform changed')
        parent=by_id[oid]
        require('pid' not in parent.attrib and 'pindex' not in parent.attrib,'Parent must not override materials')
        components=parent.find('{%s}components'%CORE)
        require([int(c.attrib['objectid']) for c in components]==[mesh_ids[k] for k in expected['parts']],
                'Component alignment/order mismatch')
        require(all(set(c.attrib)=={'objectid'} for c in components),'Unexpected component transform')
        if config is not None:
            cfg_obj=config.findall('object')[index]
            require(int(cfg_obj.attrib['id'])==oid,'Orca object mismatch')
            parts=cfg_obj.findall('part')
            require(len(parts)==len(expected['parts']),'Orca component count mismatch')
            for part,key in zip(parts,expected['parts']):
                require(part.attrib=={'id':str(mesh_ids[key]),'subtype':'normal_part'},'Orca part mismatch')
                values={m.attrib['key']:m.attrib['value'] for m in part.findall('metadata')}
                require(values=={'name':key,'extruder':str(materials[meshes[key]['material']]['logical_extruder'])},
                        'Orca logical filament mismatch')
    return {'status':'PASS','aligned_component_coordinates_exact':True,
            'translations_only':True,'logical_material_indices_checked':True,
            'orca_part_metadata_checked':orca_metadata,
            'slicer_import_test':'NOT RUN; format/source checks are not a running slicer test.'}


def lib3mf_check(path, meshes, objects, materials):
    try:
        import lib3mf
    except ImportError:
        return {'status':'NOT_RUN','reason':'Optional lib3mf is not installed'}
    wrapper=lib3mf.get_wrapper()
    model=wrapper.CreateModel()
    reader=model.QueryReader('3mf')
    reader.SetStrictModeActive(True)
    reader.ReadFromFile(str(path))
    warnings=[reader.GetWarning(i) for i in range(reader.GetWarningCount())]
    require(not warnings,'lib3mf strict readback warnings: '+repr(warnings))
    require(model.GetUnit()==lib3mf.ModelUnit.MilliMeter,'lib3mf unit mismatch')
    require(model.GetMeshObjects().Count()==len(meshes),'lib3mf mesh count mismatch')
    require(model.GetComponentsObjects().Count()==len(objects),'lib3mf assembly count mismatch')
    require(model.GetBuildItems().Count()==len(objects),'lib3mf build count mismatch')
    group=model.GetBaseMaterialGroupByID(1)
    material_property_ids=list(group.GetAllPropertyIDs())
    require(len(material_property_ids)==len(materials),'lib3mf material count mismatch')
    for prop,material in zip(material_property_ids,materials):
        require(group.GetName(prop)==material['name'],'lib3mf material name mismatch')
    for index,(key,source) in enumerate(meshes.items(),2):
        actual=model.GetMeshObjectByID(index)
        require(actual.IsValid() and actual.IsManifoldAndOriented(),'lib3mf invalid mesh: '+key)
        require(actual.GetName()==key,'lib3mf mesh name mismatch')
        pid,pindex,has_property=actual.GetObjectLevelProperty()
        # lib3mf's internal property IDs need not equal serialized zero-based pindex.
        require(has_property and pid==1 and pindex==material_property_ids[source['material']],
                'lib3mf mesh material mismatch')
        points=[tuple(float(v) for v in p.Coordinates) for p in actual.GetVertices()]
        faces=[tuple(int(v) for v in f.Indices) for f in actual.GetTriangleIndices()]
        require(faces==[tuple(f) for f in source['triangles']],'lib3mf triangle mismatch')
        require(len(points)==len(source['vertices']) and
                max(abs(a-b) for p,q in zip(points,source['vertices']) for a,b in zip(p,q)) < 2e-5,
                'lib3mf coordinate mismatch')
    for index,obj in enumerate(objects,2+len(meshes)):
        parent=model.GetComponentsObjectByID(index)
        require(parent.GetName()==obj['name'] and parent.GetComponentCount()==len(obj['parts']),
                'lib3mf assembly identity mismatch')
        for i,key in enumerate(obj['parts']):
            require(parent.GetComponent(i).GetObjectResource().GetName()==key,'lib3mf assembly part mismatch')
    return {'status':'PASS','version':list(wrapper.GetLibraryVersion()),'strict_reader':True,
            'warnings':warnings,'material_and_component_references_checked':True,
            'all_meshes_manifold_and_oriented':True}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan',type=Path,required=True)
    parser.add_argument('--root',type=Path,default=Path.cwd())
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--report',type=Path)
    parser.add_argument('--neutral-only',action='store_true',help='Omit Orca logical-filament metadata')
    args=parser.parse_args()
    plan=json.loads(args.plan.read_text('utf-8'))
    require(plan['units']=='millimeter','Plan must use millimeter units')
    meshes={}
    for part in plan['parts']:
        rel=Path(part['stl'])
        require(not rel.is_absolute() and '..' not in rel.parts,'Unsafe source path')
        file=(args.root/rel).resolve()
        require(file.is_relative_to(args.root.resolve()) and file.is_file(),'Invalid source STL')
        mesh=read_stl(file)
        mesh.update(material=part['material'],allow_multiple_shells=part.get('allow_multiple_shells',False))
        meshes[part['id']]=mesh
    report=write_multimaterial_3mf(args.output,plan['title'],meshes,plan['objects'],plan['materials'],
                                  orca_metadata=not args.neutral_only,
                                  bed=plan.get('bed_size_mm',[270,270,270]),
                                  margin=plan.get('margin_mm',5),keepouts=plan.get('keepouts',[]))
    if args.report:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['status','file','sha256','size_bytes','mesh_resources',
                                         'component_assemblies','build_items','independent_lib3mf']},indent=2))


if __name__=='__main__':
    main()
