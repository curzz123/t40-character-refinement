"""Place a separate GLB head by two measured anchors in Blender world space."""
import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector


def import_group(path, label):
    previous = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    objects = set(bpy.context.scene.objects) - previous
    if not any(o.type == 'MESH' for o in objects):
        raise ValueError(f'No mesh in {path.name}')
    root = bpy.data.objects.new(label, None)
    bpy.context.scene.collection.objects.link(root)
    for obj in objects:
        if obj.parent is None:
            obj.parent = root
    return root


def main():
    if not bpy.app.background:
        raise RuntimeError('Use a separate Blender background process.')
    parser = argparse.ArgumentParser(description=__doc__)
    for part in ('body', 'head'):
        parser.add_argument('--'+part, type=Path, required=True)
        parser.add_argument('--'+part+'-anchor', nargs=3, type=float, required=True)
    parser.add_argument('--head-scale', type=float, required=True)
    parser.add_argument('--yaw', type=float, default=0)
    parser.add_argument('--out', type=Path, required=True)
    a = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    for path in (a.body, a.head):
        if path.suffix.lower() != '.glb' or not path.is_file():
            parser.error(f'Expected a local GLB file: {path}')
    if a.body.samefile(a.head):
        parser.error('Head and body must be separate files.')
    if not all(map(math.isfinite, [a.head_scale, a.yaw, *a.head_anchor, *a.body_anchor])) or a.head_scale <= 0:
        parser.error('Use finite coordinates and positive head scale.')
    output = a.out.resolve()
    if output.suffix.lower() != '.blend' or output.exists() or a.out.is_symlink():
        parser.error('Choose a new .blend filename.')
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    body = import_group(a.body, 'T40 Body')
    head = import_group(a.head, 'T40 Head')
    pivot = bpy.data.objects.new('T40 Neck pivot', None)
    bpy.context.scene.collection.objects.link(pivot)
    pivot.parent = body
    pivot.location = Vector(a.body_anchor)
    pivot.rotation_euler.z = math.radians(a.yaw)
    pivot.scale = (a.head_scale,)*3
    head.parent = pivot
    head.matrix_basis = Matrix.Translation(-Vector(a.head_anchor))
    head_name = head.name
    bpy.context.view_layer.update()
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
    bpy.ops.wm.open_mainfile(filepath=str(output), load_ui=False, use_scripts=False)
    bpy.context.view_layer.update()
    target = Vector(a.body_anchor)
    actual = bpy.data.objects[head_name].matrix_world @ Vector(a.head_anchor)
    error = (actual-target).length
    if error > 1e-5 * max(1., target.length):
        raise RuntimeError(f'Anchor mismatch after reload: {error}')
    print(f'T40 OK  anchor error {error:.8g} Blender units  {output}')


if __name__ == '__main__':
    main()
