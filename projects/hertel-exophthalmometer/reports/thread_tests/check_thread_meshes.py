"""Development-only geometric checks; no physical fit or load claims."""
from pathlib import Path
import json
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOT = Path(__file__).parent

def read_ascii_stl(path):
    raw = path.read_bytes()
    if len(raw) >= 84:
        count = int.from_bytes(raw[80:84], 'little')
        if len(raw) == 84+50*count:
            dtype=np.dtype([('normal','<f4',(3,)),('vertices','<f4',(3,3)),('attribute','<u2')])
            return np.frombuffer(raw,dtype=dtype,offset=84,count=count)['vertices'].astype(float)
    a = np.array([[float(x) for x in line.split()[1:]]
                  for line in path.read_text().splitlines()
                  if line.lstrip().startswith('vertex ')], dtype=float)
    assert len(a) and len(a) % 3 == 0, path
    return a.reshape(-1, 3, 3)

def check(path):
    tri = read_ascii_stl(path)
    v, inverse = np.unique(tri.reshape(-1, 3), axis=0, return_inverse=True)
    f = inverse.reshape(-1, 3)
    directed = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    edges, edge_inverse, counts = np.unique(np.sort(directed, axis=1), axis=0,
                                          return_inverse=True, return_counts=True)
    winding = np.bincount(edge_inverse, weights=np.where(directed[:, 0] < directed[:, 1], 1, -1))
    normals = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
    areas = np.linalg.norm(normals, axis=1)/2
    volume = np.einsum('ij,ij->i', tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum()/6
    graph = coo_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(len(v), len(v)))
    components = connected_components(graph, directed=False, return_labels=False)
    out = dict(name=path.stem, triangles=len(tri), vertices=len(v),
               boundary_or_nonmanifold_edges=int((counts != 2).sum()),
               inconsistent_edges=int((winding != 0).sum()),
               degenerate_triangles=int((areas < 1e-10).sum()),
               components=int(components), euler=int(len(v)-len(edges)+len(f)),
               signed_volume_mm3=float(volume),
               bounds_mm=[v.min(0).tolist(), v.max(0).tolist()])
    if path.stem.startswith('male_') and 'coupon' not in path.stem:
        # Ignore planar end caps and vertical crest/root surfaces.
        centroids = tri.mean(1)
        n = normals / np.maximum(np.linalg.norm(normals, axis=1)[:, None], 1e-30)
        select = (n[:, 2] < -1e-5) & (n[:, 2] > -0.9999)
        select &= (centroids[:, 2] > v[:, 2].min()+1e-5) & (centroids[:, 2] < v[:, 2].max()-1e-5)
        slopes = np.degrees(np.arccos(np.clip(abs(n[select, 2]), 0, 1)))
        if len(slopes):
            out['lower_flank_angle_to_xy_degrees'] = [float(slopes.min()), float(slopes.max())]
    assert out['boundary_or_nonmanifold_edges'] == 0, out
    assert out['inconsistent_edges'] == 0, out
    assert out['degenerate_triangles'] == 0, out
    assert volume > 0, out
    if path.stem.startswith(('fit_', 'motion_')):
        assert abs(volume-1) < 1e-8 and components == 1, out
        assert np.allclose(out['bounds_mm'], [[30, 0, 0], [31, 1, 1]]), out
    if path.stem.startswith('positive_control_'):
        assert volume > 10, out
    if path.stem == 'dual_block':
        assert components == 1 and out['euler'] == -10, out
    return out

if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='Directory containing regenerated probe STLs')
    args=parser.parse_args()
    cases=json.loads(ROOT.joinpath('cases.json').read_text())['cases']
    results=[check(args.directory/(case['name']+'.stl')) for case in cases]
    args.directory.joinpath('mesh_checks.json').write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps({'checked':len(results),'result':'passed'}))
