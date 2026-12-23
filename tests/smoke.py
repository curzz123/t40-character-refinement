"""Run offline with Python 3.9+ and a path to the Blender executable."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile


def test(exe, root):
    def run(*args, fail=False):
        cmd = [exe, '-b', '--factory-startup', '--disable-autoexec', '--python-exit-code', '1',
               '-P', str(Path(__file__).resolve().parents[1]/'scripts'/'review.py'), '--',
               '--size', '160', '--samples', '2', *map(str, args)]
        task = subprocess.run(cmd, cwd=root, capture_output=True)
        if (task.returncode == 0) == fail or (not fail and b'T40 OK' not in task.stdout):
            raise RuntimeError((task.stdout + task.stderr).decode(errors='replace')[-2600:])

    demo, pair = root/'demo one', root/'second'
    run('--demo', '--gray', '--out', demo)
    report = json.loads((demo/'report.json').read_text(encoding='utf8'))
    a, b = report['models']
    assert a['meshes'] == b['meshes'] and a['bounds'] == b['bounds']
    assert report['edit']['material'] == 'Shell'
    assert set(report['edit']['affected_objects']) == {'Shoulders', 'Helmet'}
    assert abs(report['edit']['after'] - .25) < 1e-5
    assert 'Helmet' in (demo/'index.html').read_text(encoding='utf8')
    for row in (a, b):
        assert len(row['images_rendered']) == 8
        for name in row['images_rendered']:
            assert (demo/name).read_bytes().startswith(b'\x89PNG')
    original = (demo/'demo.glb').read_bytes()
    run('--input', demo/'demo.glb', '--compare', demo/'edited.blend', '--inspect-only', '--out', pair)
    again = json.loads((pair/'report.json').read_text(encoding='utf8'))
    assert [r['meshes'] for r in again['models']] == [a['meshes'], b['meshes']]
    run('--demo', '--out', demo, fail=True)
    run('--input', demo/'demo.glb', '--material', 'Missing', '--roughness', '.2',
        '--out', root/'bad', fail=True)
    assert not (root/'bad'/'edited.blend').exists()
    assert (demo/'demo.glb').read_bytes() == original


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blender', default='blender')
    with tempfile.TemporaryDirectory(prefix='t40-') as tmp:
        test(parser.parse_args().blender, Path(tmp))
    print('T40 smoke test passed')
