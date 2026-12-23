"""Run with Blender in background. See README.md for examples."""
import argparse
import html
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def options():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument('--demo', action='store_true')
    source.add_argument('--input', type=Path)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--compare', type=Path)
    p.add_argument('--material', help='Exact name of a standalone material')
    p.add_argument('--roughness', type=float)
    p.add_argument('--size', type=int, default=640)
    p.add_argument('--samples', type=int, default=6)
    p.add_argument('--front', type=float, default=0, help='Camera azimuth in degrees, 0 looks from -Y')
    p.add_argument('--gray', action='store_true')
    p.add_argument('--inspect-only', action='store_true')
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if not (128 <= a.size <= 4096 and 1 <= a.samples <= 512 and math.isfinite(a.front)):
        p.error('Expected size 128..4096, samples 1..512 and a finite camera angle.')
    if a.demo and (a.compare or a.material is not None or a.roughness is not None):
        p.error('--demo supplies its own model and material test.')
    if (a.material is None) != (a.roughness is None):
        p.error('Supply --material and --roughness together.')
    if a.roughness is not None and (not 0 <= a.roughness <= 1 or a.compare or a.inspect_only):
        p.error('Use roughness 0..1 without --compare or --inspect-only.')
    if a.demo and not a.inspect_only:
        a.material, a.roughness = 'Shell', .25
    for path in (a.input, a.compare):
        if path and (not path.is_file() or path.suffix.lower() not in ('.glb', '.gltf', '.blend')):
            p.error(f'Expected a local GLB, glTF or blend file: {path}')
    if a.material is not None and not a.demo and a.input.suffix.lower() != '.glb':
        p.error('The optional material edit accepts GLB only.')
    a.out = a.out.expanduser().resolve()
    if a.out.exists() and (not a.out.is_dir() or any(a.out.iterdir())):
        p.error('Output must be a new or empty directory. No files overwritten.')
    a.out.mkdir(parents=True, exist_ok=True)
    return a


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def load(path):
    reset()
    if path.suffix.lower() == '.blend':
        bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), load_ui=False, use_scripts=False)
    else:
        bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    bpy.context.view_layer.update()


def inventory(path):
    graph = bpy.context.evaluated_depsgraph_get()
    points, meshes, rigs = [], [], []
    for obj in bpy.context.view_layer.objects:
        if obj.type == 'ARMATURE':
            rigs.append(dict(name=obj.name, bones=len(obj.data.bones)))
        if obj.type != 'MESH' or obj.hide_render:
            continue
        data = obj.data
        ev = obj.evaluated_get(graph)
        if not len(ev.data.polygons):
            continue
        points.extend(ev.matrix_world @ Vector(c) for c in ev.bound_box)
        meshes.append(dict(name=obj.name, vertices=len(data.vertices),
                           triangles=len(data.loop_triangles),
                           uv=[u.name for u in data.uv_layers],
                           materials=[s.material.name if s.material else None for s in obj.material_slots],
                           shapes=[k.name for k in data.shape_keys.key_blocks] if data.shape_keys else []))
    if not points:
        raise ValueError('No renderable mesh objects in the active view layer.')
    lo = [min(v) for v in zip(*points)]
    hi = [max(v) for v in zip(*points)]
    if not all(map(math.isfinite, lo+hi)) or Vector(lo) == Vector(hi):
        raise ValueError('Invalid mesh bounds.')
    images = [dict(name=i.name, size=list(i.size), packed=bool(i.packed_file))
              for i in bpy.data.images if i.source == 'FILE']
    return dict(file=path.name, meshes=meshes, armatures=rigs, images=images,
                bounds=[lo, hi], dimensions=list(Vector(hi)-Vector(lo)),
                unit_scale=bpy.context.scene.unit_settings.scale_length,
                frame=bpy.context.scene.frame_current,
                triangles=sum(m['triangles'] for m in meshes))


def edit_material(args, before):
    mat = bpy.data.materials.get(args.material)
    users = [m['name'] for m in before['meshes'] if args.material in m['materials']]
    if not mat or not mat.node_tree or not users:
        raise ValueError('Material missing. Check the exact name in report.json.')
    outputs = [n for n in mat.node_tree.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output]
    if len(outputs) != 1 or not outputs[0].inputs['Surface'].is_linked:
        raise ValueError('Expected one active material output.')
    shader = outputs[0].inputs['Surface'].links[0].from_node
    if shader.type != 'BSDF_PRINCIPLED' or shader.inputs['Roughness'].is_linked:
        raise ValueError('Refusing to replace a texture or complex shader. Use a region mask in Blender.')
    socket = shader.inputs['Roughness']
    previous = socket.default_value
    socket.default_value = args.roughness
    path = args.out / 'edited.blend'
    shader_name = shader.name
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(path), copy=True)
    load(path)
    check = bpy.data.materials[args.material].node_tree.nodes[shader_name]
    if abs(check.inputs['Roughness'].default_value - args.roughness) > 1e-5:
        raise RuntimeError('Roughness did not survive save/reopen.')
    return path, dict(material=args.material, affected_objects=users, before=previous, after=args.roughness)


def framing(rows):
    low = Vector([min(axis) for axis in zip(*(r['bounds'][0] for r in rows))])
    high = Vector([max(axis) for axis in zip(*(r['bounds'][1] for r in rows))])
    span = high-low
    return (high+low)/2, max(math.hypot(span.x, span.y), span.z)*1.12


def render(args, row, center, span, tag):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = args.samples
    sc.cycles.max_bounces = 3
    sc.cycles.use_denoising = True
    sc.render.use_persistent_data = True
    sc.render.resolution_x = sc.render.resolution_y = args.size
    sc.render.resolution_percentage = 100
    sc.render.pixel_aspect_x = sc.render.pixel_aspect_y = 1
    sc.render.use_border = sc.render.use_compositing = sc.render.use_sequencer = False
    sc.render.use_multiview = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '8'
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure, sc.view_settings.gamma = 0, 1
    for ob in sc.objects:
        if ob.type == 'LIGHT':
            ob.hide_render = True
    for layer in sc.view_layers:
        layer.use = layer == bpy.context.view_layer
    world = bpy.data.worlds.new('Review studio')
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (.14, .16, .23, 1)
    bg.inputs[1].default_value = .65

    def object_at(data, offset):
        obj = bpy.data.objects.new(data.name, data)
        sc.collection.objects.link(obj)
        obj.location = center + Vector(offset)*span
        obj.rotation_euler = (center-obj.location).to_track_quat('-Z', 'Y').to_euler()
        return obj

    for pos, power, size, color in [
            ((-1.3, -1.6, 1.6), 128, 1.5, (1, .87, .77)),
            ((1.5, -.9, .5), 68, 1.7, (.78, .89, 1)),
            ((.45, 1.3, 1.15), 152, 1.1, (.93, .81, 1))]:
        lamp = bpy.data.lights.new('Review softbox', 'AREA')
        lamp.energy, lamp.size, lamp.color = power*span**2, size*span, color
        object_at(lamp, pos)
    cam = bpy.data.cameras.new('Review camera')
    cam.type, cam.ortho_scale = 'ORTHO', span
    cam.clip_start, cam.clip_end = max(.000001, span*.0001), max(1, span*12)
    camera = object_at(cam, (0, -3, 0))
    sc.camera = camera
    clay = bpy.data.materials.new('Review clay')
    clay.use_nodes = True
    clay.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (.42, .42, .42, 1)
    row['images_rendered'] = []
    for mode in (['color', 'gray'] if args.gray else ['color']):
        bpy.context.view_layer.material_override = clay if mode == 'gray' else None
        for name, angle in [('front', 0), ('side', 90), ('back', 180), ('opposite', 270)]:
            az = math.radians(args.front + angle)
            camera.location = center + Vector((math.sin(az), -math.cos(az), 0))*span*3
            camera.rotation_euler = (center-camera.location).to_track_quat('-Z', 'Y').to_euler()
            image = f'{tag}-{mode}-{name}.png'
            sc.render.filepath = str(args.out/image)
            bpy.ops.render.render(write_still=True)
            if not (args.out/image).is_file():
                raise RuntimeError(f'Missing render {image}')
            row['images_rendered'].append(image)


def write_report(args, report):
    (args.out/'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    page = ['<!doctype html><html lang="zh-CN"><meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            '<title>T40 · 模型检查</title><style>body{margin:4%;background:#14151c;color:#efece8;',
            'font:16px/1.6 system-ui}main{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}',
            'a{color:#e9c696}img{width:100%;display:block;border-radius:6px}',
            '@media(max-width:760px){main{grid-template-columns:repeat(2,1fr)}}</style>',
            '<h1>T40　模型检查</h1><a href="report.json">查看数据</a>']
    if 'edit' in report:
        change = report['edit']
        names = ', '.join(change['affected_objects'])
        page.append(f"<p>{html.escape(change['material'])} · 粗糙度 {change['before']:.3f} → "
                    f"{change['after']:.3f}　影响 {html.escape(names)}</p>")
    elif len(report['models']) > 1:
        page.append('<p>比较已有文件。仅展示可观测的差异，不推断编辑历史。</p>')
    for i, row in enumerate(report['models']):
        page.append(f"<h2>{chr(65+i)}　{html.escape(row['file'])}</h2>")
        page.append(f"<p>{len(row['meshes'])} 个网格对象 · {row['triangles']:,} 个基础三角面 · {len(row['armatures'])} 个骨架</p><main>")
        for image in row.get('images_rendered', []):
            label = image.split('-', 1)[-1][:-4]
            page.append(f'<a href="{image}"><img src="{image}" alt="{label}">{label}</a>')
        page.append('</main>')
    page.append('<p>各版本共用世界坐标、取景和棚灯。请核对模型朝向与实际姿势。</p></html>')
    (args.out/'index.html').write_text(''.join(page), encoding='utf8')


def main():
    if not bpy.app.background:
        raise RuntimeError('Use a separate background Blender process.')
    args = options()
    if args.demo:
        reset()
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from demo import make_demo
        args.input = args.out/'demo.glb'
        make_demo(args.input)
    load(args.input)
    rows = [inventory(args.input)]
    report = dict(blender=bpy.app.version_string, models=rows, front_degrees=args.front,
                  inspection_only=args.inspect_only)
    files = [args.input]
    if args.material is not None:
        write_report(args, report)
        args.compare, report['edit'] = edit_material(args, rows[0])
    if args.compare:
        files.append(args.compare)
        if args.material is None:
            load(args.compare)
        rows.append(inventory(args.compare))
    center, span = framing(rows)
    report.update(camera_center=list(center), ortho_scale=span)
    if not args.inspect_only:
        # Render the currently loaded variant first to avoid one extra full import.
        for i in reversed(range(len(files))):
            if i != len(files)-1:
                load(files[i])
            render(args, rows[i], center, span, 'AB'[i])
    write_report(args, report)
    print('T40 OK', args.out/'index.html', flush=True)


if __name__ == '__main__':
    main()
