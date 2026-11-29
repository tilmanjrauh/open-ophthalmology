"""Reproduce local geometry checks only; no printer or network operations."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess

from check_thread_meshes import check

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--openscad', default='openscad', help='OpenSCAD executable')
    parser.add_argument('--out', type=Path,
                        default=HERE.parents[1]/'working/thread_probe_run',
                        help='Generated STL/log/results directory')
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((HERE/'cases.json').read_text())
    library = (HERE/manifest['thread_library']).resolve()
    library_hash = hashlib.sha256(library.read_bytes()).hexdigest()
    version = subprocess.run([args.openscad, '--version'], capture_output=True,
                             text=True, check=True)
    records, results = [], []
    for case in manifest['cases']:
        source = (HERE/case['source']).resolve()
        output = out/(case['name']+'.stl')
        command = [args.openscad, '--export-format', case['export_format'],
                   '-o', str(output), str(source)]
        result = subprocess.run(command, capture_output=True, text=True)
        log = result.stdout+result.stderr
        (out/(case['name']+'.log')).write_text(log)
        diagnostics = [line for line in log.splitlines()
                       if 'ERROR:' in line or 'WARNING:' in line]
        if result.returncode or diagnostics:
            raise RuntimeError(f"{case['name']}: render failed; inspect its log")
        results.append(check(output))
        records.append({'name':case['name'], 'exit':result.returncode,
                        'diagnostics':diagnostics,
                        'export_format':case['export_format']})
        print(f"Passed {case['name']}", flush=True)
    (out/'mesh_checks.json').write_text(json.dumps(results, indent=2)+'\n')
    run = {'openscad_version':(version.stdout+version.stderr).strip(),
           'thread_library_sha256':library_hash,
           'matches_recorded_library':library_hash == manifest['thread_library_sha256'],
           'cases':records}
    (out/'run.json').write_text(json.dumps(run, indent=2)+'\n')
    print(f"Passed {len(results)} geometric checks. Outputs: {out}")


if __name__ == '__main__':
    main()
